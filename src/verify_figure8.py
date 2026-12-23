"""Remeasure Figure 8 from the pinned v1 PDF, keeping image data in memory.

Adapted from the project's 2026-12-21 Codex figure check. Only remeasurement
needs PyMuPDF and NumPy. Normal tests can use the recorded measurements.
"""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import linear_regression

if __package__:
    from .load_ledger import load_ledger, scores_as_fractions
else:
    from load_ledger import load_ledger, scores_as_fractions


PDF_HASH = "fa3bc2b9c5f9f08b003515c5d303372e7c12daadcd6cde2256cc01832e2a7dfb"
REPORT = Path(__file__).resolve().parents[1] / "results" / "figure8_residuals.json"
PANELS = {
    # Bounds are columns of the grid in the native chart. Omit the clipped 50% line.
    "nanoGPT": (213, 1272, [3.45, 3.40, 3.35, 3.30, 3.25]),
    "GRPO": (1664, 2724, [48, 46, 44, 42, 40, 38]),
}
FILLS = {"Base": (187, 204, 51), "PESTO": (119, 170, 221)}


def marker_boxes(panel, color):
    """Four-connected solid fills, excluding the legend, curves and annotations."""
    mask = (panel == color).all(axis=2)
    mask[:140] = False
    mask[720:] = False
    pixels = set(zip(*mask.nonzero()))
    boxes = []
    while pixels:
        group = [pixels.pop()]
        for y, x in group:
            for neighbor in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if neighbor in pixels:
                    pixels.remove(neighbor)
                    group.append(neighbor)
        ys, xs = zip(*group)
        if 14 <= max(xs) - min(xs) + 1 <= 17 and 14 <= max(ys) - min(ys) + 1 <= 17:
            boxes.append((int(min(xs)), int(max(xs)), int(min(ys)), int(max(ys)), len(group)))
    if len(boxes) != 8:
        raise ValueError(f"Expected eight readable markers with RGB {color}, found {len(boxes)}")
    return sorted(boxes)


def measure(pdf):
    """Find grid lines, budget labels and marker bounds before reading any scores."""
    source = pdf.read_bytes()
    if sha256(source).hexdigest() != PDF_HASH:
        raise ValueError("Expected the frozen arXiv:2612.15445v1 PDF")
    import numpy as np
    import pymupdf

    with pymupdf.open(stream=source, filetype="pdf") as doc:
        ids = [r[0] for r in doc[11].get_images() if r[2:4] == (2760, 1005)]
        if len(ids) != 1:
            raise ValueError("Expected exactly one 2760 × 1005 chart on page 12")
        image = pymupdf.Pixmap(doc, ids[0])
        rgb = np.frombuffer(image.samples, dtype=np.uint8).reshape((1005, 2760, 3))

    axes, boxes = {}, {}
    for task, (left, right, ticks) in PANELS.items():
        panel = rgb[:, left:right]
        # Three consecutive rows with more than half the grid width in solid #f4f4f4.
        grid = (panel == 244).all(axis=2).sum(axis=1) > (right - left) / 2
        y = np.flatnonzero(grid[:-2] & grid[1:-1] & grid[2:]) + 1
        # Find the edges of the eight printed budget digits along the bottom axis.
        digits = (panel[745:785] < 150).all(axis=2).any(axis=0)
        edges = np.flatnonzero(np.diff(np.r_[False, digits, False])) + left
        if len(y) != len(ticks) or len(edges) != 16:
            raise ValueError(f"{task}: unclear grid or budget labels")
        x = (edges[::2] + edges[1::2] - 1) / 2
        axes[task] = {"values": ticks, "grid_y_px": y.tolist(), "budget_x_px": x.tolist()}
        for adviser, color in FILLS.items():
            for k, (x0, x1, y0, y1, count) in enumerate(marker_boxes(panel, color), 1):
                boxes[task, adviser, k] = (left + x0, left + x1, y0, y1, count)
    return axes, boxes


def residuals(axes, boxes):
    """Compare the image observations with the best score over every size-k subset."""
    _, by_pool = load_ledger()
    scores = scores_as_fractions(by_pool)
    records = []
    for task, axis in axes.items():
        xs, xi = linear_regression(range(1, 9), axis["budget_x_px"])
        ys, yi = linear_regression(axis["values"], axis["grid_y_px"])
        winner, scale, unit = (min, 1, "loss") if task == "nanoGPT" else (max, 100, "percent")
        tolerance = 2 + abs(ys) * scale * 0.00005
        for adviser in FILLS:
            for k in range(1, 9):
                x0, x1, y0, y1, count = boxes[task, adviser, k]
                x, y = (x0 + x1) / 2, (y0 + y1) / 2
                x_fit = xs * k + xi
                if abs(x - x_fit) >= 2:
                    raise ValueError(f"{task} {adviser} k={k}: marker not aligned with budget")
                pool = scores[f"{task}_{adviser}"]
                best = [winner(draw) for draw in combinations(pool, k)]
                expected = sum(best, Fraction(0)) * scale / len(best)
                y_fit = ys * float(expected) + yi
                records.append({
                    "task": task, "adviser": adviser, "k": k, "unit": unit,
                    "expected_fraction": str(expected),
                    "x_lo": x0, "x_hi": x1, "y_lo": y0, "y_hi": y1, "solid_pixels": count,
                    "x_px": x, "y_px": y,
                    "x_fit_px": round(x_fit, 8), "y_fit_px": round(y_fit, 8),
                    "dx_px": round(x - x_fit, 8), "dy_px": round(y - y_fit, 8),
                    "tolerance_px": round(tolerance, 8), "within_tolerance": abs(y - y_fit) <= tolerance,
                })
    worst = max(records, key=lambda r: abs(r["dy_px"]))
    obscured = next(r for r in records if (r["task"], r["adviser"], r["k"]) == ("GRPO", "PESTO", 2))
    passed = len(records) == 32 and all(r["within_tolerance"] for r in records)
    return {
        "description": "Figure 8, arXiv:2612.15445v1. Observed minus fitted coordinates in native pixels. Positive dy points down.",
        "chart": {"page": 12, "native_resolution_px": [2760, 1005], "n_markers": len(records)},
        "pdf_sha256": PDF_HASH,
        "tolerance_px": 2.0, "input_rounding_per_score": 0.00005,
        "pass": passed, "all_32_pass": passed,
        "max_residual_px": round(abs(worst["dy_px"]), 6),
        "max_residual_cell": f"{worst['task']} {worst['adviser']} k={worst['k']}",
        "notable_residual_px": round(abs(obscured["dy_px"]), 6),
        "notable_residual_cell": "GRPO PESTO k=2 (partly obscured marker)",
        "residuals_note": "Absolute vertical residuals are checked against two pixels plus input rounding on each axis. Exact values come from the tables.",
        "axes": axes, "markers": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--write", action="store_true", help="refresh the saved JSON after a passing measurement")
    args = parser.parse_args()
    report = residuals(*measure(args.pdf))
    if not report["pass"]:
        raise SystemExit(f"Figure 8 outside tolerance: {report['max_residual_cell']}")
    encoded = (json.dumps(report, indent=2) + "\n").encode("utf-8")
    if args.write:
        REPORT.parent.mkdir(exist_ok=True)
        REPORT.write_bytes(encoded)
    elif REPORT.read_bytes() != encoded:
        raise SystemExit("Measurement differs from the saved Figure 8 report")
    print(f"32 markers within tolerance. Largest absolute vertical residual: {report['max_residual_px']} px.")


if __name__ == "__main__":
    main()
