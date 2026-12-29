# Architecture
The base design is described in docs/architecture.md. Added in v9 work:
`BaseEngine.execute` sends engines marked `isolated` (engines/__init__.py `HEAVY`) to core/isolation.py, which runs `_run` in a child process,
one at a time, with a memory limit, timeout and cancellation. Results return through a private temporary file.
