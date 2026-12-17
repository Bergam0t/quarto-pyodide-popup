# pyodide-popup

A Quarto extension for revealjs presentations: bring up a Python window over
your slides, demonstrate something, and dismiss it again. Python runs in the
browser with [Pyodide](https://pyodide.org), so there is no server to set up.

## Install

There are two steps: get the extension into your project, then turn it on in your
deck.

### 1. Add the extension to your project

Either run this in your project's folder:

```bash
quarto add Bergam0t/quarto-pyodide-popup
```

or copy `_extensions/pyodide-popup` into your project's `_extensions` folder.

### 2. Add the filter to your deck

Whichever way you added it, put this in the YAML header of your deck. The
extension does nothing without it.

```yaml
filters:
  - pyodide-popup
```

## Using it

### The scratchpad (for whoever is presenting)

Open it with **Y**, the faint **Py** button in the bottom-left corner, or
**Python scratchpad** in the Tools menu.

![](readme_assets/demo_scratchpad.gif)

- It is blank the first time. After that it remembers your code and output,
  including after a page reload (in that browser, for that deck).
- **Clear** (or Ctrl+L) wipes the code, the output and the variables.
- After a reload or a Stop, variables are gone: **Re-run all** brings them back.



### "Try it" buttons (on a slide)

Add the `.pyodide-try` class to a Python code block:

````markdown
```{.python .pyodide-try show-code="true"}
for i in range(3):
    print(i)
```
````

`show-code="true"` puts the code on the slide, with a button below it which opens
the window with that code ready to run. Each button has its own variables, and
**Reset to original** restores its code.

![](readme_assets/demo_try_button_plot.gif)

Showing the code is optional. Leave out `show-code="true"` and the slide has only
the button.

Add `autorun="true"` to run the code as soon as the window is first opened, so
that one click shows the result.

In any format other than revealjs the block stays an ordinary Python code block.

### Building on earlier slides

A setup block isn't shown on the slides. It runs first, before a button's first
run, so that the imports and data don't have to be repeated:

````markdown
```{.python .pyodide-setup}
import pandas as pd
```
````

Buttons with the same `group` share their variables, so that one slide can carry
on where another left off:

````markdown
```{.python .pyodide-try group="queue" show-code="true"}
queue = ["Ali", "Bea"]
```

```{.python .pyodide-try group="queue" show-code="true"}
queue.append("Cat")
queue
```
````

- A setup block with no `group` applies to every button. With a `group`, it
  applies only to the buttons in that group.
- Variables come from code that has been run: on the slides above, run the first
  button before the second.
- Each button still has its own code and output. **Reset to original** wipes the
  variables of the whole group, and **Re-run all** replays the group's runs in the
  order you made them.
- The scratchpad gets no setup code and shares with no button.

### A button on every code block

Rather than marking blocks one at a time, you can have a **Try it** button under
every Python code block on your slides. It is off unless you turn it on:

```yaml
pyodide-popup:
  try-all: true
```

This covers ordinary ` ```python ` blocks and the code shown by executed
`{python}` cells. Blocks with no code on the slide (`echo: false`, or in the
speaker notes) get none, and nor do `echo: fenced` cells. A folded block
(`code-fold`) shows its button once unfolded.

To leave a block out, add the class `no-pyodide-try` to it or to a div around it.
For an executed cell, use `#| classes: no-pyodide-try`.

These buttons share their variables, so the deck works like a notebook: **run**
the earlier code before the code which builds on it. The group they share is
called `try-all`, so:

- `{.python .pyodide-try group="try-all"}` joins them, for a button with its own
  `label` or `autorun`
- `{.python .pyodide-setup group="try-all"}` holds setup code for them alone

Code which reads a data file also needs it listed under
[`files`](#data-files-and-your-own-modules). The buttons take up room, so check
that slides with long code still fit.

### Data files and your own modules

List files under `files`, relative to the deck:

```yaml
pyodide-popup:
  files: [data/waits.csv, helpers.py]
```

Python then finds them at the same relative paths, so
`pd.read_csv("data/waits.csv")` and `import helpers` work as they do on your
computer.

The files are written into the deck's HTML when it renders: render again after
changing one, don't list anything private, and keep them small (there is a
warning above 5 MB).

### Customising the button

Change the text of a button with `label`:

````markdown
```{.python .pyodide-try label="Run this"}
print("hello")
```
````

Change how it looks with CSS. To restyle every button, add a stylesheet to the
deck with `css: custom.css` under `revealjs:`, containing for example:

```css
.reveal button.pyodide-popup-try,
.reveal button.pyodide-popup-try:hover {
  background: #2f6b3a;
  border-color: #2f6b3a;
  border-radius: 6px;
  color: white;
}

/* The arrow before the text: "" removes it */
.reveal button.pyodide-popup-try::before {
  content: "";
}
```

To restyle only some of them, put those blocks in a div with a class of your
choice, such as `solid`, and change `.reveal` to `.reveal .solid` in the CSS:

````markdown
::: {.solid}
```{.python .pyodide-try}
print("hello")
```
:::
````

### Styling the window

The window's colours and fonts are CSS variables, so a few lines in your deck's
stylesheet (`css: custom.css` under `revealjs:`) restyle it. To change every
window, set them on `.pyodide-popup`:

```css
.pyodide-popup {
  --pp-bg: #F3ECDA;         /* the output area */
  --pp-surface: #E8DEC4;    /* header, toolbar and editor */
  --pp-text: #13281F;
  --pp-editor-text: #13281F;
  --pp-run-bg: #1E5F55;
  --pp-syntax-keyword: #4C437F;
}
```

To style only the window that one button opens, give the block a
`popup-class`. Its window has that class while it is open:

````markdown
```{.python .pyodide-try popup-class="cream"}
print("hello")
```
````

```css
.pyodide-popup.cream {
  --pp-bg: #F3ECDA;
}
```

`popup-class` also works on a div around code blocks, which is how to reach the
buttons that `try-all` adds and executed `{python}` cells:
`::: {popup-class="cream"}`. Separate several classes with spaces. The
scratchpad's window has the class `is-scratchpad`.

The main variables:

| Variable | Sets |
|---|---|
| `--pp-bg`, `--pp-surface`, `--pp-border` | the output area; the header, toolbar and editor; the lines between them |
| `--pp-text`, `--pp-muted` | text in the window, and hints and code echoed in the output |
| `--pp-editor-bg`, `--pp-editor-text`, `--pp-caret`, `--pp-selection` | the code editor |
| `--pp-button-bg`, `--pp-button-text`, `--pp-run-bg`, `--pp-run-text` | the buttons, and the Run button |
| `--pp-result`, `--pp-stderr`, `--pp-error` | the value of the last line, warnings and errors |
| `--pp-syntax-keyword`, `-string`, `-number`, `-comment`, `-function` | syntax colours in the editor |
| `--pp-font`, `--pp-mono-font`, `--pp-radius` | fonts, and the window's rounded corners |
| `--pp-color-scheme` | `light` or `dark`, for scrollbars and checkboxes to match (unset: the deck's) |
| `--pp-editor-size` | the editor's share of the window's height, `38%` unless you drag the line above Run |

The full list, with the default value of each, is at the top of
`_extensions/pyodide-popup/pyodide-popup.css`. For a light window, set the
syntax colours too, as the defaults are made for a dark background. The example
deck has a complete light style.

### In the window

| Do this | To |
|---|---|
| Ctrl+Enter or Shift+Enter | run the code, or just the selected part |
| Ctrl+L | clear the scratchpad (code, output and variables) |
| Stop | interrupt a stuck run (Python restarts) |
| A− / A+ | change the text size |
| Drag the line above Run | share the height between output and code (double-click it to reset) |
| Esc, ✕, or click outside | close |

The value of the last line is shown, as in a notebook. pandas DataFrames show as
tables and matplotlib figures appear in the output.

### Interactive plots

[Plotly](https://plotly.com/python/) figures stay interactive: you can hover, zoom
and pan. Plotly doesn't ship with Pyodide, so list it under `packages`:

```yaml
pyodide-popup:
  packages: [plotly]
```

Then end your code with the figure, or call `fig.show()`. The first plot needs
an extra download of a few MB, so draw one before you present. Other interactive
plotting libraries, such as Altair and Bokeh, aren't supported.

Plotly's "Share chart" button is left out, as it uploads the plot's data to
Plotly's servers.

## Options

All optional.

### Button options

Set these on a code block, for example
`{.python .pyodide-try show-code="true" label="Run this"}`.

| Add to the code block | Default | What it does |
|---|---|---|
| `.pyodide-try` | | adds the button (needed for those below) |
| `show-code="true"` | `"false"` | shows the code on the slide, above the button |
| `label="Run this"` | `"Try it"` | changes the button's text |
| `autorun="true"` | `"false"` | runs the code when the window is first opened |
| `group="name"` | | shares variables with the other buttons of that name |
| `popup-class="name"` | | adds a class to its window, to [style it](#styling-the-window) with CSS |
| `.no-pyodide-try` | | leaves a block without a button when `try-all` is on |

A block with `.pyodide-setup` (and optionally `group="name"`) holds setup code
instead of making a button.

### Deck options

Set these in the YAML header of the deck:

```yaml
pyodide-popup:
  packages: [simpy]
  font-size: 24
```

| Option | Default | What it does |
|---|---|---|
| `key` | `y` | letter or digit that opens and closes the scratchpad |
| `menu` | `true` | adds **Python scratchpad** to the Tools menu |
| `button` | `true` | shows the **Py** button in the bottom-left corner |
| `preload` | `false` | `idle` starts Python in the background once the deck is ready |
| `packages` | `[]` | extra packages to install when Python starts |
| `files` | `[]` | data files and modules for the Python code to use |
| `try-all` | `false` | adds a **Try it** button to every Python code block |
| `font-size` | `20` | text size in the window, in pixels, until you press A− or A+ |
| `pyodide-version` | `"314.0.8"` | version of Pyodide to load |

### Packages

Imports of packages that ship with Pyodide (numpy, pandas, matplotlib and so on)
are loaded automatically, including those imported by your setup code and `.py`
files. List anything else from PyPI under `packages`; it must be pure Python or
built for Pyodide.

### Changing the key

**Y** is the default. To use another letter or digit, set `key`:

```yaml
pyodide-popup:
  key: "u"
```

You might need to, because Reveal keeps one action for each key. If another
extension uses the same key, only one of them works, and no warning is shown.
Press **?** to check: if this extension is missing from the list, another one
has taken its key.

Y is also chalkboard's key for the previous pen colour, so if you turn chalkboard on, move this one.

Keys already in use:

| From | Keys |
|---|---|
| Reveal | N, P, H, J, K, L, O, B, V, `.`, F, S (speaker view), G (jump to slide), A (only with auto-slide), ?, Space, Esc |
| Quarto | M (menu), E (PDF export), R (scroll view); with chalkboard also C, B, D, X, Y, Del |
| Plugins | Q (pointer); a11y: A (menu, which can be moved), T (transcript), P (pointer, when on), + - 0 |
| These extensions | fragment-toggle W, pyodide-popup Y, stlite-popup Z |
| Free | I, U, and the digits 1 to 9 |

## Good to know

- Python isn't downloaded until the window is first opened, unless
  `preload: idle`. The first start takes a while, so open it once before you
  present, or preload.
- It needs an internet connection: Pyodide and plotly.js come from CDNs. The
  editor comes with the extension.
- `input()` isn't available.

## Test deck

[Try it in your browser](https://sammirosser.com/quarto-pyodide-popup/), or preview it locally:

`quarto preview example-revealjs.qmd`

## Developing

The tests render small decks and drive them in a browser. They need Quarto and an
internet connection:

```bash
pip install -r tests/requirements.txt
playwright install chromium
pytest tests
```

The editor, `codemirror.js`, is built from exact versions in `tools/`. Node is
needed only to change them:

```bash
cd tools
npm ci
npm run build
```

## Acknowledgements

- [coatless-quarto/pyodide](https://github.com/coatless-quarto/pyodide), which
  showed what's possible with Pyodide in Quarto. No code is shared with it.
- [Pyodide](https://pyodide.org) (MPL-2.0), which runs Python in the browser.
- [CodeMirror](https://codemirror.net) (MIT), the code editor.
- [plotly.js](https://github.com/plotly/plotly.js) (MIT), which draws Plotly
  figures.

CodeMirror is bundled with this extension, and the licences of its packages are
in `codemirror.LICENSE.txt`. Pyodide and plotly.js are loaded from CDNs when the
deck runs.

## Generative AI use disclosure and policy

This extension has been written by Claude (Opus 5.5 and Sonnet 5.5).

Unlike my core repositories, where all AI-generated code is reviewed, this is just a small helper for slide generation. I have not reviewed all AI-generated code in this instance, but have tested the resulting extension in my own projects.

We are happy to accept AI-supported contributions to this extension, but reserve the right to reject pull requests which are not felt to add value to the project.

### A note about AI usage from Sammi

I've been coding for over ten years, love the act of coding, and have significant concerns about the ethics and environmental impact of AI. However, I can't deny its utility as a solo maintainer when it comes to making all the features I want to include in my projects a reality. I hope you find these projects useful enough to help offset some of the downsides of AI, and will use them to help do some good in the world, or at least use them to claw back some of your time so you can spend more of it enjoying being human. For my part, I will continue to use AI critically and carefully, and I will try to make environmentally-conscious choices in my personal life to help balance the scales.
