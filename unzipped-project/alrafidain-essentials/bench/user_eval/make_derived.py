"""Make ordinary non-AI edits from one untouched photo: python make_derived.py ORIGINAL OUT_DIR
Derived files share the original's group, so they are NOT independent samples. Use for development only."""
import csv, hashlib, os, sys
from PIL import Image, ImageEnhance

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert("RGB")
w, h = im.size
clone = im.copy()                                  # copy one patch elsewhere: a manipulation
clone.paste(im.crop((w // 8, h * 6 // 10, w * 3 // 8, h * 8 // 10)), (w * 5 // 8, h * 6 // 10))
made = {"brightness": ("edited", ImageEnhance.Brightness(im).enhance(1.15)),
        "resized": ("edited", im.resize((w // 2, h // 2), Image.LANCZOS)),
        "cropped": ("edited", im.crop((w // 10, h // 10, w * 9 // 10, h * 9 // 10))),
        "resaved": ("edited", im), "cloned_patch": ("manipulated", clone)}
with open(os.path.join(out, "labels.csv"), "w", newline="") as fh:
    rows = csv.writer(fh)
    rows.writerow("id,sha256,ground_truth,label_source,device,tool,group,split".split(","))
    for name, (truth, picture) in made.items():
        path = os.path.join(out, name + ".jpg")
        picture.save(path, quality=85)
        with open(path, "rb") as f:
            rows.writerow([name, hashlib.sha256(f.read()).hexdigest(), truth, "script", "iPad", "Pillow", "floor", "dev"])
