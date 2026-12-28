from snowfx.reports.categories import ENGINES, rows, summarize


def _r(engine, status="No Anomaly Detected", ex="completed"):
    return {"engine": engine, "exec_status": ex, "findings": [{"status": status}]}


def test_ai_categories_never_report_a_clean_result():
    out = summarize([_r(n) for n in ENGINES["forgery"] + ENGINES["editing"]])
    assert out["forgery"]["outcome"] == out["editing"]["outcome"] == "no_anomaly"
    assert out["ai_generated"]["outcome"] == out["ai_edited"]["outcome"] == "insufficient"


def test_partial_failed_and_flagged_runs():
    assert summarize([_r("copy_move")])["forgery"]["outcome"] == "insufficient"
    failed = [_r("copy_move", ex="failed", status="Inconclusive"), _r("splicing"), _r("fusion")]
    assert summarize(failed)["forgery"]["outcome"] == "inconclusive"
    again = [_r("copy_move", "Anomaly Detected"), _r("copy_move")]
    assert summarize(again)["forgery"]["outcome"] == "detected"


def test_rows_exist_in_both_languages():
    for lang in ("en", "ar"):
        assert len(rows(summarize([]), lang)) == 5


def test_basis_does_not_repeat_flagged_engines_or_hide_the_declaration():
    decl = {"engine": "metadata", "exec_status": "completed",
            "findings": [{"status": "Anomaly Detected", "measurements": {"ai_declaration": "generated"}}]}
    table = rows(summarize([_r("ela", "Anomaly Detected"), decl]), "en")
    assert table[2][2].count("ela") == 1
    assert "Declared in file metadata" in table[4][2] and "Nothing was tested" not in table[4][2]


def test_confounded_flags_are_kept_and_labelled_weak():
    out = summarize([_r("splicing", "Anomaly Detected")])
    assert out["forgery"]["outcome"] == "detected"
    assert "Weak evidence: splicing" in rows(out, "en")[1][2]
    assert "Weak evidence" not in rows(summarize([_r("copy_move", "Anomaly Detected")]), "en")[1][2]
