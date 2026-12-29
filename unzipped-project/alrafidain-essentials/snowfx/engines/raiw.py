"""Optional adapter for RAIW Source Classify v12 (third-party, Apache-2.0, third_party/raiw). Never downloads anything."""
import os
import sys
from pathlib import Path

from ..ai import registry
from ..core.engine import BaseEngine, register
from ..core.models import Finding, Status
from .imgutil import load_rgb

VENDOR = str(Path(__file__).resolve().parents[2] / "third_party" / "raiw")
LIMITS = ["Third-party model with its own training data and thresholds; not validated by this application.",
          "A flag is not proof. No flag does NOT mean a camera photograph: the model often abstains, and one benchmark "
          "submission reports 17.5% recall on AI images (1.41% false alarms) on WildAIGC-Bench V3.",
          "Not an edit or inpainting detector. Not a watermark or provenance check."]


class RaiwEngine(BaseEngine):
    name = "raiw_source"
    version = "1.0.0+weights.v12"
    category = "ai"

    def _finding(self, ctx, status, text, measurements=None):
        f = Finding(finding_id=ctx.next_finding_id(self.name), engine=self.name, engine_version=self.version,
                    status=status, observation=text, methodology="RAIW Source Classify (ONNX on CPU), pinned weight file.",
                    measurements=measurements or {}, limitations=list(LIMITS), evidence_sha256=ctx.evidence_sha256)
        return {"measurements": measurements or {}}, [f]

    def _run(self, ctx, p):
        data = os.environ.get("SNOWFX_DATA", "./snowfx-data")
        spec = registry.BY_ID["raiw_source_classify"]
        st = registry.status(spec, data)
        if st["state"] != "ready":
            return self._finding(ctx, Status.INCONCLUSIVE,
                                 f"Not run: the RAIW model is '{st['state']}'. The image was not tested.")
        load_rgb(ctx.path)                                  # same type, size and decode checks as every engine
        if VENDOR not in sys.path:
            sys.path.append(VENDOR)
        from raiw_source_classify.source_classify import classify_source
        fn = next(iter(spec.weight_files))
        r = classify_source(Path(ctx.path), weights_path=Path(data) / "ai_models" / spec.id / fn).to_dict()
        m = {"model_label": r["label"], "model_reason": r["reason"], "synthetic_flag": bool(r["synthetic_detected"]),
             "model_revision": str(r["model_revision"])}
        if m["synthetic_flag"]:
            return self._finding(ctx, Status.ANOMALY,
                                 f"The third-party model flags this image as synthetic (source label: {r['label']}).", m)
        return self._finding(ctx, Status.INCONCLUSIVE,
                             "The third-party model did not flag this image. This does not show it is a photograph.", m)


register(RaiwEngine())
