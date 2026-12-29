"""Write the public release tree; the development tree is not modified. python desktop/make_public.py OUT_DIR"""
import hashlib, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]).resolve()
EXCLUDE = (".git", "__pycache__", "test_logs", "bench/user_eval", "snowfx/learned/models/*.joblib",
           "bench/results_real/*.jsonl", "bench/results_real/split.json", "PUBLIC_BUILD")


def excluded(rel):
    return any(part in (".git", "__pycache__") for part in rel.parts) or any(
        rel.match(p) or rel.as_posix().startswith(p + "/") for p in EXCLUDE)


shutil.rmtree(OUT, ignore_errors=True)
for path in ROOT.rglob("*"):
    rel = path.relative_to(ROOT)
    if path.is_file() and not excluded(rel) and "payload" not in rel.parts and rel.parts[0] not in ("venv", ".venv"):
        (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, OUT / rel)
skip = ROOT / "desktop" / "public_skips.txt"
shutil.copy(skip, OUT / "PUBLIC_BUILD")
files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "MANIFEST_SHA256.txt")
(OUT / "MANIFEST_SHA256.txt").write_text("".join(
    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.relative_to(OUT).as_posix()}\n" for p in files))
print(len(files), "files")
