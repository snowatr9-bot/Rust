import numpy as np
from PIL import Image

from snowfx.core.engine import ExecStatus, RunContext
from snowfx.engines import load_all


def test_no_engine_fails_on_truncated_jpeg(tmp_path):
    pix = np.random.default_rng(1).integers(0, 255, (384, 512, 3), dtype=np.uint8)
    Image.fromarray(pix).save(tmp_path / "a.jpg")
    bad = tmp_path / "bad.jpg"
    bad.write_bytes((tmp_path / "a.jpg").read_bytes()[:700])
    for name, engine in load_all().items():
        res = engine.execute(RunContext(str(bad), "0" * 64, str(tmp_path / name)))
        assert res.exec_status != ExecStatus.FAILED, (name, res.error)
