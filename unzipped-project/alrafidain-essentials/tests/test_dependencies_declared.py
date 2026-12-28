import ast
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = {"cv2": "opencv-python-headless", "PIL": "pillow", "skimage": "scikit-image", "sklearn": "scikit-learn",
        "fontTools": "fonttools"}


def _declared(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    return {m.lower() for m in re.findall(r"^([A-Za-z0-9_.-]+)", text, re.M)}


def _imports(folder):
    for path in (ROOT / folder).rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                yield from ((a.name.split(".")[0], path) for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                yield node.module.split(".")[0], path


def _check(folders, declared, optional=()):
    local = {"snowfx", "tests", "bench", "raiw_source_classify"} | {p.stem for p in ROOT.rglob("*.py") if "venv" not in p.parts}
    missing = {(m, p.name) for f in folders for m, p in _imports(f)
               if m not in sys.stdlib_module_names and m not in local and m not in optional
               and DIST.get(m, m).lower() not in declared}
    assert not missing, sorted(missing)


def test_runtime_imports_are_declared():
    _check(["snowfx"], _declared("requirements.txt"))


def test_test_imports_are_declared():
    _check(["tests"], _declared("requirements.txt") | _declared("requirements-dev.txt"),
           optional=("playwright",))   # tests/ui_smoke.py is optional and not part of pytest


def test_no_module_level_unix_only_import():
    bad = [p.name for f in ("snowfx", "tests", "bench", "tools") for p in (ROOT / f).rglob("*.py")
           for n in ast.parse(p.read_text(encoding="utf-8")).body
           if isinstance(n, (ast.Import, ast.ImportFrom))
           for m in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module])
           if m in ("resource", "fcntl", "pwd", "grp", "termios")]
    assert not bad, bad


def test_captured_text_output_names_its_encoding():
    """Without one, Windows may decode tool output with the wrong codec and lose stdout."""
    bad = [f"{p.name}:{n.lineno}" for f in ("snowfx", "tests", "bench", "tools") for p in (ROOT / f).rglob("*.py")
           for n in ast.walk(ast.parse(p.read_text(encoding="utf-8")))
           if isinstance(n, ast.Call) and any(k.arg == "text" for k in n.keywords)
           and any(k.arg == "capture_output" for k in n.keywords) and not any(k.arg == "encoding" for k in n.keywords)]
    assert not bad, bad
