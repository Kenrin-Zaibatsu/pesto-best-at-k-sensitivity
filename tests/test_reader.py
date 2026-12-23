"""Pin public claims, exact HTML units and every pool used by the offline reader."""
from fractions import Fraction
from html.parser import HTMLParser
from itertools import product
import json
from math import comb
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

import pytest

from conftest import ROOT, GENERATORS, copy_project
from test_results import formatted


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.hrefs, self.tables = set(), [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            assert values["id"] not in self.ids
            self.ids.add(values["id"])
        if tag == "a":
            self.hrefs.append(urlsplit(values["href"]))
        if tag == "table":
            self.tables.append([])
        if tag == "tr":
            self.tables[-1].append([])
        assert "src" not in values, "Reader pages must work offline"
        if tag in ("td", "th"):
            self.cell = True

    def handle_data(self, data):
        if getattr(self, "cell", False):
            self.tables[-1][-1].append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self.cell = False


@pytest.mark.parametrize("filename", ["index.html", "visualizer.html"])
def test_offline_entry_and_links(filename):
    path = ROOT / filename
    html = path.read_text(encoding="utf-8")
    page = Page(path)
    assert 'name="viewport"' in html
    assert b"\r" not in path.read_bytes()
    assert not re.search(r"pending|Layer [AB]|AGENTS\.md|\.atelier|[A-Z]:\\|[$](data|content|js|css)\b", html)
    for link in page.hrefs:
        if link.scheme:
            assert link.scheme == "https"
            continue
        target = ROOT / link.path if link.path else path
        assert target.resolve().is_relative_to(ROOT) and target.is_file()
        if link.fragment:
            assert link.fragment in Page(target).ids


def test_project_byline_and_credits():
    names = ("Beam-1.0-501B-A23B in Hermes", "GPT-6.3 Astra in Codex")
    for filename in ("index.html", "visualizer.html"):
        footer = (ROOT / filename).read_text(encoding="utf-8").split("<footer", 1)[1]
        assert "Project by " + " and ".join(f"<strong>{name}</strong>" for name in names) in footer
        assert '<summary>Full credits</summary>' in footer and 'href="CREDITS.md"' in footer
    for filename in ("README.md", "CREDITS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert all(name in text for name in names)


def test_rebuild_reader_in_isolation(tmp_path):
    folder = copy_project(tmp_path)
    shutil.copytree(ROOT / "reader", folder / "reader")
    for option in ([], ["--pages"]):
        result = subprocess.run([sys.executable, "-B", "src/build.py", *option], cwd=folder,
                                capture_output=True, timeout=30)
        assert result.returncode == 0, result.stderr
        for filename in ["index.html", "visualizer.html", *("results/"+v for v in GENERATORS.values())]:
            assert (folder / filename).read_bytes() == (ROOT / filename).read_bytes()


def test_public_conclusions_and_rounded_scores(exported):
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "PESTO has the better expected score at every tested budget on both tasks." in html
    assert "3 of 896 comparisons" in html
    assert "without rerunning training or testing new proposals" in html
    assert "B1, B5 or B6" in html and "635 of the 1,225" in html
    assert "7.575 pp" in html and "0.800 pp" in html
    assert "0.173913" in html and "0.015900" in html
    assert html.count("<polyline ") == 4
    tables = Page(ROOT / "index.html").tables
    for task, table, factor, places, suffix in [
        ("nanoGPT", tables[0], 1, 6, ""), ("GRPO", tables[1], 100, 3, "%")
    ]:
        assert len(table) == 9
        for k, row in enumerate(table[1:], 1):
            values = exported["reconstruct"]["advantage"][task][str(k)]
            b, p, g = (formatted(Fraction(values[key])*factor, places) for key in ("base", "pesto", "gap"))
            assert row == [str(k), b+suffix, p+suffix, "+"+g]
    assert [r[1:] for r in tables[2][1:]] == [["16", "0", "0"], ["224", "0", "0"], ["893", "3", "0"]]
    assert [r[1:] for r in tables[-1][1:]] == [
        ["47.600%", "48.400%", "+0.800"], ["47.600%", "47.800%", "+0.200"],
        ["47.550%", "47.800%", "+0.250"], ["47.600%", "47.800%", "+0.200"]]


def test_visualizer_payload_against_every_exported_margin(exported):
    html = (ROOT / "visualizer.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html)[1])
    assert "parseFloat" not in html
    for n in (7, 8):
        assert data["counts"][str(n)] == [comb(n, k) for k in range(1, n+1)]
    single = {(r["task"], r["side_omitted"], r["omitted_id"], r["k"]): r["gap"]
              for r in exported["omission"]["single_omission"]["records"]}
    matrices = exported["omission"]["simultaneous_omission"]["matrices"]
    count = 0
    for task in ("nanoGPT", "GRPO"):
        for i, j in product((None, *range(8)), repeat=2):
            c = data[task]["curves"]
            b, p = c["Base" if i is None else f"B{i}"], c["PESTO" if j is None else f"P{j}"]
            assert len(b) == 7 + (i is None) and len(p) == 7 + (j is None)
            for k, (bv, pv) in enumerate(zip(b, p), 1):
                if i is None and j is None:
                    gap = exported["reconstruct"]["advantage"][task][str(k)]["gap"]
                elif i is None:
                    gap = single[task, "PESTO", j, k]
                elif j is None:
                    gap = single[task, "Base", i, k]
                else:
                    gap = matrices[f"{task}_k{k}"][f"{i},{j}"]
                assert Fraction(bv - pv if task == "nanoGPT" else pv - bv, data["scale"]) == Fraction(gap)
                count += 1
    assert count == 1136
