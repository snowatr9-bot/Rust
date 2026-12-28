# Hybrid migration status
Done and run here (Linux, pydantic stand-in): launcher starts the app and exits when the pipe closes; smoke.py passes against it.
Written but NEVER compiled or run: src-tauri (Rust), stage.py, build-installers.yml. No Rust or internet in the build environment.
Tauri and Rust crate versions float on "2"; save the Cargo.lock from the first successful build.
Next: green CI build -> Rust-side progress/resources and errors -> RAIW weight import without a terminal -> restyle -> RC9 comparison report.
Not proven by CI: clicking through the window, report downloads inside it, a real desktop PC.
