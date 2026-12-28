import json

from asgi_client import Client
from test_ml_disclosure import investigation  # noqa: F401  (evidence with analyses)

from snowfx.api.app import create_app
from snowfx.reports import builder


def test_web_and_json_report_agree(store, user, investigation):  # noqa: F811
    report = json.load(open(builder.write_json(store, user, investigation, "n"), encoding="utf-8"))["evidence"][0]
    client = Client(create_app(str(store.root), 1))
    token = store.login("analyst1", "correct-horse-battery")
    res = client.get(f"/api/evidence/{report['evidence']['id']}/categories", headers={"Authorization": f"Bearer {token}"})
    assert res.status == 200
    assert res.json()["categories"] == report["categories"]
    assert client.get(f"/api/evidence/{report['evidence']['id']}/categories").status == 401
