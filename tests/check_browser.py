"""Optional end-to-end checks. Run with Playwright and a local Chrome installation."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
REPORT = (ROOT / "index.html").as_uri()
EXPLORER = (ROOT / "visualizer.html").as_uri()
with (ROOT / "data/ledger.csv").open(encoding="utf-8", newline="") as f:
    SCORES = {(r["task"], r["adviser"], int(r["id"])): Fraction(r["score"]) for r in csv.DictReader(f)}


@lru_cache(maxsize=None)
def average(task, side, exclude, k):
    scores = [SCORES[task, side, i] for i in range(8) if i != exclude]
    best = min if task == "nanoGPT" else max
    return sum(map(best, combinations(scores, k)), Fraction(0)) / comb(len(scores), k)


def number(task, q, signed=False):
    v = Decimal(q.numerator) / Decimal(q.denominator)
    if task == "GRPO":
        v *= 100
    v = v.quantize(Decimal("0.001" if task == "GRPO" else "0.000001"), rounding=ROUND_HALF_UP)
    return (("+" if signed and v > 0 else "") + format(v, "f").replace("-", "−") +
            ("%" if task == "GRPO" and not signed else ""))


def verify_rows(page):
    # Exercise actual selectors, then read the live text from the table and bars.
    page.goto(EXPLORER)
    total = 0
    for task in ("nanoGPT", "GRPO"):
        page.locator(f'label:has(input[value="{task}"])').click()
        for i, j in product((None, *range(8)), repeat=2):
            b = "Base" if i is None else f"B{i}"
            p = "PESTO" if j is None else f"P{j}"
            rows, bars, maximum, disabled = page.evaluate("""([b,p]) => {
                for (const [id,value] of [['b',b],['p',p]]) {
                    const el = document.getElementById(id);
                    el.value = value;
                    el.dispatchEvent(new Event('change', {bubbles:true}));
                }
                return [Array.from(document.querySelectorAll('#scores tbody tr'),
                         r=>Array.from(r.cells,c=>c.textContent)),
                        Array.from(document.querySelectorAll('#bars button:enabled b'),n=>n.textContent),
                        +document.querySelector('#k').max, document.querySelector('#bars button:last-child').disabled];
            }""", [b, p])
            n = 8 if i is None and j is None else 7
            assert len(rows) == len(bars) == maximum == n and disabled == (n == 7)
            for k, row in enumerate(rows, 1):
                bv, pv = average(task, "Base", i, k), average(task, "PESTO", j, k)
                gap = number(task, bv-pv if task == "nanoGPT" else pv-bv, True)
                assert row == [str(k), number(task, bv), number(task, pv), gap], (task, i, j, k, row)
                assert bars[k-1] == gap
                total += 1
    assert total == 1136


def verify_interactions(page):
    page.goto(REPORT)
    page.keyboard.press("Tab")
    assert page.locator(".skip").evaluate("a=>a===document.activeElement")
    page.keyboard.press("Enter")
    assert page.url.endswith("#main")
    credits = page.locator("#credits summary")
    credits.press("Enter")
    assert page.locator("#credits > div").is_visible()
    credits.press("Space")
    assert not page.locator("#credits > div").is_visible()
    page.locator(".action").click()
    credits.click()
    assert page.locator('#credits a[href="CREDITS.md"]').is_visible()
    credits.click()
    assert "Base loss is lower by 0.000349" in page.locator("#result").inner_text()
    assert page.locator(".matrix mark").count() == 3
    for idx, (b, p, k) in enumerate([("B1","P7",3),("B5","P7",3),("B6","P7",3),
                                      ("Base","P4",7),("B7","PESTO",1)]):
        page.locator(".examples a").nth(idx).click()
        assert [page.locator("#"+s).input_value() for s in ("b","p","k")] == [b,p,str(k)]
    page.locator("#reset").click()
    assert page.locator("#b").input_value() == "Base"
    assert page.locator("#p").input_value() == "PESTO"
    page.locator("#k").press("End")
    assert "0.800 pp" in page.locator("#result").inner_text()
    assert "Eight tries require" in page.locator("#omissions").text_content()
    page.locator("#p").select_option("P4")
    assert page.locator("#k").input_value() == "7"
    assert "0.250 pp" in page.locator("#result").inner_text()
    assert "1 group from 7" in page.locator("#explain").inner_text()
    page.locator("#p").select_option("PESTO")
    page.locator("#b").select_option("B7")
    page.locator('#bars button').nth(1).press("Enter")
    assert "21 groups from 7" in page.locator("#explain").inner_text()
    assert page.locator("#bars button").nth(1).evaluate("btn=>btn===document.activeElement")
    page.locator('#plot [data-budget="1"]').click()
    assert "3.771 pp" in page.locator("#result").inner_text()
    page.locator('input[name="task"]:checked').press("ArrowLeft")
    assert page.locator("#b").input_value() == "Base"
    assert "0.173913" in page.locator("#result").inner_text()
    page.locator("#tool summary").first.press("Space")
    assert page.locator("#scores").is_visible()
    page.goto(EXPLORER+"?task=bad&k=100&b=9&p=99")
    assert page.locator("#k").input_value() == "3"


def verify_layout(page):
    for width in (320, 375, 390, 600, 768, 801, 1024, 1440):
        page.set_viewport_size({"width":width, "height":900})
        for url in (REPORT, EXPLORER, EXPLORER+"?task=GRPO&k=2&b=7&p=6"):
            page.goto(url)
            page.evaluate("document.querySelectorAll('details').forEach(d => d.open=true)")
            problems = page.evaluate("""() => [...document.querySelectorAll('body *')].filter(el =>
                el.clientWidth && el.scrollWidth-el.clientWidth > 1 &&
                !el.closest('.matrix') && el.tagName !== 'SELECT'
                ).map(el=>[el.tagName,el.className,el.scrollWidth-el.clientWidth])""")
            assert not problems, (width,url,problems)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if "visualizer" in url:
                assert page.locator("#reset").is_visible()
                assert page.evaluate("""() => {
                    const a=document.querySelector('.switch').getBoundingClientRect();
                    const b=document.querySelector('#reset').getBoundingClientRect();
                    return a.right<=b.left || a.bottom<=b.top;
                }""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default="chrome", help="Playwright browser channel")
    options = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=options.channel)
        page = browser.new_page()
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
        page.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
        verify_rows(page)
        verify_interactions(page)
        verify_layout(page)
        assert not errors, errors
        browser.close()
    print("All 1,136 displayed comparisons, keyboard and pointer controls, and eight widths passed.")


if __name__ == "__main__":
    main()
