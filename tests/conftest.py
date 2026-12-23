"""Run generators as a user would, with all writes confined to pytest scratch space."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
GENERATORS = {
    "reconstruct": "reconstruction.json",
    "omission": "omission.json",
    "decomposition": "decomposition.json",
}


def copy_project(folder):
    for subdir in ("src", "data"):
        shutil.copytree(ROOT / subdir, folder / subdir, ignore=shutil.ignore_patterns("__pycache__"))
    return folder


def run_generator(folder, name, *, optimized=False):
    flags = ["-O"] if optimized else []
    return subprocess.run(
        [sys.executable, "-B", *flags, f"src/{name}.py"],
        cwd=folder, capture_output=True, text=True, timeout=30,
    )


@pytest.fixture(scope="session")
def rebuilt(tmp_path_factory):
    folder = copy_project(tmp_path_factory.mktemp("rebuild"))
    for name in GENERATORS:
        run = run_generator(folder, name)
        assert run.returncode == 0, run.stderr
    return folder / "results"


@pytest.fixture(scope="session")
def exported(rebuilt):
    return {name: json.loads((rebuilt / filename).read_bytes())
            for name, filename in GENERATORS.items()}
