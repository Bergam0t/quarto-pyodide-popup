"""Setup blocks, and buttons which share variables."""

import pytest
from playwright.sync_api import expect

# The first two blocks come before any heading, where they mustn't make a slide
BODY = """
```{.python .pyodide-setup}
base = 10
print("common setup")
```

```{.python .pyodide-setup group="waits"}
waits = [base, base * 2]
```

## One

```{.python .pyodide-try group="waits" show-code="true"}
waits.append(5)
print(sum(waits))
```

## Two

```{.python .pyodide-try group="waits"}
print(len(waits))
```

## Alone

```{.python .pyodide-try}
print(base, "waits" in dir())
```

## Broken

```{.python .pyodide-setup group="broken"}
print("trying")
raise ValueError("no data")
```

```{.python .pyodide-try group="broken"}
print("never printed")
```
"""

SETUP = "common setup\n"


@pytest.fixture(scope="module")
def address(site):
    path, _ = site.render("setup", BODY)
    return site.address(path)


def output(run):
    return run.locator(".pp-stdout")


def run_slide(deck, slide):
    deck.try_it(slide)
    run = deck.run()
    deck.close()
    return run


def test_setup_blocks_are_not_on_the_slides(deck, address):
    deck.open(address)
    # The title and the four headings
    assert deck.page.evaluate("window.Reveal.getTotalSlides()") == 5
    expect(deck.page.locator(".reveal .slides")).not_to_contain_text("common setup")
    expect(deck.page.locator(".reveal .slides")).not_to_contain_text("no data")


def test_a_group_shares_variables_and_is_set_up_once(deck, address):
    deck.open(address)
    deck.try_it(1)
    expect(output(deck.run())).to_have_text(SETUP + "35\n")
    deck.close()

    deck.try_it(2)
    # Its own transcript
    expect(deck.runs).to_have_count(0)
    expect(output(deck.run())).to_have_text("3\n")


def test_other_buttons_get_only_the_common_setup(deck, address):
    deck.open(address)
    deck.try_it(1)
    deck.run()
    deck.close()
    deck.try_it(3)
    expect(output(deck.run())).to_have_text(SETUP + "10 False\n")


def test_scratchpad_gets_no_setup(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    run = deck.run("'base' in dir()")
    expect(run.locator(".pp-result")).to_have_text("False")
    expect(output(run)).to_have_count(0)


def test_reset_wipes_the_group(deck, address):
    deck.open(address)
    run_slide(deck, 1)
    deck.try_it(2)
    deck.run()
    deck.page.get_by_role("button", name="Reset to original").click()
    # Set up again, without the number slide one added
    expect(output(deck.run())).to_have_text(SETUP + "2\n")
    deck.close()

    deck.try_it(1)
    expect(deck.page.locator(".pp-banner")).to_be_visible()


def test_rerun_all_replays_the_group_in_order(deck, address):
    deck.open(address)
    run_slide(deck, 1)
    run_slide(deck, 2)

    deck.open_scratchpad()
    deck.editor.fill("while True:\n    pass")
    deck.editor.press("Control+Enter")
    expect(deck.status).to_have_text("Running…", timeout=120_000)
    deck.page.get_by_role("button", name="■ Stop").click()
    deck.close()

    # Asked for from the second button, but the first one's run comes first
    deck.try_it(2)
    deck.page.get_by_role("button", name="Re-run all").click()
    deck.wait()
    expect(output(deck.runs)).to_have_text("3\n")
    expect(deck.page.locator(".pp-banner")).to_be_hidden()
    deck.close()
    deck.try_it(1)
    expect(output(deck.runs)).to_have_text(SETUP + "35\n")


def test_failed_setup_is_reported_and_tried_again(deck, address):
    deck.open(address)
    deck.try_it(4)
    for _ in range(2):
        run = deck.run()
        expect(run.locator(".pp-error")).to_contain_text("The setup code failed")
        expect(run.locator(".pp-error")).to_contain_text("ValueError: no data")
        expect(output(run)).to_have_text(SETUP + "trying\n")


def test_other_formats_keep_the_blocks_as_code(site):
    path, _ = site.render("setup-html", BODY, to="html")
    html = path.read_text(encoding="utf-8")
    assert "common setup" in html
    assert "PyodidePopupSetup" not in html


def test_unused_setup_group_is_reported(site):
    body = '## One\n\n```{.python .pyodide-setup group="nobody"}\nx = 1\n```\n'
    _, output_text = site.render("setup-unused", body)
    assert 'no button has group="nobody"' in output_text
