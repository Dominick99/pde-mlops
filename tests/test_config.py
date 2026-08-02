from pathlib import Path

from pde_mlops.config import load_config


def test_prototype_config_loads() -> None:
    config = load_config(Path("configs/prototype.yaml"))

    assert config.dataset.reynolds_number == 413
    assert config.dataset.expected_variables == ("u", "v", "x", "y")
    assert config.paths.raw_dir == Path("data/raw")
