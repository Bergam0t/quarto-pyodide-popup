"""Styling the window: the CSS variables, `popup-class` and `is-scratchpad`."""

import pytest
from playwright.sync_api import expect

BODY = """
## Default

```{=html}
<style>
.pyodide-popup.light {
  --pp-bg: rgb(250, 250, 250);
  --pp-editor-bg: rgb(240, 240, 240);
  --pp-syntax-keyword: rgb(0, 0, 200);
}
.pyodide-popup.is-scratchpad {
  --pp-bg: rgb(1, 2, 3);
}
</style>
```

```{.python .pyodide-try}
import math
```

## Light

```{.python .pyodide-try popup-class="light"}
import math
```

## Two

```{.python .pyodide-try popup-class="first second"}
x = 1
```

## Around

::: {popup-class="wrapped"}
```python
y = 2
```
:::

## Shown

```{.python .pyodide-try show-code="true" popup-class="shown"}
z = 3
```
"""

# One Dark's, which the defaults keep
DEFAULT_BG = "rgb(30, 33, 39)"
DEFAULT_EDITOR_BG = "rgb(40, 44, 52)"
DEFAULT_KEYWORD = "rgb(198, 120, 221)"


@pytest.fixture(scope="module")
def rendered(site):
    path, _ = site.render("style", BODY, options="try-all: true")
    return path


@pytest.fixture(scope="module")
def address(site, rendered):
    return site.address(rendered)


def colour(locator, prop):
    return locator.evaluate(f"(node, prop) => getComputedStyle(node)[prop]", prop)


def panel_bg(deck):
    return colour(deck.page.locator(".pp-panel"), "backgroundColor")


def editor_bg(deck):
    return colour(deck.page.locator(".pp-editor .cm-editor"), "backgroundColor")


def keyword(deck):
    token = deck.editor.get_by_text("import", exact=True)
    expect(token).to_be_visible()
    return colour(token, "color")


def window_classes(deck):
    return deck.window.evaluate("node => Array.from(node.classList)")


def test_default_look_is_unchanged(deck, address):
    deck.open(address)
    deck.try_it(1)
    assert window_classes(deck) == ["pyodide-popup"]
    assert panel_bg(deck) == DEFAULT_BG
    assert editor_bg(deck) == DEFAULT_EDITOR_BG
    assert keyword(deck) == DEFAULT_KEYWORD


def test_popup_class_styles_that_window_only(deck, address):
    deck.open(address)
    deck.try_it(2)
    assert "light" in window_classes(deck)
    assert panel_bg(deck) == "rgb(250, 250, 250)"
    assert editor_bg(deck) == "rgb(240, 240, 240)"
    assert keyword(deck) == "rgb(0, 0, 200)"
    deck.close()

    # Gone again for the next button
    deck.try_it(1)
    assert "light" not in window_classes(deck)
    assert panel_bg(deck) == DEFAULT_BG
    assert keyword(deck) == DEFAULT_KEYWORD


def test_several_classes(deck, address):
    deck.open(address)
    deck.try_it(3)
    assert {"first", "second"} <= set(window_classes(deck))


def test_popup_class_on_a_div_reaches_try_all_buttons(deck, address):
    deck.open(address)
    deck.try_it(4)
    assert "wrapped" in window_classes(deck)


def test_scratchpad_has_its_own_class(deck, address):
    deck.open(address)
    deck.try_it(2)
    deck.close()

    deck.open_scratchpad()
    assert window_classes(deck) == ["pyodide-popup", "is-scratchpad"]
    assert panel_bg(deck) == "rgb(1, 2, 3)"
    deck.close()

    deck.try_it(1)
    assert "is-scratchpad" not in window_classes(deck)


def test_popup_class_is_not_on_the_code_shown(rendered):
    html = rendered.read_text(encoding="utf-8")
    assert html.count('data-popup-class="shown"') == 1
    assert '<button type="button" class="pyodide-popup-try" data-snippet="4" data-popup-class="shown">' in html
