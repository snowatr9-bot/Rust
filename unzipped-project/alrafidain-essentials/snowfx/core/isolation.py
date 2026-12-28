"""Run one engine's _run() in a separate process with a memory limit and a timeout. The algorithm is unchanged.

SNOWFX_ENGINE_MEMORY_MB  limit for the child (default: available memory minus a reserve of 10 %, at least 384 MB)
SNOWFX_ENGINE_TIMEOUT_S  wall-clock limit (default 600)
Windows enforces the limit with a Job Object; Linux by polling the child's resident memory every 0.1 s.
Other systems get the timeout and crash isolation only.
"""
import os, pickle, subprocess, sys, tempfile, threading, time

_ONE_AT_A_TIME = threading.Lock()     # two heavy children would each be granted the same free memory


class IsolationError(Exception):
    pass


def available_mb():
    try:
        if os.name == "nt":
            import ctypes
            class S(ctypes.Structure):
                _fields_ = [("n", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [(f"v{i}", ctypes.c_uint64) for i in range(7)]
            s = S(); s.n = ctypes.sizeof(S)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            return s.v1 // 2**20
        with open("/proc/meminfo") as fh:
            return next(int(l.split()[1]) // 1024 for l in fh if l.startswith("MemAvailable"))
    except Exception:
        return None


def memory_limit_mb():
    env = os.environ.get("SNOWFX_ENGINE_MEMORY_MB", "")
    if env.isdigit() and int(env) > 0:
        return int(env)
    free = available_mb()
    return max(512, free - max(384, free // 10)) if free else None


def _rss_mb(pid):
    try:
        with open(f"/proc/{pid}/statm") as fh:
            return int(fh.read().split()[1]) * os.sysconf("SC_PAGE_SIZE") / 2**20
    except Exception:
        return 0


def _windows_job(proc, limit_mb):
    """Kernel-enforced per-process limit; closing the handle also kills anything left in the job."""
    import ctypes
    from ctypes import wintypes as w
    class Basic(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", w.DWORD), ("c", ctypes.c_size_t),
                    ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
    class Ext(ctypes.Structure):
        _fields_ = [("Basic", Basic), ("Io", ctypes.c_uint64 * 6), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("j", ctypes.c_size_t), ("k", ctypes.c_size_t), ("l", ctypes.c_size_t)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE
    k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    k.CloseHandle.argtypes = [w.HANDLE]
    job, info = k.CreateJobObjectW(None, None), Ext()
    info.Basic.LimitFlags = 0x2000 | (0x100 if limit_mb else 0)
    info.ProcessMemoryLimit = (limit_mb or 0) * 2**20
    if not (k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
            and k.AssignProcessToJobObject(job, int(proc._handle))):
        k.CloseHandle(job)
        raise IsolationError("Could not apply the Windows memory limit, so the analysis was not run.")
    class Accounting(ctypes.Structure):
        _fields_ = [("t", ctypes.c_int64 * 4), ("faults", w.DWORD), ("total", w.DWORD), ("active", w.DWORD), ("term", w.DWORD)]
    k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
    k.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p]

    def stop():
        # A venv python.exe is a launcher with the real interpreter as its child: end the whole tree and wait for
        # it, otherwise the survivor still holds the log file open while the temporary folder is deleted.
        if proc.poll() is None:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
        k.TerminateJobObject(job, 1)
        a, end = Accounting(), time.monotonic() + 10
        while k.QueryInformationJobObject(job, 1, ctypes.byref(a), ctypes.sizeof(a), None) and a.active:
            if time.monotonic() > end:
                break
            time.sleep(0.05)

    return stop, lambda: k.CloseHandle(job)


def _stop(proc, stop_tree):
    if stop_tree:
        stop_tree()
    if proc.poll() is None:
        proc.kill()
    proc.wait()


def run(engine, ctx, params):
    from .engine import Cancelled
    while not _ONE_AT_A_TIME.acquire(timeout=0.2):
        ctx.check_cancel()
    proc = close = stop_tree = None
    before = set(os.listdir(ctx.out_dir))
    ok = False
    try:
        limit = memory_limit_mb()
        timeout = float(os.environ.get("SNOWFX_ENGINE_TIMEOUT_S") or 600)
        advice = (f" No result was produced; this says nothing about the image. Memory limit: {limit} MB. Free memory "
                  "or set SNOWFX_ENGINE_MEMORY_MB.")
        with tempfile.TemporaryDirectory(prefix="snowfx-iso-") as tmp:
            req, res = os.path.join(tmp, "req"), os.path.join(tmp, "res")
            with open(req, "wb") as fh:
                pickle.dump((type(engine).__module__, type(engine).__qualname__, ctx.path, ctx.evidence_sha256,
                             ctx.out_dir, params, os.getpid()), fh)
            root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            env = {**os.environ, "PYTHONPATH": os.pathsep.join([p for p in sys.path if p] + [root])}
            with open(os.path.join(tmp, "log"), "wb") as log:
                proc = subprocess.Popen([sys.executable, "-P", "-m", "snowfx.core.isolation", req, res],   # -P: nothing imported from the cwd
                                        env=env, stdin=subprocess.PIPE, stdout=log, stderr=log)
                try:
                    if os.name == "nt":
                        stop_tree, close = _windows_job(proc, limit)
                    proc.stdin.write(b"go\n"); proc.stdin.close()     # the child waits until the limit is in place
                    start, peak = time.monotonic(), 0
                    while proc.poll() is None:
                        ctx.check_cancel()
                        peak = max(peak, _rss_mb(proc.pid))
                        if limit and peak > limit:
                            raise IsolationError("Out of memory: the analysis exceeded its memory limit and was stopped." + advice)
                        if time.monotonic() - start > timeout:
                            raise IsolationError(f"Timed out after {timeout:g} s and was stopped. No result was produced.")
                        time.sleep(0.1)
                finally:
                    _stop(proc, stop_tree)     # before the log closes and the temporary folder is removed
            if not os.path.exists(res):
                hint = " The operating system probably ran out of memory." if proc.returncode in (-9, 0xC0000017) else ""
                raise IsolationError(f"The analysis process crashed (exit code {proc.returncode}).{hint}{advice}")
            with open(res, "rb") as fh:
                kind, value, artifacts, fid, peak_child = pickle.load(fh)
        if kind == "memory":
            raise IsolationError("Out of memory inside the analysis process." + advice)
        if kind == "unsupported":
            from ..engines.imgutil import UnsupportedInput
            raise UnsupportedInput(value)
        if kind == "error":
            raise IsolationError(value)
        ctx.artifacts, ctx._fid, ctx.peak_mb = artifacts, fid, peak_child or round(peak, 1)
        ok = True
        return value
    finally:
        if proc and proc.poll() is None:
            _stop(proc, stop_tree)
        if close:
            close()
        if not ok:
            for name in set(os.listdir(ctx.out_dir)) - before:
                os.remove(os.path.join(ctx.out_dir, name))
        _ONE_AT_A_TIME.release()


def _child(req, res):
    import importlib
    sys.stdin.readline()
    with open(req, "rb") as fh:
        module, cls, path, sha, out, params, parent = pickle.load(fh)
    if sys.platform.startswith("linux"):
        import ctypes
        ctypes.CDLL(None).prctl(1, 9)                      # die with the parent
        if os.getppid() != parent:
            return
        with open("/proc/self/oom_score_adj", "w") as fh:  # the OS should pick this process first
            fh.write("1000")
    from .engine import RunContext
    from ..engines.imgutil import UnsupportedInput
    ctx, peak = RunContext(path, sha, out, params), None
    try:
        engine = getattr(importlib.import_module(module), cls)()
        kind, value = "ok", engine._run(ctx, params)
    except UnsupportedInput as e:
        kind, value = "unsupported", str(e)
    except MemoryError:
        kind, value = "memory", ""
    except Exception as e:  # noqa: BLE001
        kind = "memory" if "insufficient memory" in str(e).lower() else "error"
        value = f"{type(e).__name__}: {e}"
    from .sysinfo import peak_rss_mb
    peak = peak_rss_mb()
    with open(res + ".part", "wb") as fh:
        pickle.dump((kind, value, ctx.artifacts, ctx._fid, peak), fh)
    os.replace(res + ".part", res)


if __name__ == "__main__":
    _child(*sys.argv[1:3])
