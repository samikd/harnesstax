# Notebooks: reproduce the paper in Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/samikd/harnesstax/blob/main/notebooks/reproduce_paper.ipynb)

| File | What it is |
|---|---|
| [`reproduce_paper.ipynb`](reproduce_paper.ipynb) | The Colab notebook: settings, then four cells that call the runner |
| [`../paper/reproduce.py`](../paper/reproduce.py) | The runner, a script beside `run_all.py`: stages the data, runs [`paper/`](../paper), saves the results |
| [`../paper/test_reproduce.py`](../paper/test_reproduce.py) | Its tests, with no network or data: `python -m pytest paper/test_reproduce.py` |

The notebook holds only Colab's part (settings, Drive, cloning `REF`); everything else is in the script, so a run
in Colab and a run from a shell do the same thing.

## The path: Hugging Face → Google Drive → Colab → Google Drive

```
Hugging Face  melissapan/harnesstax @ 3131f46 (the release behind arXiv:2612.05657v1)
     │  only files missing from Drive, or not matching SHA256SUMS
     ▼
Google Drive  MyDrive/cloud-chamber/third-party/melissapan__harnesstax/     the release copy (16.6 GB)
     │  copied to the Colab machine, every file checked against SHA256SUMS
     ▼
Colab disk    /content/harnesstax-data          HARNESSTAX_DATA for paper/run_all.py and paper/tests
     │  run_all.py (the preset's figures and tables), then pytest (the preset's tests)
     ▼
Google Drive  MyDrive/cloud-chamber/harnesstax-repro/<UTC time>/
              out/            the rebuilt figures (PDF) and tables (LaTeX)
              logs/           run_all.log, pytest.log, junit.xml
              summary.json    versions of code and data, test counts, failures, files fetched from Hugging Face
              results.zip     all of the above
```

The Drive copy is a mirror that repairs itself: the runner reads each file from Drive first and downloads it from
Hugging Face only when Drive lacks it or it fails its checksum, then writes the good copy back to Drive. A first run
with an empty Drive folder fills it; later runs read Drive, which is faster than Hugging Face from Colab. The code
reads a local copy, not Drive itself, because the paper's code opens thousands of archives and Drive is slow at that.

## Running it

Open the notebook in Colab (badge above), pick a **High-RAM** runtime, and **Runtime → Run all**. The settings cell:

| Setting | Default | Meaning |
|---|---|---|
| `PRESET` | `full` | `full`: all 58 figures and tables, every test. `refusals`: Tables 3, 8 and 9 and their tests only |
| `REF` | `main` | Branch, tag or commit of this repository to run, e.g. a pull request's branch |
| `USE_DRIVE` | on | Off: download straight from Hugging Face and keep the results on the Colab machine |
| `DRIVE_FOLDER`, `MIRROR`, `RESULTS` | `cloud-chamber`, `third-party/melissapan__harnesstax`, `harnesstax-repro` | Where the release copy and the results live in Drive |

Both presets need a High-RAM runtime (51 GB). The refusal scan in `paper/harnesstax_paper/refusals.py` reads Claude
Code logs of up to 0.8 GB, about 4 GB per worker; on a standard runtime (12.7 GB) its workers run out of memory, and
Tables 3, 8 and 9 and 13 tests fail. The notebook warns when the runtime is too small.

Results of the full run on 2026-12-12: all 58 figures and tables rebuilt; 294 tests pass and 7 are the expected
failures that [`paper/README.md`](../paper/README.md#what-is-not-reproduced) documents.

## The runner outside Colab

`paper/reproduce.py` needs only Python and, for the paper's code, `paper/requirements.txt`:

```bash
pip install -r paper/requirements.txt
python paper/reproduce.py --data ~/harnesstax-data                      # everything, data from Hugging Face
python paper/reproduce.py --data ~/harnesstax-data --mirror /mnt/drive/melissapan__harnesstax --results ./results
python paper/reproduce.py --data paper/data --skip-data --only "table 2" \
    --tests "tests/test_harness_comparison.py -k examples_table"         # one table against data already here
```

`--preset`, `--only` and `--tests` choose what runs (`--only` and `--tests` are quoted lists of `run_all.py` and
`pytest` arguments). `--skip-data` uses `--data` as it is. The exit status is nonzero if `run_all.py` or `pytest`
failed. In Python, `reproduce.reproduce(...)` does all of it, and `stage_data`, `run_paper`, `summarize` and `save` are the
separate steps.
