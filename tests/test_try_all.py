"""The `try-all` option: a button on every Python code block.

Executed cells are written here as the markup Quarto makes of them, so that the
tests don't need Jupyter.
"""

import json

import pytest
from playwright.sync_api import expect

BODY = """
```{.python .pyodide-setup}
print("common setup")
```

```{.python .pyodide-setup group="try-all"}
base = 10
```

## Make

```python
rows = [base, 20]
```

## Use

```python
print(sum(rows))
```

## Joined

```{.python .pyodide-try group="try-all" label="Joined"}
print(len(rows))
```

## Alone

```{.python .pyodide-try show-code="true"}
print("rows" in dir())
```

## Cell

::: {.cell}
```{.python .cell-code}
def double(value):

    return value * 2  # not an annotation
```

::: {.cell-output .cell-output-stdout}
```
some output
```
:::
:::

## Filename

```{.python filename="waits.py"}
named = 1
```

## Annotations

```python
total = 1 + 2  # <1>
print(total)   # <2>
```

1. Add them
2. Show the total

## Steps

```{.python code-line-numbers="1|2"}
first = 1
second = 2
```

## Folded

::: {.cell}
```{.python .cell-code code-fold="true"}
folded = 1
```
:::

## Column

::: {.cell output-location="column"}
```{.python .cell-code}
beside = 1
```

::: {.cell-output .cell-output-stdout}
```
1
```
:::
:::

## Later

::: {.cell output-location="slide"}
```{.python .cell-code}
onward = 1
```

::: {.cell-output .cell-output-stdout}
```
1
```
:::
:::

## Layout

::: {layout-ncol=2}
```python
left = 1
```

```python
right = 2
```
:::

## Short name

```py
short = 1
```

## Left out

```{.python .no-pyodide-try}
opted_out = 1
```

::: {.no-pyodide-try}
```python
opted_out = 2
```
:::

::: {.cell .no-pyodide-try}
```{.python .cell-code}
opted_out = 3
```
:::

```{.python .cell-code .hidden}
hidden = 1
```

```css
p { color: red; }
```

```
plain text
```

::: {.notes}
```python
for_the_speaker = 1
```
:::
"""

# The code each automatic button should hold, in document order
SOURCES = [
    "rows = [base, 20]",
    "print(sum(rows))",
    "def double(value):\n\n    return value * 2  # not an annotation",
    "named = 1",
    "total = 1 + 2\nprint(total)",
    "first = 1\nsecond = 2",
    "folded = 1",
    "beside = 1",
    "onward = 1",
    "left = 1",
    "right = 2",
    "short = 1",
]

AUTO = '.pyodide-popup-try[data-snippet^="auto-"]'
SETUP = "common setup\n"


@pytest.fixture(scope="module")
def address(site):
    path, printed = site.render("try-all", BODY, options="try-all: true")
    assert "no button has group" not in printed
    return site.address(path)


def sources(deck):
    return deck.page.locator(f"{AUTO} + script").evaluate_all(
        "nodes => nodes.map(node => JSON.parse(node.textContent))"
    )


def test_each_python_block_gets_one_button_with_its_source(deck, address):
    deck.open(address)
    found = sources(deck)
    assert [snippet["code"] for snippet in found] == SOURCES
    assert {snippet["group"] for snippet in found} == {"try-all"}
    # Those, and the two written by hand
    expect(deck.page.locator(".pyodide-popup-try")).to_have_count(len(SOURCES) + 2)
    expect(deck.page.locator("section#left-out .pyodide-popup-try")).to_have_count(0)
    expect(deck.page.locator("section#alone .pyodide-popup-try")).to_have_count(1)


def test_buttons_stay_with_their_code(deck, address):
    deck.open(address)
    page = deck.page
    # Straight after the code, inside whatever Quarto put round it
    expect(page.locator("section#cell .pyodide-popup-try-wrap + .cell-output")).to_have_count(1)
    expect(page.locator("section#filename .code-with-filename + .pyodide-popup-try-wrap")).to_have_count(1)
    expect(page.locator("section#folded details .pyodide-popup-try")).to_have_count(1)
    expect(page.locator("section#column .column").first.locator(AUTO)).to_have_count(1)
    expect(page.locator("section#later .pyodide-popup-try")).to_have_count(1)
    expect(page.locator("section#layout .quarto-layout-cell")).to_have_count(2)
    expect(page.locator("section#layout .quarto-layout-cell " + AUTO)).to_have_count(2)
    # The annotation list is still there
    expect(page.locator("section#annotations")).to_contain_text("Show the total")


def test_editor_holds_the_code(deck, address):
    deck.open(address)
    deck.try_it(5)
    expect(deck.title).to_have_text("Try it: Cell")
    expect(deck.editor.locator(".cm-line")).to_have_text(
        ["def double(value):", "", "    return value * 2  # not an annotation"]
    )


def test_automatic_buttons_share_variables(deck, address):
    deck.open(address)
    deck.try_it(1)
    deck.run()
    deck.close()

    deck.try_it(2)
    expect(deck.run().locator(".pp-stdout")).to_have_text("30\n")
    deck.close()

    # A button of the author's own can join them
    deck.try_it(3, label="Joined")
    expect(deck.run().locator(".pp-stdout")).to_have_text("2\n")
    deck.close()

    # But does not unless asked to
    deck.try_it(4)
    expect(deck.run().locator(".pp-stdout")).to_have_text(SETUP + "False\n")


def test_off_unless_asked_for(deck, site):
    for name, options in [("try-all-default", ""), ("try-all-false", "try-all: false")]:
        path, _ = site.render(name, BODY, options=options)
        deck.open(site.address(path))
        expect(deck.page.locator(".pyodide-popup-try")).to_have_count(2)


def test_none_in_print_view(deck, address):
    deck.open(address + "?print-pdf")
    expect(deck.page.locator(AUTO)).to_have_count(0)


def test_other_formats_are_untouched(site):
    path, _ = site.render("try-all-html", BODY, options="try-all: true", to="html")
    assert "PyodidePopupConfig" not in path.read_text(encoding="utf-8")


def test_config_says_whether_it_is_on(site):
    path, _ = site.render("try-all-config", "## One\n", options="try-all: true")
    html = path.read_text(encoding="utf-8")
    config = html.split("window.PyodidePopupConfig = ")[1].split(";</script>")[0]
    assert json.loads(config)["tryAll"] is True
