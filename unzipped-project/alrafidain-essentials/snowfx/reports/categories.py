"""The four detection categories of a report. Outcomes only: no score, probability or combined authenticity figure."""
import json

ENGINES = {
    "forgery": ("copy_move", "splicing", "fusion"),
    "editing": ("ela", "resampling", "double_jpeg", "noise_residual", "pixel_stats", "cfa", "metadata"),
    "ai_generated": ("raiw_source",),   # third-party, optional; it never yields "no anomaly"
    "ai_edited": (),         # the fusion model scored at chance level on AI inpainting, so it does not count here
}

TEXT = {
    "en": {"title": "Results by detection category", "head": ["Category", "Outcome", "Basis"],
           "forgery": "Forgery / manipulation", "editing": "General editing", "ai_generated": "AI-generated image",
           "ai_edited": "AI-edited image",
           "detected": "Flagged for review", "declared_unknown": "AI declared in file; generated or edited is undetermined", "no_anomaly": "No anomaly detected", "inconclusive": "Inconclusive",
           "insufficient": "Insufficient evidence", "no_detector": "No validated detector is integrated. Nothing was tested.",
           "flagged": "Flagged by", "declared": "Declared in file metadata (unverified)", "ran": "Completed", "failed": "No usable result", "missing": "Not run",
           "confounded": "Weak evidence: {} also flagged unedited test scenes (coloured objects, paint patches, uneven noise)",
           "note": "A flag is not proof: some engines raise many false alarms on authentic photos. No flag does not "
                   "prove authenticity. No accuracy figure has been measured for these categories."},
    "ar": {"title": "النتائج حسب فئة الكشف", "head": ["الفئة", "النتيجة", "الأساس"],
           "forgery": "التزوير / التلاعب", "editing": "التعديل العام", "ai_generated": "صورة مولدة بالذكاء الاصطناعي",
           "ai_edited": "صورة معدلة بالذكاء الاصطناعي",
           "detected": "تحتاج تدقيق", "declared_unknown": "الملف يصرّح باستخدام الذكاء الاصطناعي؛ لم يُحدَّد إن كان توليداً أم تعديلاً", "no_anomaly": "لم يُكتشف شذوذ", "inconclusive": "غير حاسم",
           "insufficient": "أدلة غير كافية", "no_detector": "لا يوجد كاشف مُتحقق منه. لم يُفحص شيء.",
           "flagged": "نبّه عليها", "declared": "مصرّح به في بيانات الملف (غير متحقق)", "ran": "اكتمل", "failed": "بلا نتيجة صالحة", "missing": "لم يُشغّل",
           "confounded": "دليل ضعيف: {} نبّهت أيضاً على مشاهد اختبار غير معدّلة (أجسام ملونة، بقع طلاء، ضوضاء غير متساوية)",
           "note": "التنبيه ليس دليلاً قاطعاً: بعض المحركات تعطي إنذارات كاذبة كثيرة على صور أصلية. وغياب التنبيه لا "
                   "يثبت الأصالة. لم تُقَس أي نسبة دقة لهذه الفئات."},
}


def _declared(finding):
    return (finding.get("measurements") or {}).get("ai_declaration")


def summarize(results):
    """results: stored engine results in run order. A flag from any run is kept; otherwise the latest run counts."""
    out = {}
    for category, names in ENGINES.items():
        flagged, ran, failed, missing = [], [], [], []
        for name in names:
            runs = [r for r in results if r["engine"] == name]
            if not runs:
                missing.append(name)
                continue
            if any(f["status"] == "Anomaly Detected" and not _declared(f) for r in runs for f in r["findings"]):
                flagged.append(name)
            last = {f["status"] for f in runs[-1]["findings"] if not _declared(f)}
            ok = runs[-1]["exec_status"] == "completed" and last == {"No Anomaly Detected"}
            (ran if ok or name in flagged else failed).append(name)
        declared = {_declared(f) for r in results for f in r["findings"]} if category.startswith("ai_") else set()
        if category == "ai_edited" and "composite" in declared:      # the declaration itself says composite
            flagged.append("metadata (file declaration, unverified)")
        if flagged:
            outcome = "detected"
        elif "generated" in declared and "composite" not in declared:
            outcome = "declared_unknown"      # AI involvement is declared; generated and edited cannot be told apart
        elif not names or missing:
            outcome = "insufficient"
        elif failed:
            outcome = "inconclusive"
        else:
            outcome = "no_anomaly"
        out[category] = {"outcome": outcome, "flagged": flagged, "completed": ran, "no_result": failed, "not_run": missing}
    return out


def stored_results(store, user, evidence):
    """Every stored run for this evidence, oldest first. Web, PDF and JSON all build the categories from this."""
    out = []
    for a in reversed(store.list_analyses(user, evidence["id"])):      # list is newest first
        if a["evidence_sha256"] == evidence["sha256"]:
            out.append(json.loads((store.analysis_dir / a["result_rel_path"] / "result.json").read_text(encoding="utf-8")))
    return out


# Shown by bench/user_eval/ablation.py to flag unedited synthetic scenes. The flag is kept; its weight is stated.
CONFOUNDED = ("splicing", "noise_residual", "pixel_stats")


def rows(summary, lang):
    t = TEXT[lang]
    table = [t["head"]]
    for category, s in summary.items():
        s = {**s, "completed_clear": [n for n in s["completed"] if n not in s["flagged"]]}
        basis = [f"{t[label]}: {', '.join(s[key])}" for label, key in
                 (("flagged", "flagged"), ("ran", "completed_clear"), ("failed", "no_result"), ("missing", "not_run")) if s[key]]
        if s["outcome"] == "declared_unknown":
            basis.insert(0, t["declared"])
        if set(s["flagged"]) & set(CONFOUNDED):
            names = ", ".join(n for n in s["flagged"] if n in CONFOUNDED)
            basis.append(t["confounded"].format(names))
        table.append([t[category], t[s["outcome"]], " | ".join(basis) or t["no_detector"]])
    return table
