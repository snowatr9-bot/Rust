import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request


def _status(url, data=None, headers=None):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=10).status
    except urllib.error.HTTPError as e:
        return e.code


def test_cross_site_setup_and_foreign_host_are_rejected(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "snowfx", "serve", "--data", str(tmp_path), "--port", str(port)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            try:
                _status(base + "/api/health")
                break
            except OSError:
                time.sleep(0.5)
        body = json.dumps({"username": "intruder", "password": "Str0ng-passw0rd!"}).encode()
        assert _status(base + "/api/setup", body, {"Content-Type": "text/plain"}) == 415
        assert _status(base + "/api/health", headers={"Host": "evil.example"}) == 400
        assert _status(base + "/api/health") == 200
    finally:
        proc.terminate()
        proc.wait()
