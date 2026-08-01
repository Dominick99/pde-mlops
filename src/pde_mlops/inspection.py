"""Low-memory structural inspection of MATLAB datasets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import h5py
from scipy.io import whosmat

from pde_mlops.download import md5sum

HDF5_SIGNATURE = b"\x89HDF\r\n\x1a\n"


def _is_hdf5(path: Path) -> bool:
    with path.open("rb") as stream:
        return stream.read(len(HDF5_SIGNATURE)) == HDF5_SIGNATURE


def _inspect_hdf5(path: Path) -> list[dict[str, Any]]:
    variables: list[dict[str, Any]] = []
    with h5py.File(path, "r") as dataset:

        def visit(name: str, obj: h5py.Dataset | h5py.Group) -> None:
            if isinstance(obj, h5py.Dataset):
                variables.append(
                    {"name": name, "shape": list(obj.shape), "dtype": str(obj.dtype)}
                )

        dataset.visititems(visit)
    return variables


def _inspect_mat_v5(path: Path) -> list[dict[str, Any]]:
    return [
        {"name": name, "shape": list(shape), "dtype": matlab_class}
        for name, shape, matlab_class in whosmat(path)
    ]


def inspect_mat_file(path: Path, expected_variables: tuple[str, ...]) -> dict[str, Any]:
    """Inspect array metadata without loading the full velocity fields."""

    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")

    file_format = "matlab-v7.3-hdf5" if _is_hdf5(path) else "matlab-v5"
    variables = (
        _inspect_hdf5(path)
        if file_format == "matlab-v7.3-hdf5"
        else _inspect_mat_v5(path)
    )
    observed = {variable["name"].split("/", 1)[0] for variable in variables}
    missing = sorted(set(expected_variables) - observed)

    return {
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "md5": md5sum(path),
        "format": file_format,
        "variables": variables,
        "expected_variables": list(expected_variables),
        "missing_variables": missing,
    }


def write_report(report: dict[str, Any], destination: Path) -> None:
    """Write an inspection report as deterministic, readable JSON."""

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
