"""Evaluate labelled images, each category separately: python bench/user_eval/run.py IMAGE_DIR DATA_DIR OUT.json [labels.csv]
Images are matched by SHA-256 and are not shipped. DATA_DIR holds RAIW weights if installed. OUT is never overwritten."""
import csv, glob, hashlib, json, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
images, data, out = sys.argv[1:4]
labels = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ROOT, "bench/user_eval/labels.csv")
if os.path.exists(out):
    sys.exit(f"{out} exists; earlier reports are kept. Choose a new name.")
os.environ["SNOWFX_DATA"] = data
from snowfx.ai import registry
from snowfx.core.engine import RunContext
from snowfx.engines import load_all
from snowfx.reports.categories import summarize

CLASSES = ("original", "edited", "ai_generated", "ai_edited", "manipulated")   # edited: ordinary non-AI edit
# For each app category: which truth labels are positive and which are negative. Others are not scored.
SCORING = {"ai_generated": (("ai_generated",), ("original", "edited", "ai_edited", "manipulated")),
           "ai_edited": (("ai_edited",), ("original", "edited", "ai_generated", "manipulated")),
           "forgery": (("manipulated",), ("original", "edited")), "editing": (("manipulated", "edited"), ("original",))}
rows = list(csv.DictReader(open(labels, encoding="utf-8-sig")))
bad = [r["id"] for r in rows if r["ground_truth"] not in CLASSES]
if bad:
    sys.exit(f"Unknown ground_truth for {bad}; use one of {CLASSES}")
registry.set_enabled(data, "raiw_source_classify", True)
files = {}
for p in glob.glob(os.path.join(images, "**", "*"), recursive=True):
    if os.path.isfile(p):
        with open(p, "rb") as fh:
            files[hashlib.sha256(fh.read()).hexdigest()] = p
engines = {n: e for n, e in load_all().items() if n != "compare"}
items = []
for row in rows:
    if row["sha256"] not in files:
        print("MISSING", row["id"]); continue
    results = [e.execute(RunContext(files[row["sha256"]], row["sha256"], tempfile.mkdtemp())).model_dump(mode="json")
               for e in engines.values()]
    items.append({**row, "failed_engines": [r["engine"] for r in results if r["exec_status"] == "failed"],
                  "categories": {k: {"outcome": v["outcome"], "flagged": v["flagged"]} for k, v in summarize(results).items()}})


def count(subset, category):
    pos, neg = SCORING[category]
    c = dict(TP=0, FP=0, FN=0, not_flagged_negative=0)
    for it in subset:
        hit = it["categories"][category]["outcome"] == "detected"
        if it["ground_truth"] in pos:
            c["TP" if hit else "FN"] += 1
        elif it["ground_truth"] in neg:
            c["FP" if hit else "not_flagged_negative"] += 1
    return c


report = {"images": len(items), "note": "Counts only; no rate or accuracy claim. 'not_flagged_negative' is not a clearance.",
          "by_category": {c: count(items, c) for c in SCORING}}
for key in ("device", "tool"):
    values = sorted({it.get(key) or "unrecorded" for it in items})
    report["by_" + key] = {v: {c: count([i for i in items if (i.get(key) or "unrecorded") == v], c) for c in SCORING}
                           for v in values}
report["items"] = items
with open(out, "x", encoding="utf-8") as fh:
    json.dump(report, fh, indent=1)
print(json.dumps(report["by_category"]))
