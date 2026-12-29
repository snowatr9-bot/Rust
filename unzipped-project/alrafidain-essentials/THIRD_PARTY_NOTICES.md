# Third-party components
Python packages keep their own licence files inside the installed runtime (site-packages/*.dist-info).
| Component | Licence | Notes |
|---|---|---|
| CPython (python-build-standalone) | PSF | bundled runtime |
| NumPy, SciPy, scikit-image, scikit-learn, joblib | BSD (NumPy also 0BSD, MIT, Zlib, CC0 parts) | wheels include OpenBLAS (BSD) and GCC runtime (GPL with runtime exception) |
| opencv-python-headless | Apache-2.0 (OpenCV), MIT (packaging) | wheel includes FFmpeg under LGPL-2.1; keep its notices |
| Pillow | MIT-CMU | |
| Matplotlib | Matplotlib (PSF-based) | |
| ReportLab | BSD | |
| ONNX Runtime | MIT | |
| pydantic / starlette, uvicorn / python-multipart | MIT / BSD-3-Clause / Apache-2.0 | from general knowledge, not read from metadata here |
| DejaVu fonts | DejaVu (Bitstream Vera) licence | snowfx/reports/fonts/LICENSE-DejaVu.txt |
| RAIW Source Classify code | Apache-2.0 | third_party/raiw/LICENSE; weights are not shipped |
| Tauri and Rust crates | mostly MIT / Apache-2.0 | crate list NOT audited (needs the build's Cargo.lock) |
| WebView2 (Windows), WebKitGTK (Linux) | Microsoft terms / LGPL | system components |
| NSIS installer | zlib | |
| Icons, practice pictures (web/training) | made within this project | origin as recorded by the project |
