import re

from snowfx.reports.findings_ar import T, annotate, translate


def test_values_are_copied_unchanged_and_unknown_text_is_left_alone():
    out = translate("focus: 3 compact outlier region(s).")
    assert out.startswith("focus: ") and "3" in out
    assert translate("Some new engine sentence.") is None


def test_every_template_keeps_its_placeholders_and_is_arabic():
    for en, ar in T.items():
        assert en.count("{}") == ar.count("{}") and re.search("[\u0600-\u06ff]", ar), en


def test_annotate_keeps_english():
    r = annotate({"findings": [{"observation": "No geometrically verified duplicated regions found.", "interpretation": ""}]})
    f = r["findings"][0]
    assert f["observation"].startswith("No ") and "observation_ar" in f and "interpretation_ar" not in f
