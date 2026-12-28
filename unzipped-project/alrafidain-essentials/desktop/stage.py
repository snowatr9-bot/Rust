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
