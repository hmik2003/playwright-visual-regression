"""Builds the gallery page: every baseline, and every planted change with the difference in pink."""

import json
import shutil
from html import escape
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).parent.parent
REPORT = ROOT / "report"


def figure(path: str, caption: str) -> str:
    text = escape(caption)
    return f'<figure><a href="{escape(path)}"><img src="{escape(path)}" alt="{text}" loading="lazy" /></a><figcaption>{text}</figcaption></figure>'


def section(title: str, intro: str, folder: str) -> str:
    pictures = sorted((REPORT / folder).glob("*.png"))
    if not pictures:
        return ""
    figures = "".join(figure(f"{folder}/{p.name}", p.stem.replace("-", " ").capitalize()) for p in pictures)
    return f'<h2>{title}</h2><p>{intro}</p><div class="{folder}">{figures}</div>'


shutil.copytree(ROOT / "tests" / "baselines", REPORT / "baselines", dirs_exist_ok=True)
suite = ElementTree.parse(REPORT / "junit.xml").getroot().find("testsuite")
total = int(suite.get("tests"))
failed = int(suite.get("failures")) + int(suite.get("errors")) + int(suite.get("skipped"))
result = f"{total - failed} of {total} passed"

(REPORT / "badge.json").write_text(
    json.dumps({"schemaVersion": 1, "label": "tests", "message": result, "color": "red" if failed else "brightgreen"})
)
(REPORT / "index.html").write_text(
    f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Visual tests: {result}</title>
<style>
  body {{ max-width: 80rem; margin: 3rem auto; padding: 0 1.25rem; font: 1.05rem/1.6 system-ui, sans-serif; color: #1f2937; }}
  h2 {{ margin: 3rem 0 0; }}
  .baselines {{ columns: 4 15rem; column-gap: 1.25rem; }}
  figure {{ margin: 0 0 1.5rem; break-inside: avoid; }}
  img {{ display: block; width: 100%; border: 1px solid #cbd5e1; border-radius: 6px; }}
  figcaption {{ margin-top: 0.35rem; font-size: 0.95rem; }}
</style>
</head>
<body>
<h1>Visual tests: {result}</h1>
<p>From the latest run on the main branch. <a href="https://github.com/hmik2003/playwright-visual-regression">Code on GitHub</a></p>
{section("Failed", "Expected on the left, actual in the middle, changed pixels in pink on the right.", "failed")}
{section("Planted changes", "Small mistakes put on the page on purpose. Before on the left, after in the middle, changed pixels in pink on the right.", "noticed")}
{section("Baselines", "What every page and state should look like.", "baselines")}
</body>
</html>
""",
    encoding="utf-8",
)
print(result)
