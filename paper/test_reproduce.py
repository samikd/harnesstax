"""Tests of paper/reproduce.py that need neither the network nor the release: `python -m pytest paper/test_reproduce.py`."""
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import reproduce  # noqa: E402

FILES = {"runs.parquet": b"runs", "percall/a.jsonl.gz": b"calls", "traces/tb2/x.tar.zst": b"archive"}


def sums_text(files):
    return "".join(f"{hashlib.sha256(b).hexdigest()}  {p}\n" for p, b in files.items())


class FakeHub:
    """Stands in for Hugging Face: writes the release's bytes, and records what was asked for."""

    def __init__(self, files, corrupt=()):
        self.files, self.corrupt, self.calls = files, set(corrupt), []

    def __call__(self, path, local):
        self.calls.append(path)
        body = sums_text(self.files).encode() if path == "SHA256SUMS" else self.files[path]
        if path in self.corrupt:
            body += b"!"
        dst = Path(local) / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(body)


def write_tree(root, files):
    for p, b in files.items():
        (root / p).parent.mkdir(parents=True, exist_ok=True)
        (root / p).write_bytes(b)


def test_without_mirror_everything_comes_from_hub(tmp_path):
    hub = FakeHub(FILES)
    got = reproduce.stage_data(tmp_path / "local", None, download=hub, workers=2, log=lambda m: None)
    assert got["from_hf"] == 3 and got["from_mirror"] == 0
    assert all((tmp_path / "local" / p).read_bytes() == b for p, b in FILES.items())


def test_mirror_is_read_first_and_repaired_from_hub(tmp_path):
    mirror = tmp_path / "drive"
    write_tree(mirror, {"runs.parquet": b"runs", "percall/a.jsonl.gz": b"stale"})  # one wrong, one missing
    (mirror / "SHA256SUMS").write_text(sums_text(FILES))
    hub = FakeHub(FILES)
    got = reproduce.stage_data(tmp_path / "local", mirror, download=hub, workers=2, log=lambda m: None)
    assert got["from_mirror"] == 1 and got["fetched_from_hf"] == ["percall/a.jsonl.gz", "traces/tb2/x.tar.zst"]
    assert "SHA256SUMS" not in hub.calls  # read from the mirror
    for p, b in FILES.items():  # local copy complete, and the mirror repaired
        assert (tmp_path / "local" / p).read_bytes() == b and (mirror / p).read_bytes() == b
    assert not list(mirror.rglob("*.partial"))


def test_rerun_keeps_good_local_files(tmp_path):
    hub = FakeHub(FILES)
    reproduce.stage_data(tmp_path / "local", None, download=hub, workers=2, log=lambda m: None)
    hub.calls.clear()
    got = reproduce.stage_data(tmp_path / "local", None, download=hub, workers=2, log=lambda m: None)
    assert got["already_local"] == 3 and hub.calls == ["SHA256SUMS"]


def test_bad_download_fails_loudly(tmp_path):
    hub = FakeHub(FILES, corrupt={"runs.parquet"})
    with pytest.raises(RuntimeError, match="runs.parquet"):
        reproduce.stage_data(tmp_path / "local", None, download=hub, workers=2, log=lambda m: None)


def test_summarize_counts_outcomes(tmp_path):
    junit = tmp_path / "junit.xml"
    junit.write_text("""<testsuites><testsuite>
<testcase classname="t" name="a"/>
<testcase classname="t" name="b"><failure message="boom"/></testcase>
<testcase classname="t" name="c"><error message="oops"/></testcase>
<testcase classname="t" name="d"><skipped type="pytest.skip" message="no traces"/></testcase>
<testcase classname="t" name="e"><skipped type="pytest.xfail" message="documented"/></testcase>
</testsuite></testsuites>""")
    counts, problems = reproduce.summarize(junit)
    assert counts == {"passed": 1, "failed": 1, "error": 1, "skipped": 1, "xfailed": 1}
    assert [p["test"] for p in problems] == ["t::b", "t::c"]


def test_presets_name_real_tests():
    for only, tests, _ in reproduce.PRESETS.values():
        for t in tests:
            if t.startswith("tests/"):
                assert (reproduce.PAPER / t).exists(), t


def test_cli_passes_quoted_arguments(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(reproduce, "reproduce", lambda *a, **k: seen.update(args=a, kw=k) or
                        {"run_all_exit": 0, "pytest_exit": 0})
    rc = reproduce.main(["--data", str(tmp_path), "--only", "table 3", "--tests", "tests/x.py -k 'a or b'", "--skip-data"])
    assert rc == 0 and seen["args"][3] == ["table", "3"] and seen["args"][4] == ["tests/x.py", "-k", "a or b"]
