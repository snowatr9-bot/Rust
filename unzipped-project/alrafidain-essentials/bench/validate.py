"""Manifest-based validation for the four detection tasks.

  python bench/validate.py --manifest m.csv --predictions p.csv [--split test] [--out report.json]

manifest: path,sha256,label(0|1),task,group,split(dev|val|test)   task: forgery|editing|ai_generated|ai_edited
predictions: path,score(0..1, may be empty = abstained),decision(0|1, may be empty),probability(optional, calibrated)
Leakage (same file or same source group in two splits) aborts the run. Abstentions count as errors in the
'strict' figures and are excluded from the 'decided' figures. No score is read as a probability.
"""
import argparse, csv, json, os, sys

TASKS = ("forgery", "editing", "ai_generated", "ai_edited")
TARGETS = {"forgery": .90, "editing": .85, "ai_generated": .90, "ai_edited": .90}


def leakage(rows):
    problems = []
    for key in ("sha256", "group"):
        seen = {}
        for r in rows:
            if not r.get(key):
                problems.append(f"{r['path']}: empty {key}")
                continue
            seen.setdefault(r[key], set()).add(r["split"])
        problems += [f"{key} {k} is in splits {sorted(v)}" for k, v in seen.items() if len(v) > 1]
    return problems


def auc(pairs):
    """Rank-based ROC-AUC with tie handling; None unless both classes are present."""
    pairs = sorted(pairs)
    pos = sum(y for _, y in pairs)
    neg = len(pairs) - pos
    if not pos or not neg:
        return None
    total, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        total += sum(y for _, y in pairs[i:j]) * (i + j + 1) / 2
        i = j
    return (total - pos * (pos + 1) / 2) / (pos * neg)


def confusion(items, strict):
    c = dict(tp=0, fp=0, tn=0, fn=0)
    for y, d in items:
        if d is None:
            if not strict:
                continue
            d = 1 - y
        c[("t" if d == y else "f") + ("p" if d else "n")] += 1
    div = lambda a, b: a / b if b else None
    rec, spec = div(c["tp"], c["tp"] + c["fn"]), div(c["tn"], c["tn"] + c["fp"])
    prec = div(c["tp"], c["tp"] + c["fp"])
    c.update(recall=rec, specificity=spec, precision=prec,
             f1=div(2 * c["tp"], 2 * c["tp"] + c["fp"] + c["fn"]),
             fpr=None if spec is None else 1 - spec, fnr=None if rec is None else 1 - rec,
             balanced_accuracy=None if None in (rec, spec) else (rec + spec) / 2)
    return c


def ece(pairs, bins=10):
    """Expected calibration error; only for a column explicitly declared as probability."""
    if not pairs:
        return None
    b = [[] for _ in range(bins)]
    for p, y in pairs:
        b[min(int(p * bins), bins - 1)].append((p, y))
    return sum(abs(sum(p for p, _ in x) - sum(y for _, y in x)) for x in b if x) / len(pairs)


def evaluate(rows, preds, min_per_class=100):
    missing = [r["path"] for r in rows if r["path"] not in preds]
    if missing:
        raise ValueError(f"{len(missing)} images have no prediction, e.g. {missing[0]}")

    def block(sub):
        data = [(int(r["label"]), preds[r["path"]]) for r in sub]
        dec = [(y, int(p["decision"]) if p.get("decision") else None) for y, p in data]
        return {"n": len(sub), "positives": sum(y for y, _ in data),
                "abstained": sum(d is None for _, d in dec),
                "strict": confusion(dec, True), "decided": confusion(dec, False),
                "roc_auc": auc([(float(p["score"]), y) for y, p in data if p.get("score")]),
                "ece": ece([(float(p["probability"]), y) for y, p in data if p.get("probability")])}

    out = {}
    for task in TASKS:
        sub = [r for r in rows if r["task"] == task]
        if not sub:
            out[task] = {"status": "not measured"}
            continue
        res = block(sub)
        ba = res["strict"]["balanced_accuracy"]
        small = min(res["positives"], res["n"] - res["positives"]) < min_per_class
        res["target"] = TARGETS[task]
        res["status"] = ("insufficient sample" if ba is None or small else
                         "target met on this set" if ba >= TARGETS[task] else "target not met")
        ext = lambda r: os.path.splitext(r["path"])[1].lower()
        res["by_format"] = {e: block([r for r in sub if ext(r) == e]) for e in sorted({ext(r) for r in sub})}
        out[task] = res
    values = [out[t].get("strict", {}).get("balanced_accuracy") for t in TASKS]
    missing = [t for t, v in zip(TASKS, values) if v is None]
    # Unweighted mean over the four tasks, for tracking only. Never an authenticity score for an image.
    out["overall"] = {"macro_balanced_accuracy": None if missing else sum(values) / 4, "tasks_missing": missing,
                      "all_targets_met": all(out[t].get("status") == "target met on this set" for t in TASKS)}
    return out


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--manifest", required=True)
    a.add_argument("--predictions", required=True)
    a.add_argument("--split", default="test")
    a.add_argument("--out")
    o = a.parse_args(argv)
    read = lambda f: list(csv.DictReader(open(f, encoding="utf-8-sig", newline="")))
    rows = read(o.manifest)
    bad = leakage(rows)
    if bad:
        sys.exit("Leakage or incomplete manifest:\n" + "\n".join(bad[:20]))
    report = evaluate([r for r in rows if r["split"] == o.split], {p["path"]: p for p in read(o.predictions)})
    text = json.dumps({"split": o.split, "tasks": report}, indent=1)
    if o.out:
        open(o.out, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
