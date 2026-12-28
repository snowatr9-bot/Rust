"""Drive a running app like a user: setup, upload, analyse, export PDF and JSON. python smoke.py PORT"""
import io, json, struct, sys, time, urllib.request, uuid, zlib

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


for _ in range(240):
    try:
        call("/api/health"); break
    except Exception:
        time.sleep(0.5)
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
