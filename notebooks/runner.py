"""Reproduce the HarnessTax paper from its public release, in Colab or on any machine.

The path is Hugging Face -> (Google Drive) -> this machine -> results folder:

1. Data. `stage_data` copies the release (`melissapan/harnesstax`, pinned revision) to local disk and checks every file
   against the release's SHA256SUMS. With a mirror (in Colab, a copy of the release in Google Drive) it reads each file
   from the mirror first; a file missing from the mirror or not matching its checksum is downloaded from Hugging Face
   and written back to the mirror, so the mirror ends up complete. Without a mirror it downloads from Hugging Face.
2. Run. `run_paper` clears `paper/out/`, then runs this checkout's `paper/run_all.py` and `pytest` against the local
   copy (HARNESSTAX_DATA).
3. Results. `summarize` reads the JUnit report; `save` copies `paper/out/`, the logs, `summary.json` and a zip of
   all of it into the results folder (in Colab, a folder in Google Drive).

`reproduce` does all three. From a shell:

    python notebooks/runner.py --data /tmp/harnesstax-data --results ./repro-results               # everything
    python notebooks/runner.py --preset refusals --data ... --mirror /path/to/drive/copy --results ...
    python notebooks/runner.py --only "table 2" --tests "tests/test_harness_comparison.py -k table2" --data paper/data --skip-data

Standard library only, except `huggingface_hub` (imported when a file has to come from Hugging Face) and what
`paper/requirements.txt` installs for the paper's own code.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable

DATASET = "melissapan/harnesstax"
REVISION = "3131f466576ff8f6fd746d71e36d548efbccdb76"  # the release behind arXiv:2612.05657v1 (2026-12-03)
REPO = Path(__file__).resolve().parents[1]
PAPER = REPO / "paper"

# What to run: (arguments to run_all.py, arguments to pytest, minimum RAM in GB that it needs).
PRESETS = {
    # All 58 figures and tables and every test. The refusal scan reads whole Claude Code logs of up to 0.8 GB and
    # needs about 4 GB per worker, so this needs a High-RAM Colab runtime (51 GB); a standard one (12.7 GB) runs out.
    "full": ([], ["tests"], 40),
    # Only the refusal analyses (Tables 3, 8, 9) and their tests: the part that runs out of memory on a standard runtime.
    "refusals": (["table", "3", "table", "8", "table", "9"],
                 ["tests/test_refusals.py", "tests/test_comparison_statistics.py",
                  "-k", "refus or reward_hacking or codex_retries"], 40),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(16 * 2**20):
            h.update(b)
    return h.hexdigest()


def hf_download(path: str, local: Path, revision: str = REVISION) -> None:
    """Download one file of the release into local/path."""
    from huggingface_hub import hf_hub_download
    hf_hub_download(DATASET, path, repo_type="dataset", revision=revision, local_dir=local)


def read_sums(local: Path, mirror: Path | None, revision: str = REVISION,
              download: Callable[[str, Path], None] | None = None) -> dict[str, str]:
    """The release's SHA256SUMS as {path: digest}: from the mirror when it is readable, else from Hugging Face."""
    download = download or (lambda p, d: hf_download(p, d, revision))
    local.mkdir(parents=True, exist_ok=True)
    dst = local / "SHA256SUMS"
    try:
        if mirror is None:
            raise OSError
        shutil.copyfile(mirror / "SHA256SUMS", dst)
    except OSError:
        download("SHA256SUMS", local)
    sums = {}
    for line in dst.read_text().splitlines():
        if line.strip():
            digest, path = line.split(maxsplit=1)
            sums[path.lstrip("*")] = digest
    return sums


def stage_data(local: Path, mirror: Path | None = None, revision: str = REVISION, workers: int = 16,
               download: Callable[[str, Path], None] | None = None, log: Callable[[str], None] = print) -> dict:
    """Put every file of the release in `local`, checked against SHA256SUMS; repair `mirror` from Hugging Face.

    Safe to re-run: files already in `local` with the right checksum are kept. Raises if any file cannot be made to
    match its checksum. Returns counts and the list of files fetched from Hugging Face.
    """
    download = download or (lambda p, d: hf_download(p, d, revision))
    local = Path(local)
    sums = read_sums(local, mirror, revision, download)
    log(f"{len(sums)} files listed in SHA256SUMS")
    lock = threading.Lock()
    st = {"local": 0, "mirror": 0, "hf": 0, "bytes": 0}
    fetched: list[str] = []
    t0 = time.time()

    def get(path: str) -> None:
        dst = local / path
        if dst.exists() and sha256(dst) == sums[path]:
            src = "local"
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            ok = False
            if mirror is not None:
                try:
                    shutil.copyfile(mirror / path, dst)
                    ok = sha256(dst) == sums[path]
                except OSError:
                    pass
            src = "mirror"
            if not ok:
                if dst.exists():
                    dst.unlink()
                download(path, local)
                if sha256(dst) != sums[path]:
                    raise ValueError(f"checksum mismatch after download: {path}")
                src = "hf"
                if mirror is not None:  # repair the mirror, atomically
                    m = mirror / path
                    m.parent.mkdir(parents=True, exist_ok=True)
                    tmp = m.with_name(m.name + ".partial")
                    shutil.copyfile(dst, tmp)
                    os.replace(tmp, m)
        with lock:
            st[src] += 1
            st["bytes"] += dst.stat().st_size
            if src == "hf":
                fetched.append(path)
            n = st["local"] + st["mirror"] + st["hf"]
            if n % 500 == 0:
                log(f"{n}/{len(sums)} files, {st['bytes'] / 2**30:.1f} GB, "
                    f"{st['bytes'] / max(time.time() - t0, 1) / 2**20:.0f} MB/s, {st['hf']} from Hugging Face")

    failures = []
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(get, p): p for p in sums}
        for fut in as_completed(futs):
            try:
                fut.result()
            except Exception as e:  # noqa: BLE001  (collected and raised below)
                failures.append((futs[fut], f"{type(e).__name__}: {e}"))
    log(f"{st} in {(time.time() - t0) / 60:.1f} min")
    if failures:
        raise RuntimeError(f"{len(failures)} files failed; run again to retry: {failures[:5]}")
    log("every file matches SHA256SUMS")
    return {"files": len(sums), "already_local": st["local"], "from_mirror": st["mirror"],
            "from_hf": st["hf"], "fetched_from_hf": sorted(fetched), "bytes": st["bytes"]}


def install(quiet: bool = True) -> None:
    """Install what the paper's code needs (paper/requirements.txt) into this Python."""
    subprocess.run([sys.executable, "-m", "pip", "install", *(["-q"] if quiet else []), "-r",
                    str(PAPER / "requirements.txt")], check=True)


def _stream(cmd: list[str], env: dict, log_file: Path) -> int:
    t = time.time()
    with open(log_file, "w") as out:
        p = subprocess.Popen(cmd, cwd=PAPER, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            print(line, end="", flush=True)
            out.write(line)
        code = p.wait()
    print(f"--- exit {code} after {(time.time() - t) / 60:.1f} min", flush=True)
    return code


def run_paper(data: Path, logs: Path, only: list[str], tests: list[str]) -> dict:
    """Run paper/run_all.py (all items, or `only`) and then pytest (`tests`) against the release in `data`."""
    data, logs = Path(data).resolve(), Path(logs).resolve()  # the commands run in paper/
    logs.mkdir(parents=True, exist_ok=True)
    out = PAPER / "out"
    if out.exists():  # a build folder: clear it so the results hold only this run's figures and tables
        shutil.rmtree(out)
    env = {**os.environ, "HARNESSTAX_DATA": str(data), "MPLBACKEND": "Agg", "PYTHONUNBUFFERED": "1"}
    run_all = _stream([sys.executable, "run_all.py", *only], env, logs / "run_all.log")
    pytest = _stream([sys.executable, "-m", "pytest", *tests, "-q", "-rfEx", "-p", "no:cacheprovider",
                      f"--junitxml={logs / 'junit.xml'}"], env, logs / "pytest.log")
    return {"run_all_exit": run_all, "pytest_exit": pytest}


def summarize(junit: Path) -> tuple[dict, list]:
    """Count passed, failed, error, skipped and xfailed tests in a JUnit report; list the failures and errors."""
    counts = {"passed": 0, "failed": 0, "error": 0, "skipped": 0, "xfailed": 0}
    problems = []
    for tc in ET.parse(junit).getroot().iter("testcase"):
        kids = {c.tag: c for c in tc}
        name = f"{tc.get('classname')}::{tc.get('name')}"
        if "failure" in kids or "error" in kids:
            tag = "failure" if "failure" in kids else "error"
            counts["failed" if tag == "failure" else "error"] += 1
            problems.append({"test": name, "kind": tag, "message": (kids[tag].get("message") or "")[:500]})
        elif "skipped" in kids:
            counts["xfailed" if kids["skipped"].get("type") == "pytest.xfail" else "skipped"] += 1
        else:
            counts["passed"] += 1
    return counts, problems


def _git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def ram_gb() -> float:
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    except (ValueError, OSError, AttributeError):
        return float("nan")


def save(logs: Path, results: Path) -> Path:
    """Copy paper/out/, the logs and summary.json into `results`, with results.zip holding all of them."""
    results.mkdir(parents=True, exist_ok=True)
    out = PAPER / "out"
    if out.exists():
        shutil.copytree(out, results / "out", dirs_exist_ok=True)
    shutil.copytree(logs, results / "logs", dirs_exist_ok=True)
    if (logs / "summary.json").exists():
        shutil.copyfile(logs / "summary.json", results / "summary.json")
    staging = Path(str(logs) + "-zip")
    shutil.rmtree(staging, ignore_errors=True)
    if out.exists():
        shutil.copytree(out, staging / "out")
    shutil.copytree(logs, staging / "logs")
    archive = shutil.make_archive(str(staging), "zip", root_dir=staging)
    shutil.copyfile(archive, results / "results.zip")
    return results


def reproduce(data: Path, results: Path, preset: str = "full", only: list[str] | None = None,
              tests: list[str] | None = None, mirror: Path | None = None, logs: Path | None = None,
              skip_data: bool = False, workers: int = 16, staged: dict | None = None) -> dict:
    """All three stages. `only` and `tests` override the preset's choice of figures, tables and tests.
    With skip_data, `data` is used as it is; `staged` (stage_data's result, if it ran earlier) goes into the summary."""
    p_only, p_tests, need = PRESETS[preset]
    only = p_only if only is None else only
    tests = p_tests if tests is None else tests
    data, results = Path(data).resolve(), Path(results).resolve()
    logs = Path(logs) if logs else Path(tempfile.gettempdir()) / f"harnesstax-logs-{results.name}"  # local, not Drive
    ram = ram_gb()
    print(f"RAM {ram:.0f} GB, {os.cpu_count()} CPUs; preset {preset}: run_all.py {' '.join(only) or '(everything)'}; "
          f"pytest {' '.join(tests)}", flush=True)
    if ram < need and only == p_only:
        print(f"WARNING: this needs about {need} GB of RAM (the refusal scan); with {ram:.0f} GB its workers may run "
              f"out of memory. In Colab: Runtime > Change runtime type > High-RAM.", flush=True)
    if not skip_data:
        staged = stage_data(data, mirror, workers=workers)
    exits = run_paper(data, logs, only, tests)
    counts, problems = summarize(logs / "junit.xml") if (logs / "junit.xml").exists() else ({}, [])
    summary = {
        "paper": "arXiv:2612.05657v1", "dataset": DATASET, "dataset_revision": REVISION,
        "code": _git("remote", "get-url", "origin"), "code_commit": _git("rev-parse", "HEAD"),
        "code_dirty": bool(_git("status", "--porcelain", "--untracked-files=no")),
        "preset": preset, "only": only, "tests_run": tests, "ram_gb": round(ram) if ram == ram else None,
        "data": staged, "mirror": str(mirror) if mirror else None, **exits, "tests": counts,
        "outputs": sorted(p.name for p in (PAPER / "out").glob("*")), "problems": problems,
        "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (logs / "summary.json").write_text(json.dumps(summary, indent=1))
    save(logs, results)
    print(json.dumps({k: summary[k] for k in ("run_all_exit", "pytest_exit", "tests")}, indent=1))
    for p in problems:
        print(f"{p['kind'].upper()} {p['test']}: {p['message'][:200]}")
    print("saved to", results, flush=True)
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", type=Path, required=True, help="local folder for the release (HARNESSTAX_DATA)")
    ap.add_argument("--results", type=Path, default=Path("repro-results") / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    ap.add_argument("--mirror", type=Path, help="a copy of the release to read first and repair (in Colab: Drive)")
    ap.add_argument("--preset", choices=sorted(PRESETS), default="full")
    ap.add_argument("--only", help='run_all.py arguments, quoted, e.g. "table 3 figure 2" (overrides the preset)')
    ap.add_argument("--tests", help='pytest arguments, quoted, e.g. "tests/test_refusals.py -k refus" (overrides the preset)')
    ap.add_argument("--skip-data", action="store_true", help="use --data as it is, without checking it")
    ap.add_argument("--install", action="store_true", help="pip install paper/requirements.txt first")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    if a.install:
        install()
    s = reproduce(a.data, a.results, a.preset, shlex.split(a.only) if a.only is not None else None,
                  shlex.split(a.tests) if a.tests is not None else None, a.mirror, skip_data=a.skip_data,
                  workers=a.workers)
    return int(bool(s["run_all_exit"] or s["pytest_exit"]))


if __name__ == "__main__":
    sys.exit(main())
