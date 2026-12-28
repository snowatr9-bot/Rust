import re
import shutil
import subprocess

import pytest

from test_ml_disclosure import investigation  # noqa: F401
from snowfx.reports import builder


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="pdftotext unavailable")
@pytest.mark.parametrize("lang", ["en", "ar"])
def test_cover_numbering_and_hash(store, user, investigation, lang):  # noqa: F811
    path = builder.write_pdf(store, user, investigation, "n", lang=lang)
    text = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", path, "-"], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout
    pages = text.split("\f")[:-1]
    assert len(pages) >= 3
    for number, page in enumerate(pages, 1):
        assert f"{number} / {len(pages)}" in page
    sha = store.list_evidence(user, investigation)[0]["sha256"]
    assert sha in pages[0].replace("\n", "")
