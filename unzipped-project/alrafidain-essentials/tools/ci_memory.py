"""Copy-move memory check on synthetic images. Fails if the memory limit is not enforced."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cv2, numpy as np
from snowfx.core import isolation
from snowfx.core.engine import RunContext
from snowfx.engines import load_all

engine = load_all()["copy_move"]
small = np.random.default_rng(1).integers(0, 255, (500, 750, 3), dtype=np.uint8)
failed = False
print("available MB:", isolation.available_mb(), flush=True)
for label, w, h, limit in (("6 MP with 300 MB limit", 3000, 2000, "300"), ("6 MP", 3000, 2000, ""),
                           ("12 MP", 4000, 3000, ""), ("24 MP", 6000, 4000, "")):
    os.environ["SNOWFX_ENGINE_MEMORY_MB"] = limit
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "a.jpg")
        cv2.imwrite(path, cv2.resize(small, (w, h)))
        r = engine.execute(RunContext(path, "0" * 64, os.path.join(d, "out")))
    print(f"{label}: {r.exec_status.value} {r.processing_seconds}s peak={r.peak_memory_mb} {r.error or ''}", flush=True)
    if limit:
        failed |= not (r.exec_status.value == "failed" and "memory" in (r.error or "").lower())
    elif label == "6 MP":
        failed |= r.exec_status.value != "completed"
sys.exit("memory check FAILED" if failed else 0)
