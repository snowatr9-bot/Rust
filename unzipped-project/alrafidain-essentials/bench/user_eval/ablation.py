"""Controlled test of false-alarm causes on unedited synthetic scenes. Each pair differs in ONE factor. Nothing is manipulated."""
import json, os, sys, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from snowfx.core.engine import RunContext
from snowfx.engines import load_all


def scene(seed, factor):
    g = np.random.default_rng(seed)
    base = 120 + 25 * np.repeat(np.repeat(g.standard_normal((96, 128)), 8, 0), 8, 1)
    img = np.stack([base + 12, base + 6, base - 14], -1)
    if factor == "coloured_object":
        img[256:512, 384:640] = img[256:512, 384:640] * 0.3 + np.array([20, 60, 200]) * 0.7
    if factor == "flat_saturated_patch":
        img[96:384, 96:480] = (150, 55, 35)
    sigma = 3.0
    if factor == "uneven_brightness_noise":        # sensor-like: darker areas are noisier relative to signal
        img[:384] *= 0.25
        sigma = 0.4 + np.sqrt(np.clip(img, 0, 255)) * 0.35
    return np.clip(img + sigma * g.standard_normal(img.shape), 0, 255).astype(np.uint8)


def main(seeds=10):
    out, engines = {}, load_all()
    for factor in ("control", "coloured_object", "flat_saturated_patch", "uneven_brightness_noise"):
        hits = {n: 0 for n in ("splicing", "noise_residual", "pixel_stats")}
        for seed in range(seeds):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "a.jpg")
                Image.fromarray(scene(seed, factor)).save(path, quality=92)
                for n in hits:
                    e = engines[n]
                    e.isolated = False
                    r = e.execute(RunContext(path, "0" * 64, os.path.join(d, n)))
                    hits[n] += any(f.status.value == "Anomaly Detected" for f in r.findings)
        out[factor] = {n: f"{v}/{seeds}" for n, v in hits.items()}
        print(factor, out[factor], flush=True)
    return out


if __name__ == "__main__":
    result = main()
    if len(sys.argv) > 1:
        with open(sys.argv[1], "x") as fh:
            json.dump(result, fh, indent=1)
