"""Rebuild the three numerical exports and two offline pages, or just the pages."""
import argparse
from fractions import Fraction
from html import escape
import json
from math import comb, lcm
from pathlib import Path
import re
from string import Template

if __package__:
    from . import decomposition, omission, reconstruct
    from .load_ledger import load_ledger
else:
    import decomposition, omission, reconstruct
    from load_ledger import load_ledger


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "reader"
TASKS = ("nanoGPT", "GRPO")
SIDES = ("Base", "PESTO")
# Averages of integer scores / 10,000 have denominators dividing this scale.
# Even after converting to percent and formatting, JS integer arithmetic stays exact.
COUNTS = {n: [comb(n, k) for k in range(1, n + 1)] for n in (7, 8)}
SCALE = 10000 * lcm(*COUNTS[7], *COUNTS[8])


def scaled(value):
    v = Fraction(value) * SCALE
    if v.denominator != 1:
        raise ValueError(f"Unexpected score precision: {value}")
    return int(v)


def display(value, places, signed=False):
    """Half up on the exact rational, including negative contributions."""
    value = Fraction(value)
    q, remainder = divmod(abs(value.numerator) * 10**places, value.denominator)
    integer, decimal = divmod(q + (2 * remainder >= value.denominator), 10**places)
    sign = "−" if value < 0 else "+" if value and signed else ""
    return f"{sign}{integer}.{decimal:0{places}d}"


def reader_data(recon, omitted, ledger):
    """Recover each reduced curve from its exact single gap. Check both axes."""
    single = {(r["task"], r["side_omitted"], r["omitted_id"], r["k"]): scaled(r["gap"])
              for r in omitted["single_omission"]["records"]}
    matrices = omitted["simultaneous_omission"]["matrices"]
    data = {"scale": SCALE, "counts": COUNTS}
    for task in TASKS:
        direction = 1 if task == "nanoGPT" else -1
        curves, scores = {}, {}
        data[task] = {"curves": curves, "scores": scores}
        for side in SIDES:
            pool = f"{task}_{side}"
            scores[side] = [[ledger[pool][i]["mechanism"], int(ledger[pool][i]["score_x10000"])]
                            for i in range(8)]
            curves[side] = [scaled(recon["pools"][pool]["curve"][str(k)]["value_frac"])
                            for k in range(1, 9)]
        for k, (b, p) in enumerate(zip(curves["Base"], curves["PESTO"]), start=1):
            if (b - p) * direction != scaled(recon["advantage"][task][str(k)]["gap"]):
                raise ValueError(f"{task} k={k}: intact gap disagrees")
        for i in range(8):
            curves[f"B{i}"] = [curves["PESTO"][k-1] + direction * single[task, "Base", i, k]
                                for k in range(1, 8)]
            curves[f"P{i}"] = [curves["Base"][k-1] - direction * single[task, "PESTO", i, k]
                                for k in range(1, 8)]
        for k in range(1, 8):
            for i in range(8):
                for j in range(8):
                    gap = (curves[f"B{i}"][k-1] - curves[f"P{j}"][k-1]) * direction
                    if gap != scaled(matrices[f"{task}_k{k}"][f"{i},{j}"]):
                        raise ValueError(f"{task} k={k}: wrong gap at B{i}, P{j}")
    return data


def table(head, rows, caption, cls=""):
    headings = "".join(f'<th scope="col">{s}</th>' for s in head)
    def row(cells):
        return ('<tr><th scope="row">' + str(cells[0]) + "</th>"
                + "".join(f"<td>{s}</td>" for s in cells[1:]) + "</tr>")
    return (f'<table class="{cls}"><caption>{caption}</caption><thead><tr>{headings}</tr></thead>'
            + "<tbody>" + "\n".join(map(row, rows)) + "</tbody></table>")


def chart(task, scores):
    """Static Figure 8 panel. Include numerical labels and distinct marker shapes."""
    loss = task == "nanoGPT"
    ticks = [3.45, 3.40, 3.35, 3.30, 3.25] if loss else [48, 46, 44, 42, 40, 38]
    lo, hi = (3.22, 3.46) if loss else (37.5, 49)
    def y(v):
        return 193 - (v-lo) * 176 / (hi-lo)
    title = "Validation loss · lower is better" if loss else "MATH accuracy · higher is better"
    svg = [f'<svg class="plot" role="img" aria-label="{task}. {title}. PESTO leads at all eight budgets." viewBox="0 0 442 234">']
    for tick in ticks:
        label = f"{tick:.2f}" if loss else f"{tick}%"
        svg.append(f'<path class="grid" d="M47 {y(tick):.2f}H425"/>'
                   f'<text x="36" y="{y(tick)+4:.2f}" text-anchor="end">{label}</text>')
    for i in range(8):
        svg.append(f'<text x="{47+i*54}" y="218" text-anchor="middle">{i+1}</text>')
    for side in SIDES:
        coords = [(47 + 54*i, y(v / SCALE * (1 if loss else 100))) for i, v in enumerate(scores[side])]
        points = " ".join(f"{x},{cy:.2f}" for x, cy in coords)
        svg.append(f'<g class="{side.lower()}"><polyline points="{points}"/>')
        for x, cy in coords:
            svg.append(f'<circle cx="{x}" cy="{cy:.2f}" r="4.3"/>' if side == "Base"
                       else f'<rect x="{x-4.3}" y="{cy-4.3:.2f}" width="8.6" height="8.6"/>')
        svg.append("</g>")
    svg.append("</svg>")
    def gain(i):
        gap = Fraction(scores["Base"][i] - scores["PESTO"][i], SCALE)
        return display(gap, 6) if loss else display(-gap*100, 3) + " pp"
    return (f'<figure><figcaption><strong>{task}</strong> {title}</figcaption>'
            + "".join(svg) + '<div class="axis">Proposals tried (k)</div>'
            + f'<div class="endpoints"><span>Mean gain <b>{gain(0)}</b></span>'
              f'<span>Best gain <b>{gain(7)}</b></span></div></figure>')


def tables(task, recon, omitted, dec):
    loss = task == "nanoGPT"
    unit = "loss" if loss else "pp"
    factor = 1 if loss else 100
    def raw(value, rank=False):
        digits = (4 if rank else 6) if loss else (1 if rank else 3)
        return display(Fraction(value) * factor, digits) + ("" if loss else "%")
    def gain(value):
        return display(Fraction(value) * factor, 6 if loss else 3, True)
    intact, pairs = [], []
    for k in range(1, 9):
        r = recon["advantage"][task][str(k)]
        intact.append([k, raw(r["base"]), raw(r["pesto"]), gain(r["gap"])])
        rec = omitted["pair_counts"][f"{task}_k{k}"]
        pairs.append([k] + [rec[col] for col in ("wins", "ties", "losses", "denom")])
    ranked = [[i, raw(r["base"], True), raw(r["pesto"], True), gain(r["contrib"])]
              for i, r in enumerate(dec[task]["rank_contributions"], start=1)]
    return {
        f"curve_{task}": table(["k", "Base", "PESTO", f"Gap ({unit})"], intact, task),
        f"pairs_{task}": table(["k", "Wins", "Ties", "Losses", "Pairs"], pairs, task),
        f"ranks_{task}": table(["Rank", "Base", "PESTO", f"Contribution ({unit})"], ranked, task),
    }


def render():
    _, ledger = load_ledger()
    def read(name):
        return json.loads((ROOT / "results" / f"{name}.json").read_bytes())
    recon, omitted, dec = map(read, ("reconstruction", "omission", "decomposition"))
    data = reader_data(recon, omitted, ledger)
    def source(name):
        return (TEMPLATES / name).read_text(encoding="utf-8").strip()
    parts = {"css": source("style.css"), "js": source("explore.js"),
             "data": json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")}
    for task in TASKS:
        parts.update(tables(task, recon, omitted, dec))
        parts[f"chart_{task}"] = chart(task, data[task]["curves"])
    rows = []
    for key, label in [
        ("8vs8_k8", "Full pools · 8 each"),
        ("remove_P4_bestavail_7vs8", "Drop P4 · Base tries 8, PESTO 7"),
        ("remove_P4_both_7", "Drop P4 · 7 each"),
        ("remove_P4_and_B7_both_7", "Drop P4 and B7 · 7 each"),
    ]:
        r = omitted["grpo_three_questions"][key]
        rows.append([label, display(Fraction(r["base"])*100, 3) + "%",
                     display(Fraction(r["pesto"])*100, 3) + "%", display(r["gap_pp"], 3, True)])
    parts["budget_table"] = table(["Proposals tried", "Base", "PESTO", "Gap (pp)"], rows,
                                   "GRPO · full pools and three ways to compare without P4", "scenario")
    b7 = dec["GRPO_delete_replace_B7"]
    parts["b7_table"] = table(["Base pool", "Base mean", "Gap (pp)"], [
        ["All eight", display(Fraction(recon["advantage"]["GRPO"]["1"]["base"])*100, 3) + "%",
         display(Fraction(dec["GRPO"]["mean_advantage"])*100, 3, True)],
        *[[label, display(Fraction(b7[f"base_mean_after_{op}"])*100, 3) + "%",
           display((Fraction(recon["advantage"]["GRPO"]["1"]["pesto"]) -
                    Fraction(b7[f"base_mean_after_{op}"]))*100, 3, True)]
          for op, label in [("delete", "Remove B7 · seven"), ("replace", "Set B7 to 36.2% · eight")]]
    ], "GRPO at k = 1 · PESTO mean stays at 45.800%", "scenario")
    pages = {}
    for page, title in [("index", "How much does one proposal matter?"), ("visualizer", "Proposal visualizer")]:
        parts["title"] = escape(title)
        parts["active_report"] = 'aria-current="page"' if page == "index" else ""
        parts["active_explorer"] = 'aria-current="page"' if page == "visualizer" else ""
        content = Template(source(f"{page}.html.in")).substitute(parts)
        html = Template(source("layout.html.in")).substitute(parts, content=content)
        if re.search(r"\$(?:data|css|js|content)\b", html):
            raise ValueError(f"{page}: unresolved template field")
        pages[f"{page}.html"] = (html + "\n").encode("utf-8")
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", action="store_true", help="use the saved numerical results")
    if not parser.parse_args().pages:
        for module in (reconstruct, omission, decomposition):
            module.main()
    for name, contents in render().items():
        (ROOT / name).write_bytes(contents)
        print(f"Wrote {name}")


if __name__ == "__main__":
    main()
