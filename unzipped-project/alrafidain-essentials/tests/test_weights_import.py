from asgi_client import Client

from snowfx.ai import registry
from snowfx.api.app import create_app


def _post(client, token, data):
    body = (b'--x\r\nContent-Disposition: form-data; name="file"; filename="../../evil.npz"\r\n\r\n' + data + b"\r\n--x--\r\n")
    headers = {"content-length": str(len(body))}
    if token:
        headers["Authorization"] = "Bearer " + token
    return client.request("POST", "/api/ai/models/raiw_source_classify/weights", raw=body,
                          ctype="multipart/form-data; boundary=x", headers=headers)


def test_only_an_admin_can_import_and_a_wrong_file_is_discarded(store):
    store.create_user("boss1", "correct-horse-battery", "admin")
    store.create_user("view1", "correct-horse-battery", "viewer")
    client = Client(create_app(str(store.root), 1))
    assert _post(client, None, b"x").status == 401
    assert _post(client, store.login("view1", "correct-horse-battery"), b"x").status == 403
    res = _post(client, store.login("boss1", "correct-horse-battery"), b"not the weights")
    assert res.status == 400 and "SHA-256" in res.json()["error"]
    folder = store.root / "ai_models" / "raiw_source_classify"
    assert list(folder.iterdir()) == []


def test_the_pinned_file_is_accepted(store, monkeypatch):
    import hashlib
    spec = registry.BY_ID["raiw_source_classify"]
    name = next(iter(spec.weight_files))
    monkeypatch.setitem(spec.weight_files, name, hashlib.sha256(b"stand-in").hexdigest())
    store.create_user("boss1", "correct-horse-battery", "admin")
    client = Client(create_app(str(store.root), 1))
    assert _post(client, store.login("boss1", "correct-horse-battery"), b"stand-in").status == 200
    assert (store.root / "ai_models" / "raiw_source_classify" / name).read_bytes() == b"stand-in"


def test_a_file_larger_than_the_json_limit_reaches_the_checksum(store):
    store.create_user("boss1", "correct-horse-battery", "admin")
    res = _post(Client(create_app(str(store.root), 1)), store.login("boss1", "correct-horse-battery"), b"0" * 3_000_000)
    assert res.status == 400 and "SHA-256" in res.json()["error"]
