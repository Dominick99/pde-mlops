"""Inspect the configured dataset without loading its full arrays."""

from __future__ import annotations

import argparse
from pathlib import Path

from pde_mlops.config import load_config
from pde_mlops.inspection import inspect_mat_file, write_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    source = config.paths.raw_dir / config.dataset.filename
    report = inspect_mat_file(source, config.dataset.expected_variables)
    destination = config.paths.artifacts_dir / "data_inspection.json"
    write_report(report, destination)
    print(f"Inspection report written: {destination}")
    if report["missing_variables"]:
        missing = ", ".join(report["missing_variables"])
        raise SystemExit(f"Dataset is missing expected variables: {missing}")


if __name__ == "__main__":
    main()
