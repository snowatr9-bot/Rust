"""Process peak memory on POSIX and Windows. Returns None when it cannot be measured; never an invented value."""
import sys


def peak_rss_mb():
    try:
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes as w

            class C(ctypes.Structure):
                _fields_ = [("cb", w.DWORD), ("faults", w.DWORD)] + [(n, ctypes.c_size_t) for n in (
                    "peak", "ws", "qpp", "qp", "qpnp", "qnp", "pf", "ppf")]
            c = C()
            c.cb = ctypes.sizeof(c)
            k, p = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
            k.GetCurrentProcess.restype = w.HANDLE
            p.GetProcessMemoryInfo.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD]
            if not p.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb):
                return None
            return round(c.peak / 2**20, 1)
        import resource
        v = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(v / (2**20 if sys.platform == "darwin" else 1024), 1)
    except Exception:  # noqa: BLE001 - a missing measurement must never fail an analysis
        return None
