"""The window itself, and running code in it."""

import pytest
from playwright.sync_api import expect

BODY = """
## One

```{.python .pyodide-try show-code="true"}
print("from the slide")
```

## Two

Text.
"""


@pytest.fixture(scope="module")
def address(site):
    path, _ = site.render("window", BODY, options="packages: [plotly]")
    return site.address(path)


def slide_number(deck):
    return deck.page.evaluate("window.Reveal.getIndices().h")


def test_key_opens_and_esc_closes(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    expect(deck.title).to_have_text("Python scratchpad")
    deck.close()


def test_corner_button_opens_and_cross_closes(deck, address):
    deck.open(address)
    deck.page.locator(".pyodide-popup-corner").click()
    expect(deck.window).to_be_visible()
    deck.page.get_by_role("button", name="✕").click()
    expect(deck.window).to_be_hidden()


def test_typing_does_not_move_the_slides(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    expect(deck.editor).to_be_focused(timeout=120_000)
    for key in ["n", "Space", "ArrowRight", "ArrowDown", "PageDown"]:
        deck.page.keyboard.press(key)
    assert slide_number(deck) == 0
    deck.close()
    deck.page.keyboard.press("ArrowRight")
    assert slide_number(deck) == 1


def test_try_it_button(deck, address):
    deck.open(address)
    deck.try_it(1)
    expect(deck.title).to_have_text("Try it: One")
    expect(deck.runs).to_have_count(0)
    expect(deck.run()).to_contain_text("from the slide")


def test_output_kinds(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    expect(deck.run("print('hello')\n6 * 7").locator(".pp-stdout")).to_have_text("hello\n")
    expect(deck.runs.last.locator(".pp-result")).to_have_text("42")

    frame = deck.run("import pandas as pd\npd.DataFrame({'a': [1, 2]})")
    expect(frame.locator(".pp-html table")).to_be_visible()

    plot = deck.run("import matplotlib.pyplot as plt\nplt.plot([1, 2])\nplt.show()")
    expect(plot.locator("img.pp-figure")).to_be_visible()

    plotly = deck.run("import plotly.express as px\npx.line(y=[1, 3, 2])")
    expect(plotly.locator(".pp-plotly .main-svg").first).to_be_visible(timeout=60_000)

    error = deck.run("def divide():\n    return 1 / 0\n\ndivide()")
    expect(error.locator(".pp-error")).to_contain_text("ZeroDivisionError")
    expect(error.locator(".pp-error")).to_contain_text("return 1 / 0")


def test_stop_then_rerun_all(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    deck.run("kept = 'still here'")
    deck.editor.fill("print('looping')\nwhile True:\n    pass")
    deck.editor.press("Control+Enter")
    expect(deck.runs.last).to_contain_text("looping\n", timeout=60_000)

    deck.page.get_by_role("button", name="■ Stop").click()
    expect(deck.runs.last).to_contain_text("Stopped.")
    deck.ready()

    deck.page.get_by_role("button", name="Re-run all").click()
    deck.wait()
    # The stopped run is left out
    expect(deck.runs).to_have_count(1)
    expect(deck.run("kept").locator(".pp-result")).to_have_text("'still here'")


def editor_height(deck):
    return deck.page.locator(".pp-editor").bounding_box()["height"]


def test_drag_to_resize(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    expect(deck.editor).to_be_visible()
    original = editor_height(deck)

    splitter = deck.page.locator(".pp-splitter")
    box = splitter.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    deck.page.mouse.move(x, y)
    deck.page.mouse.down()
    deck.page.mouse.move(x, y - 75)
    deck.page.mouse.move(x, y - 150)
    deck.page.mouse.up()
    assert editor_height(deck) == pytest.approx(original + 150, abs=3)
    expect(deck.window).to_be_visible()

    # Remembered
    deck.close()
    deck.reload()
    deck.open_scratchpad()
    assert editor_height(deck) == pytest.approx(original + 150, abs=3)

    # The output keeps some room however far it is dragged
    box = splitter.bounding_box()
    deck.page.mouse.move(x, box["y"] + box["height"] / 2)
    deck.page.mouse.down()
    deck.page.mouse.move(x, 0)
    deck.page.mouse.up()
    # 80 pixels, give or take rounding to a percentage of the window
    assert deck.page.locator(".pp-transcript").bounding_box()["height"] == pytest.approx(80, abs=3)

    # Double-click goes back to the default
    splitter.dblclick()
    assert editor_height(deck) == pytest.approx(original, abs=1)

    # And the keyboard moves it too
    splitter.focus()
    deck.page.keyboard.press("ArrowUp")
    assert editor_height(deck) > original + 20


def test_scratchpad_survives_reload(deck, address):
    deck.open(address)
    deck.open_scratchpad()
    deck.run("print('remember me')")
    deck.close()

    deck.reload()
    deck.open_scratchpad()
    expect(deck.runs).to_have_count(1)
    expect(deck.runs.first).to_contain_text("remember me")
    expect(deck.editor).to_have_text("print('remember me')", timeout=60_000)


def test_editor_needs_no_download(deck, address):
    deck.page.route("**/esm.sh/**", lambda route: route.abort())
    deck.open(address)
    deck.open_scratchpad()
    expect(deck.editor).to_be_visible(timeout=1_000)
    expect(deck.page.locator(".pp-textarea")).to_have_count(0)


def test_plain_editor_if_codemirror_is_missing(deck, address):
    deck.page.route("**/codemirror.js", lambda route: route.abort())
    deck.open(address)
    deck.open_scratchpad()
    area = deck.page.locator(".pp-textarea")
    area.fill("'plain'")
    area.press("Control+Enter")
    deck.wait()
    expect(deck.runs.locator(".pp-result")).to_have_text("'plain'")


def test_single_file_deck(deck, site):
    path, _ = site.render("single", BODY, to="{revealjs: {embed-resources: true}}")
    deck.open(path.as_uri())
    deck.try_it(1)
    expect(deck.run()).to_contain_text("from the slide")
    expect(deck.page.locator(".pp-textarea")).to_have_count(0)
