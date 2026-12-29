"""Started by the desktop shell with the bundled Python: python launcher.py PORT DATA_DIR.
Serves the unchanged application and exits when the shell is gone (normal exit or crash)."""
import faulthandler
import os
import runpy
import socket
import sys
import threading
import time

APP = os.path.dirname(os.path.abspath(__file__))


def _exit_with_parent():
    parent = os.environ.get("SNOWFX_PARENT_PID", "")
    if os.name == "nt" and parent.isdigit():
        # Wait on the shell process itself. A blocking stdin read in a thread can hang DLL loading (NumPy) on Windows.
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        handle = kernel.OpenProcess(0x00100000, False, int(parent))          # SYNCHRONIZE
        if not handle:
            print(f"launcher: cannot watch the shell (error {ctypes.get_last_error()})", flush=True)
            return
        kernel.WaitForSingleObject(handle, 0xFFFFFFFF)
    elif os.name == "nt":
        return
    else:
        sys.stdin.buffer.read()                                              # EOF when the shell closes the pipe
    os._exit(0)


def _cancel_stack_dump_when_listening(port):
    while True:
        try:
            socket.create_connection(("127.0.0.1", port), 1).close()
            break
        except OSError:
            time.sleep(0.5)
    faulthandler.cancel_dump_traceback_later()
    print("launcher: listening", flush=True)


if __name__ == "__main__":
    port, data = sys.argv[1], sys.argv[2]
    print(f"launcher: Python {sys.version.split()[0]} starting on port {port}", flush=True)
    faulthandler.dump_traceback_later(75)        # if start-up hangs, the log shows where
    os.makedirs(data, exist_ok=True)
    sys.path.insert(0, APP)
    threading.Thread(target=_exit_with_parent, daemon=True).start()
    threading.Thread(target=_cancel_stack_dump_when_listening, args=(int(port),), daemon=True).start()
    sys.argv = ["snowfx", "serve", "--host", "127.0.0.1", "--port", port, "--data", data]
    runpy.run_module("snowfx", run_name="__main__")
