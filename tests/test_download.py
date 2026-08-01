import hashlib
from pathlib import Path

import pytest

from pde_mlops.download import download_file, md5sum


def test_download_file_verifies_checksum(tmp_path: Path) -> None:
    source = tmp_path / "source.bin"
    source.write_bytes(b"experimental velocity data")
    expected = hashlib.md5(source.read_bytes(), usedforsecurity=False).hexdigest()
    destination = tmp_path / "raw" / "dataset.bin"

    result = download_file(source.as_uri(), destination, expected)

    assert result == destination
    assert destination.read_bytes() == source.read_bytes()
    assert md5sum(destination) == expected


def test_bad_checksum_removes_partial_file(tmp_path: Path) -> None:
    source = tmp_path / "source.bin"
    source.write_bytes(b"not the expected bytes")
    destination = tmp_path / "dataset.bin"

    with pytest.raises(ValueError, match="checksum"):
        download_file(source.as_uri(), destination, "0" * 32)

    assert not destination.exists()
    assert not destination.with_suffix(".bin.part").exists()
