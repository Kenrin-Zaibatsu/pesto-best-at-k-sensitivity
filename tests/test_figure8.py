"""Verify the stored calibration and residuals without the private chart or PDF libraries."""
from fractions import Fraction
from itertools import product
import json

import pytest

from verify_figure8 import REPORT, measure, residuals


def test_figure8_matches_reconstructed_scores(exported):
    report = json.loads(REPORT.read_bytes())
    markers = report["markers"]
    keys = {(m["task"], m["adviser"], m["k"]) for m in markers}
    assert keys == set(product(("nanoGPT", "GRPO"), ("Base", "PESTO"), range(1, 9)))
    assert report["chart"]["n_markers"] == len(markers) == 32
    assert report["pass"] and report["all_32_pass"]
    for row in markers:
        task, adviser, k = row["task"], row["adviser"], row["k"]
        curve = exported["reconstruct"]["pools"][f"{task}_{adviser}"]["curve"]
        expected = Fraction(curve[str(k)]["value_frac"])
        if task == "GRPO":
            expected *= 100  # The figure uses percent. The ledger uses proportions.
        assert Fraction(row["expected_fraction"]) == expected
        assert abs(row["dx_px"]) < 2
        assert abs(row["dy_px"]) < 2 < row["tolerance_px"]
        assert row["within_tolerance"]
    worst = max(markers, key=lambda m: abs(m["dy_px"]))
    assert (worst["task"], worst["adviser"], worst["k"]) == ("nanoGPT", "Base", 4)
    assert round(abs(worst["dy_px"]), 6) == report["max_residual_px"] == 0.771143
    clipped = next(m for m in markers if (m["task"], m["adviser"], m["k"]) == ("GRPO", "PESTO", 2))
    assert clipped["solid_pixels"] == 196
    assert round(abs(clipped["dy_px"]), 6) == report["notable_residual_px"] == 0.110408


def test_figure8_recomputes_from_coordinates_and_detects_displacement():
    saved = json.loads(REPORT.read_bytes())
    boxes = {(m["task"], m["adviser"], m["k"]):
             (m["x_lo"], m["x_hi"], m["y_lo"], m["y_hi"], m["solid_pixels"])
             for m in saved["markers"]}
    assert residuals(saved["axes"], boxes) == saved
    # Shift a full marker three native pixels down. Regression must use the
    # fixed grid, so the displaced point cannot change its own expected value.
    key = ("nanoGPT", "Base", 4)
    x0, x1, y0, y1, count = boxes[key]
    boxes[key] = (x0, x1, y0 + 3, y1 + 3, count)
    shifted = residuals(saved["axes"], boxes)
    assert not shifted["pass"]
    assert sum(not m["within_tolerance"] for m in shifted["markers"]) == 1


def test_figure8_rejects_another_source(tmp_path):
    other = tmp_path / "other.pdf"
    other.write_bytes(b"incorrect source")
    with pytest.raises(ValueError, match="frozen"):
        measure(other)
