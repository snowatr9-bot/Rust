"""Decision rule chosen from saved per-image CASIA results (bench/results_real).
Held-out (267 authentic, 319 tampered): strong FPR 3.7% / recall 16.3%; review-or-strong FPR about 25% / recall 58%.
splicing and pixel_stats are ignored here: their false-positive rates were 49% and 74%."""
CORE = {"copy_move", "double_jpeg", "noise_residual"}

FUSION_STRONG = 0.75   # 95th percentile of authentic DEV scores (cross-validated); held-out FPR 4.1%, recall 42%

def _fusion(results):
    for r in results:
        if r.get("engine", "").startswith("fusion") and r.get("exec_status") == "completed":
            for f in r.get("findings", []):
                m = f.get("measurements") or {}
                if m.get("variant") == "content" and "version_warning" not in m:
                    return m["score"], m["threshold"]
    return None

def level(results) -> str:
    fz = _fusion(results)
    if fz:
        score, thr = fz
        return "model_strong" if score >= FUSION_STRONG else "model_review" if score >= thr else "none"
    hit = {r["engine"] for r in results if any(f.get("status") == "Anomaly Detected" for f in r.get("findings", []))}
    ran = {r["engine"] for r in results if r.get("exec_status") == "completed"}
    if len(hit & CORE) >= 2: return "strong"
    if hit & {"copy_move", "double_jpeg"}: return "review"
    return "none" if {"copy_move", "double_jpeg"} <= ran else "insufficient"

TEXT = {
 "model_strong": ("Strong indicators from the fusion model (about 4% false alarms, catches about 42% on CASIA; not validated elsewhere, fails on AI inpainting).", "مؤشرات قوية من نموذج الدمج (على CASIA: إنذار كاذب نحو 4% وكشف نحو 42%؛ غير مجرب على غيرها، ويفشل بتعديل الذكاء الاصطناعي)."),
 "model_review": ("Needs review: fusion model (about 16% false alarms, 60% detection on CASIA only).", "يحتاج تدقيق: نموذج الدمج (على CASIA فقط: إنذار كاذب نحو 16% وكشف 60%)."),
 "strong": ("Strong indicators: inspect closely (about 4% false alarms on CASIA; catches only about 16%).", "مؤشرات قوية: دقق بعناية (إنذار كاذب نحو 4% على CASIA، ويكشف نحو 16% فقط)."),
 "review": ("Needs review (this level has about 25% false alarms on CASIA).", "يحتاج تدقيق (هذا المستوى إنذاره الكاذب نحو 25% على CASIA)."),
 "none": ("No sufficient indicators. This does not prove authenticity.", "ما ظهرت مؤشرات كافية. هذا ما يثبت إن الصورة أصلية."),
 "insufficient": ("Not enough engines completed to judge.", "المحركات المكتملة ما تكفي للحكم."),
}
