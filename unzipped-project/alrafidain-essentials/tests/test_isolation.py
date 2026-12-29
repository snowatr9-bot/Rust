import os
import time

import numpy as np
from PIL import Image

from snowfx.core.engine import BaseEngine, ExecStatus, RunContext
from snowfx.engines import load_all


class Crash(BaseEngine):
    name, isolated = "crash", True

    def _run(self, ctx, p):
        open(os.path.join(ctx.out_dir, "partial.png"), "wb").close()
        os._exit(3)


class Sleep(BaseEngine):
    name, isolated = "sleep", True

    def _run(self, ctx, p):
        time.sleep(60)


class Hog(BaseEngine):
    name, isolated = "hog", True

    def _run(self, ctx, p):
        keep = np.ones(400 * 2**20, np.uint8)
        time.sleep(30)


def _run(engine, tmp_path, env=()):
    old = dict(os.environ)
    os.environ.update(env)
    try:
        return engine.execute(RunContext(str(tmp_path / "a.png"), "0" * 64, str(tmp_path / "out")))
    finally:
        os.environ.clear()
        os.environ.update(old)


def test_crash_is_reported_and_partial_files_removed(tmp_path):
    res = _run(Crash(), tmp_path)
    assert res.exec_status == ExecStatus.FAILED and "exit code 3" in res.error
    assert os.listdir(tmp_path / "out") == []


def test_timeout(tmp_path):
    res = _run(Sleep(), tmp_path, {"SNOWFX_ENGINE_TIMEOUT_S": "2"})
    assert res.exec_status == ExecStatus.FAILED and "Timed out" in res.error


def test_memory_limit(tmp_path):
    res = _run(Hog(), tmp_path, {"SNOWFX_ENGINE_MEMORY_MB": "200"})
    assert res.exec_status == ExecStatus.FAILED and "memory" in res.error.lower()


def test_isolated_copy_move_matches_in_process(tmp_path):
    a = np.random.default_rng(3).integers(0, 255, (300, 300, 3), dtype=np.uint8)
    a[180:260, 180:260] = a[30:110, 30:110]
    Image.fromarray(a).save(tmp_path / "a.png")
    engine = load_all()["copy_move"]
    child = _run(engine, tmp_path)
    engine.isolated = False
    try:
        here = _run(engine, tmp_path)
    finally:
        engine.isolated = True
    assert child.exec_status == ExecStatus.COMPLETED, child.error
    assert child.output_sha256 == here.output_sha256


def test_cancel_stops_the_child(tmp_path):
    import threading
    stop = threading.Event()
    threading.Timer(1, stop.set).start()
    t0 = time.monotonic()
    res = Sleep().execute(RunContext(str(tmp_path / "a.png"), "0" * 64, str(tmp_path / "out"), cancel_event=stop))
    assert res.exec_status == ExecStatus.CANCELLED and time.monotonic() - t0 < 10
