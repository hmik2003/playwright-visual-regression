import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from compare import compare

ROOT = Path(__file__).parent.parent
BASELINES = Path(__file__).parent / "baselines"
REPORT = ROOT / "report"

# Letters look slightly different on every operating system, so the baselines belong to one machine:
# the Playwright Docker image. The workflow and the README command both use it.
IN_DOCKER = os.environ.get("VISUAL_BASELINES") == "docker"


def pytest_addoption(parser):
    parser.addoption("--update-baselines", action="store_true", help="save the current look as the new baselines")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def base_url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=ROOT / "site"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture
def look(page):
    """Takes a picture of the page or of one element. The clock is covered, because it is different every time."""

    def take(target=None) -> bytes:
        options = {"animations": "disabled", "caret": "hide", "mask": [page.locator("#now")], "mask_color": "#94a3b8"}
        if target:
            return target.screenshot(**options)
        return page.screenshot(full_page=True, **options)

    return take


@pytest.fixture
def matches_baseline(look, request):
    if not IN_DOCKER:
        pytest.skip("The baselines are made in Docker. The README has the command.")

    def check(name: str, target=None) -> None:
        actual = look(target)
        baseline = BASELINES / f"{name}.png"
        if request.config.getoption("--update-baselines"):
            baseline.parent.mkdir(exist_ok=True)
            baseline.write_bytes(actual)
            return
        assert baseline.exists(), f"There is no baseline for {name}. Run the 'Update baselines' workflow and check it."
        result = compare(baseline.read_bytes(), actual)
        if not result.same:
            (REPORT / "failed").mkdir(parents=True, exist_ok=True)
            result.picture.save(REPORT / "failed" / f"{name}.png")
        assert result.same, f"{name}: {result.note}. See report/failed/{name}.png"

    return check
