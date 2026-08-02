"""Configuration loading and validation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class DatasetConfig:
    """The provenance information needed to retrieve one dataset."""

    name: str
    record_url: str
    download_url: str
    filename: str
    md5: str
    expected_variables: tuple[str, ...]
    sampling_frequency_hz: float
    reynolds_number: int


@dataclass(frozen=True)
class PathsConfig:
    """Repository-relative storage locations."""

    raw_dir: Path
    processed_dir: Path
    artifacts_dir: Path


@dataclass(frozen=True)
class PrototypeConfig:
    dataset: DatasetConfig
    paths: PathsConfig


def load_config(path: Path) -> PrototypeConfig:
    """Load the prototype YAML file and fail early on missing settings."""

    with path.open("r", encoding="utf-8") as stream:
        raw: dict[str, Any] = yaml.safe_load(stream)

    try:
        dataset = raw["dataset"]
        paths = raw["paths"]
        return PrototypeConfig(
            dataset=DatasetConfig(
                name=str(dataset["name"]),
                record_url=str(dataset["record_url"]),
                download_url=str(dataset["download_url"]),
                filename=str(dataset["filename"]),
                md5=str(dataset["md5"]).lower(),
                expected_variables=tuple(dataset["expected_variables"]),
                sampling_frequency_hz=float(dataset["sampling_frequency_hz"]),
                reynolds_number=int(dataset["reynolds_number"]),
            ),
            paths=PathsConfig(
                raw_dir=Path(paths["raw_dir"]),
                processed_dir=Path(paths["processed_dir"]),
                artifacts_dir=Path(paths["artifacts_dir"]),
            ),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Invalid configuration in {path}: {error}") from error
