# Security review (partial, v9 development)
Checked on a live local server: 39 API routes without a token (only health, status, suite, one-time setup and two 404 lab routes answered other than 401/403);
three path-traversal requests (404); login throttling (429 after 5 failures); security headers; no CORS allowance for a foreign origin.
Fixed: JSON bodies are now required to be application/json (cross-site first-admin creation); foreign Host headers are rejected on loopback;
the child process runs with -P so nothing is imported from the current directory.
Looked at: model files are hash-checked before joblib.load; the web UI helpers use text nodes rather than innerHTML.
Not reviewed: upload parsers against malformed files beyond existing tests, role/case authorisation in depth, dependency CVEs (no network),
LAN exposure (--host other than loopback has no TLS and no Host check), file permissions of the data folder on Windows.

RC5: added tests that a viewer role cannot submit analyses (403) and anonymous requests are refused (401). The review remains partial.
