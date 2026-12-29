import json

from PIL import Image

from asgi_client import Client
from conftest import synth_scene
from snowfx.api.app import create_app
from snowfx.engines import load_all
from snowfx.jobs.queue import JobManager
from snowfx.reports import builder
from test_compare_jobs import wait


def test_every_engine_runs_on_stored_evidence_and_reports(store, user, tmp_path):
    inv = store.create_investigation(user, "W-1", "workflow")
    path = tmp_path / "x.jpg"
    Image.fromarray(synth_scene(512, 384, 5)).save(path, quality=90)
    ev = store.ingest(user, inv, str(path), "x.jpg")
    jm, problems = JobManager(store, 1), {}
    for name in load_all():
        if name != "compare":                      # needs a second image; covered in test_compare_jobs
            job = wait(jm, jm.submit(user, name, ev["id"]), timeout=120)
            if job.state != "completed":
                problems[name] = (job.state, job.error)
    assert not problems
    report = json.load(open(builder.write_json(store, user, inv, ""), encoding="utf-8"))
    assert report["evidence"][0]["categories"]["ai_edited"]["outcome"] == "insufficient"
    assert builder.write_pdf(store, user, inv, "", lang="ar").endswith(".pdf")


def test_viewer_cannot_submit_and_anonymous_is_refused(store):
    store.create_user("viewer1", "correct-horse-battery", "viewer")
    client = Client(create_app(str(store.root), 1))
    auth = {"Authorization": "Bearer " + store.login("viewer1", "correct-horse-battery")}
    body = {"engine": "ela", "evidence_id": 1}
    assert client.request("POST", "/api/jobs/submit", json_body=body, headers=auth).status == 403
    assert client.request("POST", "/api/jobs/submit", json_body=body).status == 401
