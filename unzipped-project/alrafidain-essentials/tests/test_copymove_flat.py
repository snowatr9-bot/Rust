import numpy as np
from PIL import Image

from snowfx.core.engine import RunContext
from snowfx.engines import load_all


def _statuses(pixels, tmp_path):
    Image.fromarray(pixels).save(tmp_path / "a.png")
    res = load_all()["copy_move"].execute(RunContext(str(tmp_path / "a.png"), "0" * 64, str(tmp_path / "o")))
    return {f.status.value for f in res.findings}


def test_uniform_image_is_not_flagged(tmp_path):
    assert "Anomaly Detected" not in _statuses(np.full((300, 300, 3), (9, 0, 0), np.uint8), tmp_path)


def test_textured_copy_is_still_flagged(tmp_path):
    a = np.random.default_rng(3).integers(0, 255, (300, 300, 3), dtype=np.uint8)
    a[180:260, 180:260] = a[30:110, 30:110]
    assert "Anomaly Detected" in _statuses(a, tmp_path)
