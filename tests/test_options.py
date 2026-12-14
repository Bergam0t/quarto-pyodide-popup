"""Font size, packages and autorun."""

import pytest
from playwright.sync_api import expect

BODY = """
## Auto

```{.python .pyodide-try autorun="true" show-code="true"}
print("ran by itself")
```

## Manual

```{.python .pyodide-try}
print("waits to be run")
```
"""

PACKAGES = """
font-size: 30
packages: [no-such-package-pyodide-popup, simpy]
"""


@pytest.fixture(scope="module")
def address(site):
    path, _ = site.render("options", BODY, options=PACKAGES)
    return site.address(path)


def font_size(deck):
    return deck.window.evaluate("node => node.style.getPropertyValue('--pp-font-size')")


def test_font_size_option_applies_until_one_is_picked(deck, address):
    deck.open(address)
    # What earlier versions saved without being asked to
    deck.page.evaluate("window.localStorage.setItem('pyodide-popup:font-size', '12')")
    deck.open_scratchpad()
    assert font_size(deck) == "30px"
    deck.close()

    deck.reload()
    deck.open_scratchpad()
    assert font_size(deck) == "30px"
    deck.page.get_by_role("button", name="A+").click()
    assert font_size(deck) == "32px"

    deck.reload()
    deck.open_scratchpad()
    assert font_size(deck) == "32px"


def test_bad_package_does_not_block_the_others(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    run = deck.run("import simpy\n'simpy works'")
    expect(run.locator(".pp-result")).to_have_text("'simpy works'")
    warning = deck.log.locator("> pre.pp-error")
    expect(warning).to_contain_text("Could not install no-such-package-pyodide-popup")
    expect(warning).not_to_contain_text("simpy")


def test_autorun(deck, address):
    deck.open(address)
    deck.try_it(1)
    deck.wait()
    expect(deck.runs).to_have_count(1)
    expect(deck.runs.first.locator(".pp-stdout")).to_have_text("ran by itself\n", timeout=120_000)
    deck.close()

    # Only the first time
    deck.try_it(1)
    expect(deck.runs).to_have_count(1)
    deck.close()

    deck.try_it(2)
    expect(deck.runs).to_have_count(0)


def test_autorun_is_not_shown_on_the_slide(site):
    path, _ = site.render("autorun-html", BODY)
    assert 'data-autorun' not in path.read_text(encoding="utf-8")
