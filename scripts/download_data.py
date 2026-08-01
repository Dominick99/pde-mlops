"""Download the configured source dataset."""

from __future__ import annotations

import argparse
from pathlib import Path

from pde_mlops.config import load_config
from pde_mlops.download import download_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    destination = config.paths.raw_dir / config.dataset.filename
    result = download_file(
        config.dataset.download_url,
        destination,
        config.dataset.md5,
        force=args.force,
    )
    print(f"Dataset ready: {result}")


if __name__ == "__main__":
    main()
