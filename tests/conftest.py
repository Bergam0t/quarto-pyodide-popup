"""Browser tests: render small decks with Quarto and drive them with Playwright.

Python really runs, so these need an internet connection (Pyodide comes from a
CDN). One browser context is shared by all tests, so that it is only downloaded
once; each test gets its own page and empty localStorage.
"""

import functools
import re
import shutil
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent

# For anything that waits on Python, which has to be downloaded the first time
PYTHON_TIMEOUT = 120_000

expect.set_options(timeout=10_000)


class Site:
    """A folder holding rendered decks, served over HTTP."""

    def __init__(self, root, url):
        self.root = root
        self.url = url

    def render(self, name, body, options="", files=None, to="revealjs", check=True):
        """Render a deck and return (path to the HTML, what Quarto printed).

        `options` is the YAML under `pyodide-popup:`, and `files` maps paths
        beside the deck to their contents.
        """
        folder = self.root / name
        folder.mkdir(exist_ok=True)
        shutil.copytree(ROOT / "_extensions", folder / "_extensions", dirs_exist_ok=True)
        for path, content in (files or {}).items():
            target = folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode() if isinstance(content, str) else content)

        header = ["---", "title: Test", f"format: {to}", "filters: [pyodide-popup]"]
        if options:
            header.append("pyodide-popup:")
            header += ["  " + line for line in options.strip().splitlines()]
        header.append("---")
        (folder / "deck.qmd").write_text("\n".join(header) + "\n\n" + body, encoding="utf-8")

        result = subprocess.run(
            [shutil.which("quarto"), "render", "deck.qmd"],
            cwd=folder,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if check and result.returncode:
            pytest.fail(result.stderr)
        return folder / "deck.html", result.stdout + result.stderr

    def address(self, path):
        return self.url + path.relative_to(self.root).as_posix()


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def site(tmp_path_factory):
    root = tmp_path_factory.mktemp("site")
    handler = functools.partial(QuietHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Site(root, f"http://127.0.0.1:{server.server_port}/")
    server.shutdown()


@pytest.fixture(scope="session")
def context():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        yield context
        browser.close()


class Deck:
    """One open deck."""

    def __init__(self, page):
        self.page = page
        self.window = page.locator(".pyodide-popup")
        self.title = page.locator(".pp-title")
        self.status = page.locator(".pp-status")
        self.runs = page.locator(".pp-log .pp-run")
        self.log = page.locator(".pp-log")
        self.editor = page.locator(".pp-editor .cm-content")

    def open(self, address):
        self.page.goto(address)
        self.page.wait_for_function("window.Reveal && window.Reveal.isReady()")

    def reload(self):
        self.page.reload()
        self.page.wait_for_function("window.Reveal && window.Reveal.isReady()")

    def open_scratchpad(self):
        self.page.keyboard.press("y")
        expect(self.window).to_be_visible()

    def close(self):
        self.page.keyboard.press("Escape")
        expect(self.window).to_be_hidden()

    def try_it(self, slide, label="Try it"):
        """Click a button on a slide, counting slides from 1 after the title."""
        self.page.evaluate("h => window.Reveal.slide(h)", slide)
        self.page.locator(".reveal section.present").get_by_role("button", name=label).click()
        expect(self.window).to_be_visible()

    def wait(self):
        """Until every run has finished."""
        expect(self.page.locator(".pp-log .is-pending")).to_have_count(0, timeout=PYTHON_TIMEOUT)

    def run(self, code=None):
        """Run what is in the editor, after replacing it with `code` if given."""
        expect(self.editor).to_be_visible(timeout=PYTHON_TIMEOUT)
        if code is not None:
            self.editor.fill(code)
        before = self.runs.count()
        self.editor.press("Control+Enter")
        expect(self.runs).to_have_count(before + 1)
        self.wait()
        return self.runs.last

    def ready(self):
        expect(self.status).to_have_text(re.compile("ready", re.I), timeout=PYTHON_TIMEOUT)


@pytest.fixture
def deck(context, site):
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    deck = Deck(page)
    yield deck
    # Leave the deck first, as it saves the scratchpad again on the way out
    page.goto(site.url)
    page.evaluate("window.localStorage.clear()")
    page.close()
    assert not errors, errors
