# Visual regression tests with Playwright and Python

[![Tests](https://github.com/hmik2003/playwright-visual-regression/actions/workflows/tests.yml/badge.svg)](https://github.com/hmik2003/playwright-visual-regression/actions/workflows/tests.yml)
[![Number of tests](https://img.shields.io/endpoint?url=https://hmik2003.github.io/playwright-visual-regression/badge.json)](https://hmik2003.github.io/playwright-visual-regression/)
![Playwright](https://img.shields.io/badge/Playwright-1.66-2EAD33?logo=playwright&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

A functional test can pass while a button sits on top of the text. These tests take a picture of every page and compare it with the approved one, pixel by pixel. They run on Route 9, a small bus website that is part of this repository.

**[Open the gallery](https://hmik2003.github.io/playwright-visual-regression/)** with all pictures from the latest run.

![A button moved by 2 pixels: before, after, and the difference in pink](docs/difference.png)

*A button moved by 2 pixels. Before, after, and the changed pixels in pink.*

## What is tested

| File | What it checks |
| --- | --- |
| [test_pages.py](tests/test_pages.py) | Three pages, on three screen sizes, in the light and the dark theme: 18 pictures |
| [test_states.py](tests/test_states.py) | Hover, keyboard focus, disabled button, form with a mistake, form after saving |
| [test_catches_changes.py](tests/test_catches_changes.py) | Plants eight small visual mistakes and checks that each one is noticed. Also checks that nothing is reported when nothing changed |
| [test_compare.py](tests/test_compare.py) | The comparison itself, with tiny pictures |

## How it stays reliable

- **More than 20 changed pixels fail the test**, out of about a million on a desktop page. The number was measured: the browser can draw 1 or 2 pixels of a round corner differently from one picture to the next, and the smallest planted mistake, a missing logo, changes 822. A limit of 5% of the page would miss seven of the eight.
- **The baselines come from one Docker image.** Letters look slightly different on Windows, macOS and Linux. CI and the command below use the same Playwright image, so a difference is always a real one.
- **The clock is covered.** It is the only part of the page that is different every time.
- **No outside website.** The pages are in [site](site), so nobody else's redesign can turn the run red.
- **Baselines never change by themselves.** A missing baseline fails. New ones are made by a [workflow](.github/workflows/update-snapshots.yml) that commits them to a branch, so a person looks at every changed picture in the pull request.

## Run it

With Docker, everything runs exactly as in CI:

```bash
docker run --rm -v "$PWD:/work" -w /work -e VISUAL_BASELINES=docker mcr.microsoft.com/playwright/python:v1.66.1-noble \
  sh -c "pip install --break-system-packages -r requirements.txt && pytest"
```

Without Docker, the tests that need the baselines are skipped, and the rest run normally:

```bash
pip install -r requirements.txt
playwright install chromium
pytest
```

When a test fails, `report/failed` has a picture with the expected look, the actual look, and the difference.
