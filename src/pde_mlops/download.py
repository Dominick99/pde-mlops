"""Reproducible, checksum-verified dataset downloads."""

from __future__ import annotations

import hashlib
import shutil
import urllib.request
from pathlib import Path


def md5sum(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Return a file's MD5 checksum.

    MD5 is used here only to match the checksum published by Zenodo, not as a
    security primitive.
    """

    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(
    url: str,
    destination: Path,
    expected_md5: str,
    *,
    force: bool = False,
) -> Path:
    """Stream a file to disk, verify it, and atomically publish it.

    Existing valid files are reused. A partial or invalid download never
    replaces the destination.
    """

    expected_md5 = expected_md5.lower()
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists() and not force:
        actual = md5sum(destination)
        if actual == expected_md5:
            return destination
        raise ValueError(
            f"Existing file has checksum {actual}, expected {expected_md5}: "
            f"{destination}. Use --force to replace it."
        )

    partial = destination.with_suffix(destination.suffix + ".part")
    partial.unlink(missing_ok=True)

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "pde-mlops/0.1 dataset downloader"},
        )
        with urllib.request.urlopen(request) as response, partial.open("wb") as out:
            shutil.copyfileobj(response, out, length=1024 * 1024)

        actual = md5sum(partial)
        if actual != expected_md5:
            raise ValueError(
                f"Downloaded file has checksum {actual}, expected {expected_md5}"
            )
        partial.replace(destination)
    except Exception:
        partial.unlink(missing_ok=True)
        raise

    return destination
