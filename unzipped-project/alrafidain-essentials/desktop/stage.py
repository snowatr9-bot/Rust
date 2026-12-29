"""CI: assemble src-tauri/payload from the application and a relocatable CPython: python stage.py PYTHON_HOME"""
import pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT, PAY = HERE.parent, HERE / "src-tauri" / "payload"
shutil.rmtree(PAY, ignore_errors=True)
skip = shutil.ignore_patterns("__pycache__", "*.pyc", "user_eval")
for name in ("snowfx", "web", "migrations", "third_party", "bench", "docs"):
    shutil.copytree(ROOT / name, PAY / "app" / name, ignore=skip)
shutil.copy(HERE / "launcher.py", PAY / "app" / "launcher.py")
shutil.copytree(sys.argv[1], PAY / "python", symlinks=False, ignore=shutil.ignore_patterns("__pycache__"),
                ignore_dangling_symlinks=True)

# uv's Linux runtime may only carry python3.13; the shell starts bin/python3.
_bin = PAY / "python" / "bin"
if _bin.is_dir() and not (_bin / "python3").is_file():
    shutil.copy2(sorted(p for p in _bin.glob("python3.[0-9]*") if not p.name.endswith("-config"))[0], _bin / "python3")
