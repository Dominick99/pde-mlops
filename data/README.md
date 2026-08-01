# Data directory

Data files are deliberately excluded from Git.

- `raw/` contains immutable files downloaded from the original publisher.
- `processed/` will contain deterministic derivatives used for training.

Do not manually edit anything under `raw/`. Recreate it with
`scripts/download_data.py`. The first prototype uses the dataset documented in
the repository README and `configs/prototype.yaml`.
