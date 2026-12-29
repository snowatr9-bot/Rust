"""Arabic display text for engine observations and interpretations. Stored results are never modified.
`{}` in a template is a measured value or identifier, copied unchanged. Unmatched text stays in English."""
import re

T = {
 "No compact ghost-peak departure from the texture-expected recompression error.": "لا توجد منطقة متماسكة ينحرف فيها خطأ إعادة الضغط (ghost peak) عن المتوقع من نسيج الصورة.",
 "No geometrically verified duplicated regions found.": "لم تُكتشف مناطق مكررة متحقق منها هندسياً.",
 "{} duplicated-region candidate(s) verified by geometric consistency.": "تم التحقق هندسياً من {} منطقة (أو مناطق) يُحتمل أنها مكررة.",
 "{}: no compact inconsistent region.": "{}: لا توجد منطقة متماسكة غير متسقة.",
 "{}: {} compact region(s) are inconsistent with the rest of the image (boundary step up to {} robust SD).": "{}: توجد {} منطقة (أو مناطق) لا تتسق مع بقية الصورة (فرق عند الحدود يصل إلى {} انحراف معياري متين).",
 "{}: no compact outlier region.": "{}: لا توجد منطقة شاذة متماسكة.",
 "{}: {} compact outlier region(s).": "{}: توجد {} منطقة (أو مناطق) شاذة متماسكة.",
 "No interpolation periodicity detected above thresholds.": "لم تُكتشف دورية استيفاء (interpolation) تتجاوز العتبات.",
 "Only {} of {} frequencies exceed the periodicity threshold (need {}).": "{} فقط من أصل {} ترددات تتجاوز عتبة الدورية (المطلوب {}).",
 "Double-JPEG analysis requires a JPEG file.": "تحليل الضغط المزدوج يتطلب ملف JPEG.",
 "Noise level is statistically consistent across tiles.": "مستوى الضوضاء متسق إحصائياً بين أجزاء الصورة.",
 "No global CFA periodicity found (SNR {} < {}).": "لم تُكتشف دورية CFA شاملة (SNR {} < {}).",
 "No reference images supplied. No sensor fingerprint was created and no camera comparison was performed; only test-image residual statistics were measured.": "لم تُقدَّم صور مرجعية. لم تُنشأ بصمة للمستشعر ولم تُجرَ مقارنة بالكاميرا؛ قيست إحصاءات البواقي للصورة المفحوصة فقط.",
 "No EXIF, XMP or IPTC metadata found.": "لا توجد بيانات وصفية من نوع EXIF أو XMP أو IPTC.",
 "No structural anomalies found in {} container checks.": "لم يُكتشف شذوذ بنيوي في فحوص حاوية {}.",
 "No DCT-pair equalisation (p={}).": "لا يوجد تساوٍ في أزواج معاملات DCT (p={}).",
 "No LSB-replacement indicators (WS mean {}).": "لا توجد مؤشرات على استبدال البتات الدنيا LSB (متوسط WS = {}).",
 "Source is PNG (lossless or non-JPEG); ELA has no defined compression-history meaning. The heat map is shown for visual inspection only.": "المصدر PNG (بلا فقد أو ليس JPEG)؛ لا دلالة محددة لـ ELA على تاريخ الضغط. تُعرض الخريطة الحرارية للفحص البصري فقط.",
 "{}: model score {} is below the {} threshold.": "{}: درجة النموذج {} أقل من العتبة {}.",
 "{}: model score {} is at or above the {} threshold.": "{}: درجة النموذج {} تساوي العتبة {} أو تتجاوزها.",
 "Not run: the RAIW model is '{}'. The image was not tested.": "لم يُشغَّل: حالة نموذج RAIW هي '{}'. لم تُفحص الصورة.",
 "The third-party model did not flag this image. This does not show it is a photograph.": "لم ينبّه النموذج الخارجي على هذه الصورة. وهذا لا يثبت أنها صورة فوتوغرافية.",
 "The third-party model flags this image as synthetic (source label: {}).": "ينبّه النموذج الخارجي على أن الصورة مولدة اصطناعياً (وسم المصدر: {}).",
 # interpretations
 "Reports measured differences only; cause is not determined.": "يعرض الفروق المقاسة فقط؛ ولا يحدد سببها.",
 "Two image areas are near-identical up to the estimated transform. Consistent with copy-move editing, but repetitive scene content cannot be excluded.": "منطقتان من الصورة متطابقتان تقريباً بعد التحويل الهندسي المقدَّر. يتوافق ذلك مع النسخ واللصق، لكن لا يمكن استبعاد تكرار طبيعي في المشهد.",
 "Copy-move matching cannot separate natural repetition from editing in this image.": "لا تستطيع مطابقة النسخ واللصق التمييز بين التكرار الطبيعي والتعديل في هذه الصورة.",
 "A region with different sharpness/colour/compression statistics may have different origin or processing; natural scene structure can also produce this.": "قد تكون المنطقة المختلفة في الحدة أو اللون أو الضغط من مصدر أو معالجة مختلفة؛ وقد ينتج ذلك أيضاً عن بنية المشهد الطبيعية.",
 "Statistical outlier relative to the image; reflects scene content or editing, undetermined.": "قيمة شاذة إحصائياً مقارنةً ببقية الصورة؛ قد تعود إلى محتوى المشهد أو إلى تعديل، ولا يمكن الجزم.",
 "May indicate content of different origin or different processing, or natural variation (focus, exposure).": "قد يشير إلى محتوى من مصدر أو معالجة مختلفة، أو إلى تباين طبيعي (التركيز أو التعريض).",
 "Pattern is characteristic of the coefficients having been quantized twice with different steps.": "النمط يميز معاملات خضعت للتكميم مرتين بخطوتين مختلفتين.",
 "Typical of an image (or most of it) that was rescaled by a non-integer factor or rotated with interpolation.": "يميز صورة (أو معظمها) أُعيد تحجيمها بمعامل غير صحيح أو دُوّرت مع استيفاء.",
 "Locally resampled content, e.g. a pasted element that was scaled, is one possible cause; tile statistics are noisy.": "من الأسباب المحتملة محتوى أعيدت معاينته موضعياً، كعنصر ملصق جرى تحجيمه؛ وإحصاءات الأجزاء مشوشة.",
 "Consistent with LSB replacement steganography. Could also be produced by noise-free synthetic content.": "يتوافق مع الإخفاء باستبدال البتات الدنيا LSB. وقد ينتج أيضاً عن محتوى اصطناعي خالٍ من الضوضاء.",
 "Features resemble those of manipulated CASIA images. This is a statistical resemblance, not proof of tampering.": "الخصائص تشبه صوراً متلاعباً بها من مجموعة CASIA. هذا تشابه إحصائي وليس دليلاً على التلاعب.",
 "Not evidence of authenticity: regions whose history matches their surroundings are invisible to this method.": "ليس دليلاً على الأصالة: المناطق التي يطابق تاريخها محيطها لا تكشفها هذه الطريقة.",
 "Indicates damage, incomplete transfer, or deliberate structural modification.": "يشير إلى تلف أو نقل غير مكتمل أو تعديل بنيوي متعمد.",
 'Uninformative: consistent with resizing, strong compression, a non-Bayer or non-camera source, or CFA traces removed by processing.': 'غير مفيد: يتوافق مع تغيير الحجم أو الضغط القوي أو مصدر غير Bayer أو غير كاميرا، أو مع إزالة آثار CFA بالمعالجة.',
 'Camera identification, model classification and sensor consistency are all undetermined.': 'تحديد الكاميرا وتصنيف الطراز واتساق المستشعر كلها غير محددة.',
 'Metadata may never have existed (screenshot, render, export) or may have been stripped by a platform or tool. Absence is not evidence of manipulation.': 'ربما لم توجد البيانات الوصفية أصلاً (لقطة شاشة أو تصيير أو تصدير)، أو ربما أزالتها منصة أو أداة. غيابها وحده لا يدل على تعديل.',
 'compare requires params.other_path.': 'تحتاج المقارنة إلى اختيار صورة ثانية.',
 "The file's embedded provenance data declares generative AI media (trainedAlgorithmicMedia). This does not determine whether the picture was generated or edited.": 'تُصرّح بيانات المصدر المضمّنة في الملف بأنه وسيط مولّد بالذكاء الاصطناعي (trainedAlgorithmicMedia). ولا يحدد ذلك إن كانت الصورة مولّدة أم معدّلة.',
 "The file's embedded provenance data declares a composite with generative AI (compositeWithTrainedAlgorithmicMedia).": 'تُصرّح بيانات المصدر المضمّنة في الملف بأنه مركّب باستخدام ذكاء اصطناعي توليدي (compositeWithTrainedAlgorithmicMedia).',
 'The file also declares that an image was supplied as input to the generator (inputTo). This is consistent with editing, and also with generation from a reference image; it does not decide between them.': 'يصرّح الملف أيضاً بأن صورة أُدخلت إلى المولّد (inputTo). يتوافق ذلك مع التعديل، ومع التوليد من صورة مرجعية أيضاً؛ ولا يحسم بينهما.',
}
STATUS = {"Anomaly Detected": "كُشف شذوذ", "No Anomaly Detected": "لم يُكتشف شذوذ", "Inconclusive": "غير حاسم",
          "Insufficient Evidence": "أدلة غير كافية", "Unsupported": "غير مدعوم", "Analysis Failed": "فشل التحليل"}
T['The fusion model is not included in this release (permission to redistribute it is not confirmed). The image was not tested by it.'] = 'نموذج الدمج غير مضمَّن في هذا الإصدار (لم يُتأكد من إذن إعادة توزيعه). لم يفحص الصورة.'
_PATTERNS = sorted(((re.compile("^" + "(.+?)".join(map(re.escape, k.split("{}"))) + "$", re.S), v) for k, v in T.items()),
                   key=lambda x: -len(x[0].pattern))


def translate(text):
    """Arabic text, or None when there is no translation."""
    for pattern, ar in _PATTERNS:
        m = pattern.match(text or "")
        if m:
            values = iter(m.groups())
            return re.sub(r"\{\}", lambda _: next(values), ar)
    return None


def annotate(result):
    """Add observation_ar / interpretation_ar to a copy of a stored result for display."""
    for f in result.get("findings", []):
        for key in ("observation", "interpretation"):
            ar = translate(f.get(key))
            if ar:
                f[key + "_ar"] = ar
    return result
