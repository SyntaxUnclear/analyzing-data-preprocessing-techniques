# WSL helper scripts

Run from a WSL (Ubuntu/Debian) terminal in the repository root.

```bash
bash scripts/wsl_setup.sh       # JDK 17, uv, Python 3.11, pinned packages, runs the tests
bash scripts/download_data.sh   # the 21 paper Parquet files, then inventory validation
bash scripts/run.sh smoke       # 2,000 rows per class, end-to-end check
bash scripts/run.sh dev-quick   # 100,000 rows per class, both protocols, 1 fit per model
bash scripts/run.sh dev-paper   # paper-compatible protocol, warm-up + 3 timed fits
bash scripts/run.sh full-fall22 # every UWF-ZeekDataFall22 row, paper-compatible protocol
```

`python scripts/timestamp_check.py` (inside the project environment) lists which weeks hold
benign and attack traffic and tests a linear SVM with and without the timestamp.

Notes from the 2026-12-05 run:

- **Memory.** WSL defaults to half the machine's RAM. A timed run was killed by the
  Linux out-of-memory killer at 15 GB. Setting `memory=24GB` and `swap=16GB` under
  `[wsl2]` in `%UserProfile%\.wslconfig`, then `wsl --shutdown`, fixed it.
- **Spark scratch files.** `_env.sh` points `SPARK_LOCAL_DIRS` at
  `~/.cache/zeek-repro-spark` so scratch files stay on disk where `/tmp` is RAM-backed.
- **Download layout.** `download_data.sh` passes `--force-directories` to wget. Without
  it, wget saves every file flat into `data/raw` and the loader finds nothing.
- **Results are written when a run ends.** `run.sh` runs each dataset separately so a
  late failure does not lose finished work.
- **Run times on a 32-thread desktop:** `dev-quick` about 2.5 hours in total,
  `full-fall22` 76 minutes, `dev-paper` about 2 hours.
- The virtual environment lives in `~/.venvs/zeek-repro`; the repo, data and results
  stay in the working tree.
