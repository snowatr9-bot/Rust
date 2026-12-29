import os
import shutil

import pytest
from PIL import Image

from conftest import synth_scene
from snowfx.ai import registry
from snowfx.core.engine import RunContext
from snowfx.engines import load_all
from snowfx.reports.categories import summarize

FILE = "multi-provider-source-v12.npz"


def _run(tmp_path):
    Image.fromarray(synth_scene(512, 384, 4)).save(tmp_path / "a.jpg")
    return load_all()["raiw_source"].execute(RunContext(str(tmp_path / "a.jpg"), "0" * 64, str(tmp_path / "out")))


def test_without_weights_nothing_is_claimed(tmp_path, monkeypatch):
    monkeypatch.setenv("SNOWFX_DATA", str(tmp_path / "data"))
    res = _run(tmp_path)
    assert res.findings[0].status.value == "Inconclusive" and "not tested" in res.findings[0].observation
    assert summarize([res.model_dump(mode="json")])["ai_generated"]["outcome"] == "inconclusive"


@pytest.mark.skipif(not os.environ.get("SNOWFX_RAIW_TEST_WEIGHTS"), reason="RAIW weights not provided")
def test_real_inference_with_the_pinned_weights(tmp_path, monkeypatch):
    data = tmp_path / "data"
    target = data / "ai_models" / "raiw_source_classify"
    target.mkdir(parents=True)
    shutil.copy(os.environ["SNOWFX_RAIW_TEST_WEIGHTS"], target / FILE)
    registry.set_enabled(str(data), "raiw_source_classify", True)
    monkeypatch.setenv("SNOWFX_DATA", str(data))
    res = _run(tmp_path)
    assert res.exec_status.value == "completed", res.error
    assert "synthetic_flag" in res.findings[0].measurements
    assert res.findings[0].status.value != "No Anomaly Detected"
