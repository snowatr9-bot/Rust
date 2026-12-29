from bench.validate import auc, confusion, evaluate, leakage


def test_auc_and_ties():
    assert auc([(.1, 0), (.9, 1)]) == 1.0
    assert auc([(.5, 0), (.5, 1)]) == 0.5
    assert auc([(.5, 1)]) is None


def test_abstention_is_an_error_only_in_strict():
    items = [(1, 1), (0, 0), (1, None)]
    assert confusion(items, True)["balanced_accuracy"] == 0.75
    assert confusion(items, False)["balanced_accuracy"] == 1.0


def test_leakage_and_small_sample():
    row = lambda p, s, g, y: dict(path=p, sha256=p, group=g, split=s, label=y, task="forgery")
    assert leakage([row("a", "dev", "g", "0"), row("b", "test", "g", "1")])
    rows = [row("a.jpg", "test", "g1", "0"), row("b.jpg", "test", "g2", "1")]
    res = evaluate(rows, {"a.jpg": {"decision": "0"}, "b.jpg": {"decision": "1"}})
    assert res["forgery"]["status"] == "insufficient sample"
    assert res["ai_edited"]["status"] == "not measured"


def test_overall_needs_all_four_tasks():
    o = evaluate([], {})["overall"]
    assert o["macro_balanced_accuracy"] is None and len(o["tasks_missing"]) == 4 and not o["all_targets_met"]
