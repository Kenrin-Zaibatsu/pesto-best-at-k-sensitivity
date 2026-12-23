"""Read the frozen PESTO scores, checking both the transcription and its metadata."""
import csv
import hashlib
import re
from fractions import Fraction
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
EXPECTED_FINGERPRINT_SHA = "8e61ef6fe91583b1bdcf4c39125c98a0840573a211517e87ae69f4b17332c943"
FIELDS = ("task", "adviser", "id", "score", "score_x10000", "direction", "unit", "page", "mechanism")
# Task and adviser order are part of the frozen fingerprint.
METRICS = {
    "nanoGPT": {"direction": "lower better", "unit": "loss (val CE)", "page": "39"},
    "GRPO": {"direction": "higher better", "unit": "accuracy (500 MATH)", "page": "40"},
}
POOL_MAP = {(t, a): f"{t}_{a}" for t in METRICS for a in ("Base", "PESTO")}
POOLS = tuple(POOL_MAP.values())


def _check_row(row, line):
    where = f"ledger.csv line {line}"
    if None in row or any(not row[key] or not row[key].strip() for key in FIELDS):
        raise ValueError(f"{where}: extra or missing field")
    task = row["task"]
    pool = POOL_MAP.get((task, row["adviser"]))
    if pool is None or not re.fullmatch(r"[0-7]", row["id"]):
        raise ValueError(f"{where}: invalid task, adviser or proposal ID")
    for key, expected in METRICS[task].items():
        if row[key] != expected:
            raise ValueError(f"{where}: {key} for {task} must be {expected!r}")

    token = row["score"]
    if not re.fullmatch(r"[0-9]+\.[0-9]{4}", token):
        raise ValueError(f"{where}: expected a score with four decimal places")
    scaled = int(token.replace(".", ""))
    if row["score_x10000"] != str(scaled):
        raise ValueError(f"{where}: score_x10000 disagrees with score {token}")
    # On a 500-item exam one correct answer is exactly 20 ten-thousandths.
    if task == "GRPO" and (scaled > 10000 or scaled % 20):
        raise ValueError(f"{where}: GRPO score {token} is not a valid count out of 500")
    return pool, int(row["id"])


def load_ledger(data_dir=None):
    """Return original rows and an ID-indexed view, rejecting drift even under -O."""
    folder = DATA if data_dir is None else Path(data_dir)
    by_pool = {name: {} for name in POOLS}
    rows = []
    with (folder / "ledger.csv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, strict=True)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("ledger.csv: unexpected header")
        for row in reader:
            pool, idx = _check_row(row, reader.line_num)
            if idx in by_pool[pool]:
                raise ValueError(f"ledger.csv: duplicate {pool} ID {idx}")
            by_pool[pool][idx] = row
            rows.append(row)

    lines = []
    for (task, adviser), pool in POOL_MAP.items():
        for idx in range(8):
            if idx not in by_pool[pool]:
                raise ValueError(f"ledger.csv: missing {pool} ID {idx}")
            score = by_pool[pool][idx]["score"]
            lines.append(f"{task},{adviser[0]}{idx},{score}\n")
    fingerprint = (folder / "scores_fingerprint.txt").read_bytes()
    if hashlib.sha256(fingerprint).hexdigest() != EXPECTED_FINGERPRINT_SHA:
        raise ValueError("scores_fingerprint.txt: frozen SHA-256 mismatch")
    if "".join(lines).encode("utf-8") != fingerprint:
        raise ValueError("ledger.csv: scores differ from the frozen fingerprint")
    return rows, by_pool


def scores_as_fractions(by_pool):
    """Return each pool in proposal-ID order, regardless of CSV row order."""
    return {p: [Fraction(by_pool[p][i]["score"]) for i in range(8)] for p in POOLS}


if __name__ == "__main__":
    rows, by_pool = load_ledger()
    print(f"ledger OK: {len(rows)} rows, metadata, fingerprint and GRPO counts verified")
    for p in POOLS:
        print(p, [by_pool[p][i]["score"] for i in range(8)])
