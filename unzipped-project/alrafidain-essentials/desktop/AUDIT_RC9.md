# RC9 audit for the hybrid migration (reference: commit 66dd832, ZIP sha256 b231fe23...3827d, unchanged)
## Today
Python starlette server (snowfx) serves a plain-JavaScript interface (web/), with SQLite evidence store (migrations/),
isolated child processes for heavy engines, PDF/JSON reports, Arabic and English.
## Runtime needs
CPython 3.13; requirements.txt (numpy, scipy, opencv, scikit-image, scikit-learn, pillow, matplotlib, reportlab,
pydantic, starlette, uvicorn, python-multipart, joblib); onnxruntime for RAIW. Read at run time: snowfx, web, migrations,
third_party, bench, docs. Writes only to the --data folder. RAIW weights are not shipped.
## Hybrid design (stage 2)
Tauri (Rust) window -> starts bundled Python (launcher.py) on a free 127.0.0.1 port with data in the user's app folder
-> shows a splash until /api/health answers -> loads the existing interface. Closing the app closes the pipe to Python,
which exits. Engines, thresholds, API, reports and translations are the RC9 code, not copies.
## Not yet moved to Rust (later stages)
Progress/resource monitoring, file dialogs, settings, RAIW weight import without a terminal, restyle.
## Risks to verify on CI and a real computer
Report downloads inside the system webview; native wheel loading from the bundled runtime; WebKitGTK rendering on Linux;
installer size; antivirus reaction to an unsigned installer (no code-signing certificate).
