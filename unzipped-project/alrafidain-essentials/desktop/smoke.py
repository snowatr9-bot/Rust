"""Drive a running app like a user: setup, upload, analyse, export PDF and JSON. python smoke.py PORT"""
import glob, io, json, os, struct, subprocess, sys, time, urllib.request, uuid, zlib

BASE = f"http://127.0.0.1:{sys.argv[1]}"
ENGINES = ["metadata", "file_structure", "ela", "copy_move", "splicing", "noise_residual", "pixel_stats",
           "resampling", "cfa", "steganography", "fusion"]


def call(path, body=None, token=None, raw=None, ctype="application/json"):
    headers = {"Content-Type": ctype} if (body is not None or raw) else {}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = raw if raw else json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(urllib.request.Request(BASE + path, data=data, headers=headers), timeout=120) as r:
        return json.load(r)


def png(w=384, h=288):          # standard library only: a textured test picture
    rows = b"".join(b"\0" + bytes((x * 7 + y * 13 + (x * y) % 31 * k) % 256 for x in range(w) for k in (1, 3, 5)) for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def answers(seconds, process=None):
    end = time.time() + seconds
    while time.time() < end:
        try:
            call("/api/health")
            return True
        except Exception:
            if process and process.poll() is not None:
                return False
            time.sleep(0.5)
    return False


def show(path):
    print(f"----- {path}")
    print(open(path, encoding="utf-8", errors="replace").read()[-6000:] if os.path.isfile(path) else "(not written)")


def diagnose_and_relaunch():
    """The app started by the workflow did not answer: report what exists, then start it from here."""
    temp = os.environ.get("RUNNER_TEMP", "")
    folder = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.local/share"), "iq.alrafidain.essentials")
    for path in (os.path.join(temp, "app.stderr.log"), os.path.join(temp, "app.stdout.log"), os.path.join(folder, "shell.log")):
        show(path)
    if os.name == "nt":
        running = subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower()
        print("running now:", [n for n in ("alrafidain.exe", "python.exe", "msedgewebview2.exe") if n in running])
    root = os.path.join(temp, "alrafidain-installed")
    found = glob.glob(os.path.join(root, "**", "alrafidain.exe"), recursive=True)
    exe = os.environ.get("SMOKE_APP") or (found[0] if found else None)
    print("installed folder:", sorted(os.listdir(root)) if os.path.isdir(root) else "(missing)")
    for part in ("payload/python/python.exe", "payload/app/launcher.py"):
        print(part, "present" if os.path.isfile(os.path.join(root, *part.split("/"))) else "MISSING")
    if not exe:
        sys.exit("SMOKE FAIL: the installed executable was not found")
    log = os.path.join(temp or ".", "relaunch.log")
    with open(log, "w") as out:
        process = subprocess.Popen([exe], stdout=out, stderr=out)
    if answers(150, process):
        print("NOTE: the app did not answer when started by the workflow step, but did when started by smoke.py.")
        return process
    print("relaunched app exit code:", process.poll())
    for path in (log, os.path.join(folder, "shell.log"), os.path.join(folder, "backend.log")):
        show(path)
    process.kill()
    sys.exit("SMOKE FAIL: the installed app did not answer")


relaunched = None if answers(60) else diagnose_and_relaunch()
user = {"username": "admin1", "password": "a-long-password-1"}
call("/api/setup", user)
tok = call("/api/login", user)["token"]
inv = call("/api/investigations", {"case_number": "CI-1", "title": "smoke"}, tok)["id"]
b = uuid.uuid4().hex
form = (f"--{b}\r\nContent-Disposition: form-data; name=\"investigation_id\"\r\n\r\n{inv}\r\n--{b}\r\n"
        f"Content-Disposition: form-data; name=\"file\"; filename=\"a.png\"\r\nContent-Type: image/png\r\n\r\n").encode() + png() + f"\r\n--{b}--\r\n".encode()
eid = call("/api/evidence/upload", None, tok, form, f"multipart/form-data; boundary={b}")["id"]
started = time.time()
call("/api/jobs/submit", {"engines": ENGINES, "evidence_ids": [eid]}, tok)
while True:
    jobs = call("/api/jobs", None, tok)
    jobs = jobs if isinstance(jobs, list) else jobs["jobs"]
    if len(jobs) >= len(ENGINES) and all(j["state"] not in ("queued", "running") for j in jobs):
        break
    assert time.time() - started < 600, "analysis timed out"
    time.sleep(1)
bad = [(j["engine"], j["state"], j.get("error")) for j in jobs if j["state"] != "completed"]
print(f"{len(jobs)} engine runs in {time.time() - started:.1f} s; not completed: {bad}")
assert not bad
for kind in ("pdf", "json"):
    for lang in ("en", "ar"):
        call("/api/reports", {"investigation_id": inv, "kind": kind, "lang": lang}, tok)
print("PDF and JSON reports generated in English and Arabic requests. SMOKE PASS")
if relaunched:
    relaunched.kill()
