"""Offline install of the RAIW weights: python tools/import_raiw.py WEIGHTS.npz [DATA_DIR]. Verifies SHA-256 first."""
import hashlib, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from snowfx.ai.registry import BY_ID

spec = BY_ID["raiw_source_classify"]
name, expect = next(iter(spec.weight_files.items()))
src, data = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "snowfx-data"
with open(src, "rb") as fh:
    actual = hashlib.file_digest(fh, "sha256").hexdigest()
if actual != expect:
    sys.exit(f"Refused: SHA-256 is {actual}, expected {expect}.")
dest = os.path.join(data, "ai_models", spec.id)
os.makedirs(dest, exist_ok=True)
shutil.copyfile(src, os.path.join(dest, name))
print("Installed. Next: pip install -r requirements-ai.txt, then enable RAIW in the Model Center (admin).")
