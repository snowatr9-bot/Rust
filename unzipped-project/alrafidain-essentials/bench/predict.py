"""Write predictions.csv for bench/validate.py from one engine: python bench/predict.py ENGINE MANIFEST OUT"""
import csv, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from snowfx.core.engine import RunContext
from snowfx.engines import load_all

name, manifest, out = sys.argv[1:4]
engine = load_all()[name]
with open(manifest, encoding="utf-8-sig", newline="") as fh, open(out, "w", encoding="utf-8", newline="") as o:
    w = csv.writer(o)
    w.writerow(["path", "score", "decision", "probability"])
    for r in csv.DictReader(fh):
        with tempfile.TemporaryDirectory() as d:
            res = engine.execute(RunContext(r["path"], r["sha256"], d))
        found = {f.status.value for f in res.findings}
        decision = 1 if "Anomaly Detected" in found else 0 if found == {"No Anomaly Detected"} else ""
        w.writerow([r["path"], "", decision, ""])
