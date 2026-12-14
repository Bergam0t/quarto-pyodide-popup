# pyodide-popup

A Quarto extension for revealjs presentations: bring up a Python window over
your slides, demonstrate something, and dismiss it again. Python runs in the
browser with [Pyodide](https://pyodide.org), so there is no server to set up.

## Install

Copy `_extensions/pyodide-popup` into your project's `_extensions` folder, then:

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

In any format other than revealjs the block stays an ordinary Python code block.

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

### In the window

| Do this | To |
|---|---|
| Ctrl+Enter or Shift+Enter | run the code, or just the selected part |
| Ctrl+L | clear the scratchpad (code, output and variables) |
| Stop | interrupt a stuck run (Python restarts) |
| A− / A+ | change the text size |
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
| `.pyodide-try` | | adds the button (needed for the two below) |
| `show-code="true"` | `"false"` | shows the code on the slide, above the button |
| `label="Run this"` | `"Try it"` | changes the button's text |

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
| `font-size` | `20` | text size in the window, in pixels |
| `pyodide-version` | `"314.0.8"` | version of Pyodide to load |

### Packages

Imports of packages that ship with Pyodide (numpy, pandas, matplotlib and so on)
are loaded automatically. List anything else from PyPI under `packages`; it must
be pure Python or built for Pyodide.

## Good to know

- Nothing is downloaded until the window is first opened, unless `preload: idle`.
  The first start takes a while, so open it once before you present, or preload.
- It needs an internet connection: Pyodide, the editor and plotly.js come from
  CDNs. If the editor can't be loaded, a plain text box is used instead.
- `input()` isn't available.

## Test deck

[Try it in your browser](https://sammirosser.com/quarto-pyodide-popup/), or preview it locally:

`quarto preview example-revealjs.qmd`

## Acknowledgements

- [coatless-quarto/pyodide](https://github.com/coatless-quarto/pyodide), which
  showed what's possible with Pyodide in Quarto. No code is shared with it.
- [Pyodide](https://pyodide.org) (MPL-2.0), which runs Python in the browser.
- [CodeMirror](https://codemirror.net) (MIT), the code editor.
- [plotly.js](https://github.com/plotly/plotly.js) (MIT), which draws Plotly
  figures.

Pyodide, CodeMirror and plotly.js are loaded from CDNs when the deck runs; none
is bundled with this extension.

## Generative AI use disclosure and policy

This extension has been written by Claude (Opus 5.5 and Sonnet 5.5).

Unlike my core repositories, where all AI-generated code is reviewed, this is just a small helper for slide generation. I have not reviewed all AI-generated code in this instance, but have tested the resulting extension in my own projects.

We are happy to accept AI-supported contributions to this extension, but reserve the right to reject pull requests which are not felt to add value to the project.

### A note about AI usage from Sammi

I've been coding for over ten years, love the act of coding, and have significant concerns about the ethics and environmental impact of AI. However, I can't deny its utility as a solo maintainer when it comes to making all the features I want to include in my projects a reality. I hope you find these projects useful enough to help offset some of the downsides of AI, and will use them to help do some good in the world, or at least use them to claw back some of your time so you can spend more of it enjoying being human. For my part, I will continue to use AI critically and carefully, and I will try to make environmentally-conscious choices in my personal life to help balance the scales.
