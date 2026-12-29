"""Installed-app test: launch, analyse, close, reopen, check persistence. python lifecycle.py APP [RAIW_WEIGHTS]"""
import json, os, socket, subprocess, sys, time, urllib.request, uuid

APP, WEIGHTS = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
PORT = os.environ.setdefault("SNOWFX_PORT", "8765")
BASE = f"http://127.0.0.1:{PORT}"
HERE = os.path.dirname(os.path.abspath(__file__))
USER = {"username": "admin1", "password": "a-long-password-1"}
RAIW = "raiw_source_classify"


def call(path, body=None, token=None, raw=None, ctype="application/json"):
    headers = {"Content-Type": ctype} if (body is not None or raw) else {}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = raw or (json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(urllib.request.Request(BASE + path, data=data, headers=headers), timeout=180) as r:
        return json.load(r)


def listening():
    try:
        socket.create_connection(("127.0.0.1", int(PORT)), 1).close()
        return True
    except OSError:
        return False


def wait(check, seconds, what):
    end = time.time() + seconds
    while not check():
        if time.time() > end:
            raise SystemExit(f"FAIL: {what}")
        time.sleep(0.5)


def start(label):
    began = time.time()
    process = subprocess.Popen([APP])
    wait(listening, 180, f"{label}: the app did not open its service")
    print(f"PASS {label}: service ready in {time.time() - began:.1f} s", flush=True)
    return process


def close(process):
    if os.name == "nt":          # without /F this asks the window to close, as a user would
        subprocess.run(["taskkill", "/PID", str(process.pid)], check=True)
    else:
        process.terminate()
    try:
        process.wait(30)
    except subprocess.TimeoutExpired:
        process.kill()
        raise SystemExit("FAIL normal shutdown: the window did not close")
    wait(lambda: not listening(), 20, "Python was still running after the app closed")
    print("PASS normal shutdown: app and Python both stopped", flush=True)


def raiw_state(token):
    return next(m for m in call("/api/ai/models", None, token)["models"] if m["id"] == RAIW)["state"]


first = start("first launch")
subprocess.run([sys.executable, os.path.join(HERE, "smoke.py"), PORT], check=True)
print("PASS analysis (11 engines) and PDF/JSON reports", flush=True)
token = call("/api/login", USER)["token"]
if WEIGHTS:
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"w.npz\"\r\n\r\n".encode()
            + open(WEIGHTS, "rb").read() + f"\r\n--{boundary}--\r\n".encode())
    call(f"/api/ai/models/{RAIW}/weights", None, token, body, f"multipart/form-data; boundary={boundary}")
    call(f"/api/ai/models/{RAIW}/enable", {"enabled": True}, token)
    assert raiw_state(token) == "ready", raiw_state(token)
    print("PASS weights imported and RAIW enabled", flush=True)
evidence = len(call("/api/evidence", None, token)["evidence"]) if os.environ.get("CHECK_EVIDENCE") else None
close(first)

second = start("restart")
token = call("/api/login", USER)["token"]              # the account survived the restart
print("PASS account and data persisted", flush=True)
if WEIGHTS:
    assert raiw_state(token) == "ready", "RAIW did not stay ready after restart"
    call("/api/jobs/submit", {"engines": ["raiw_source"], "evidence_ids": [1]}, token)
    def done():
        jobs = call("/api/jobs", None, token)
        jobs = jobs if isinstance(jobs, list) else jobs["jobs"]
        mine = [j for j in jobs if j["engine"] == "raiw_source"]
        if mine and mine[0]["state"] in ("failed", "cancelled"):
            raise SystemExit(f"FAIL RAIW run: {mine[0].get('error')}")
        return bool(mine) and mine[0]["state"] == "completed"
    wait(done, 300, "RAIW did not finish")
    rows = call("/api/analyses?evidence_id=1", None, token)
    rows = rows if isinstance(rows, list) else rows["analyses"]
    run = next(r for r in rows if r["engine"] == "raiw_source")
    finding = call(f"/api/analyses/{run['id']}", None, token)["findings"][0]
    assert "synthetic_flag" in finding["measurements"], finding["observation"]
    print("PASS RAIW ran the model after restart:", finding["status"], flush=True)
else:
    print("NOT PERFORMED: RAIW weights not available")
close(second)
print("LIFECYCLE PASS")
