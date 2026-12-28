"""Started by the desktop shell with the bundled Python: python launcher.py PORT DATA_DIR.
Serves the unchanged application and exits when the shell closes stdin (normal exit or crash)."""
import os
import runpy
import sys
import threading

APP = os.path.dirname(os.path.abspath(__file__))


def _exit_with_parent():
    sys.stdin.buffer.read()          # returns at EOF, when the shell is gone
    os._exit(0)


if __name__ == "__main__":
    port, data = sys.argv[1], sys.argv[2]
    os.makedirs(data, exist_ok=True)
    sys.path.insert(0, APP)
    threading.Thread(target=_exit_with_parent, daemon=True).start()
    sys.argv = ["snowfx", "serve", "--host", "127.0.0.1", "--port", port, "--data", data]
    runpy.run_module("snowfx", run_name="__main__")
