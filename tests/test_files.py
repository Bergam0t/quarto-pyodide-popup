"""The `files` option."""

import pytest
from playwright.sync_api import expect

BODY = """
## One

Text.
"""

OPTIONS = """
files:
  - my_data/patients_2024_q1.csv
  - helpers.py
  - mypkg/__init__.py
  - missing.csv
  - C:\\data\\absolute.csv
"""

FILES = {
    "my_data/patients_2024_q1.csv": "nurse,patients\nA,4\nB,7\n",
    # Nothing else imports numpy, so it has to be loaded for the helper's sake
    "helpers.py": "import numpy as np\n\ndef total(values):\n    return int(np.sum(values))\n",
    "mypkg/__init__.py": "NAME = 'mypkg, café'\n",
}

CODE = """import pandas as pd
import helpers, mypkg
df = pd.read_csv("my_data/patients_2024_q1.csv")
print(helpers.total(df.patients), mypkg.NAME)
"""


@pytest.fixture(scope="module")
def rendered(site):
    path, output = site.render("files", BODY, options=OPTIONS, files=FILES)
    return path, output


def check_files_work(deck):
    expect(deck.run(CODE).locator(".pp-stdout")).to_have_text("11 mypkg, café\n")


def test_bad_names_are_reported(rendered):
    _, output = rendered
    assert "could not read the file missing.csv" in output
    assert "relative to the deck, leaving out C:\\data\\absolute.csv" in output


def test_files_can_be_read_and_imported(deck, site, rendered):
    deck.open(site.address(rendered[0]))
    deck.open_scratchpad()
    check_files_work(deck)


def test_files_are_back_after_a_restart(deck, site, rendered):
    deck.open(site.address(rendered[0]))
    deck.open_scratchpad()
    deck.editor.fill("while True:\n    pass")
    deck.editor.press("Control+Enter")
    expect(deck.status).to_have_text("Running…", timeout=120_000)
    deck.page.get_by_role("button", name="■ Stop").click()
    check_files_work(deck)


def test_opened_from_disk(deck, rendered):
    deck.open(rendered[0].as_uri())
    deck.open_scratchpad()
    check_files_work(deck)
