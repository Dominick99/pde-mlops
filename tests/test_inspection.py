from pathlib import Path

import numpy as np
from scipy.io import savemat

from pde_mlops.inspection import inspect_mat_file


def test_inspection_reports_variables_without_loading_arrays(tmp_path: Path) -> None:
    source = tmp_path / "small.mat"
    savemat(
        source,
        {
            "u": np.zeros((4, 3, 2)),
            "v": np.ones((4, 3, 2)),
            "x": np.arange(4),
            "y": np.arange(3),
        },
    )

    report = inspect_mat_file(source, ("u", "v", "x", "y"))

    assert report["format"] == "matlab-v5"
    assert report["missing_variables"] == []
    assert {item["name"] for item in report["variables"]} == {"u", "v", "x", "y"}
