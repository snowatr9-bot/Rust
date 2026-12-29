# Test status, v9 release candidate 5
Linux, Python 3.12; pydantic is a temporary stand-in (not shipped); NumPy and Pillow differ from the pins. Windows and GitHub CI: not run.
Logs in test_logs/: 172 passed + 1 skipped, 207 passed, regression 1 passed (380 passed, 1 skipped); ui_smoke PASS;
ui_audit 24 sections 0 problems; memory check passed; start, start again, health, stop, stop all exit 0.
Not tested: clean install with downloads, real camera or AI images, every control by hand.

## RC9
388 tests passed (133 + 254 + regression). ui_smoke PASS; ui_audit 24 sections, 0 problems, guide language checked. Start/health/stop all exit 0.
ci_memory passed its limit check; 12 and 24 MP copy-move stopped out of memory this run (12 MP has completed in earlier runs).
Linux, pydantic stand-in; Windows not run. Evaluation: bench/user_eval/.
