# Hybrid migration status
Done and run here (Linux, pydantic stand-in): launcher starts the app and exits when the pipe closes; smoke.py passes against it.
Written but NEVER compiled or run: src-tauri (Rust), stage.py, build-installers.yml. No Rust or internet in the build environment.
Tauri and Rust crate versions float on "2"; save the Cargo.lock from the first successful build.
Next: green CI build -> Rust-side progress/resources and errors -> RAIW weight import without a terminal -> restyle -> RC9 comparison report.
Not proven by CI: clicking through the window, report downloads inside it, a real desktop PC.

First CI run (user's repository): the Rust code compiled and a 121 MB NSIS installer was built; the installed app did not answer.
Suspected cause: verbatim \\?\ resource paths combined with "/" joins. Fixed, not yet confirmed on Windows. Added shell.log.

Stage 3: RAIW weights can be imported from the Model Center (no terminal). 391 tests passed on Linux with the pydantic stand-in,
including the regression baseline; the real weight file imports and is left disabled. The file picker is not yet tried in the Windows window.
Stage 2 Windows CI: reported working by the owner (log not reviewed here).

1.0.0 preparation: Linux fix (bin/python3), lifecycle.py, release workflow. lifecycle and the import button passed here on Linux
from source with a pydantic stand-in; the new workflow has not been run. Not automated: clicking inside the installed window
(file picker, report downloads), uninstall. UI redesign not done beyond the dark restyle.

Desktop layout redesigned (styles only). 391 tests, ui_smoke and ui_audit passed here on Linux with a pydantic stand-in.
