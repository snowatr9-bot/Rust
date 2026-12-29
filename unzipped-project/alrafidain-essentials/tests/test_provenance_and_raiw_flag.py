import io

from PIL import Image

from conftest import synth_scene
from snowfx.core.engine import RunContext
from snowfx.engines import load_all
from snowfx.reports.categories import summarize

URL = b"http://cv.iptc.org/newscodes/digitalsourcetype/"


def _run(name, path, tmp_path):
    return load_all()[name].execute(RunContext(str(path), "0" * 64, str(tmp_path / name)))


def _jpeg(tmp_path, name, extra=b""):
    buf = io.BytesIO()
    Image.fromarray(synth_scene(320, 240, 5)).save(buf, "JPEG")
    (tmp_path / name).write_bytes(buf.getvalue() + extra)
    return tmp_path / name


def test_generic_ai_declaration_claims_neither_generated_nor_edited(tmp_path):
    res = _run("metadata", _jpeg(tmp_path, "a.jpg", URL + b"trainedAlgorithmicMedia"), tmp_path)
    out = summarize([res.model_dump(mode="json")])
    assert out["ai_generated"]["outcome"] == out["ai_edited"]["outcome"] == "declared_unknown"
    assert not out["ai_generated"]["flagged"] and not out["ai_edited"]["flagged"]
    assert "metadata" not in out["editing"]["flagged"]


def test_no_declaration_means_no_ai_claim(tmp_path):
    res = _run("metadata", _jpeg(tmp_path, "b.jpg"), tmp_path)
    assert summarize([res.model_dump(mode="json")])["ai_generated"]["outcome"] == "insufficient"


def test_raiw_flag_path_does_not_crash(tmp_path, monkeypatch):
    import sys

    from snowfx.ai import registry
    from snowfx.engines import raiw
    monkeypatch.setattr(registry, "status", lambda *a, **k: {"state": "ready"})
    monkeypatch.setattr(load_all()["raiw_source"], "isolated", False)
    sys.path.append(raiw.VENDOR)
    from raiw_source_classify import source_classify

    class Flagged:
        def to_dict(self):
            return {"label": "x", "reason": "r", "synthetic_detected": True, "model_revision": "t"}

    monkeypatch.setattr(source_classify, "classify_source", lambda *a, **k: Flagged())
    res = _run("raiw_source", _jpeg(tmp_path, "c.jpg"), tmp_path)
    assert res.findings[0].status.value == "Anomaly Detected", res.error


def test_composite_declaration_is_ai_edited_not_generated(tmp_path):
    res = _run("metadata", _jpeg(tmp_path, "d.jpg", URL + b"compositeWithTrainedAlgorithmicMedia"), tmp_path)
    out = summarize([res.model_dump(mode="json")])
    assert out["ai_edited"]["outcome"] == "detected" and out["ai_generated"]["outcome"] != "detected"


def test_input_image_is_a_note_that_changes_no_outcome(tmp_path):
    base = URL + b"trainedAlgorithmicMedia"
    plain = _run("metadata", _jpeg(tmp_path, "e.jpg", base), tmp_path)
    noted = _run("metadata", _jpeg(tmp_path, "f.jpg", base + b" format image/jpeg relationship inputTo"), tmp_path)
    pick = lambda r: next(f for f in r.findings if f.measurements.get("ai_declaration"))
    assert pick(noted).measurements["input_image_declared"] and "inputTo" in pick(noted).interpretation
    assert not pick(plain).measurements["input_image_declared"]
    a, b = (summarize([r.model_dump(mode="json")]) for r in (plain, noted))
    assert {k: v["outcome"] for k, v in a.items()} == {k: v["outcome"] for k, v in b.items()}
