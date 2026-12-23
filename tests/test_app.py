import os, secrets, tempfile, uuid
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ["DB_PATH"] = str(Path(tmp.name) / "tests.db")
os.environ["ADMIN_TOKEN"] = secrets.token_urlsafe()
from main import app, db, path
from model import predict

client = TestClient(app)


@pytest.mark.parametrize(
    "q,k",
    [
        ("hi", "hello"),
        ("PRICING!!!", "price"),
        ("How much would you charge", "price"),
        ("pricng", "price"),
        ("Hosting???", "hosting"),
        ("SEO", "seo"),
        ("What is the weather", "unknown"),
        ("...", "unknown"),
        ("pizza menu", "unknown"),
        ("website development", "services"),
        ("PAYMENT", "payment"),
        ("thank you", "thanks"),
    ],
)
def test_model(q, k):
    assert predict(q)[0] == k


def ask(q, sid):
    return client.post("/api/chat", json=dict(message=q, session=sid))


@pytest.mark.parametrize("bad", ["", "  ", "x" * 601])
def test_validation(bad):
    assert ask(bad, str(uuid.uuid4())).status_code == 422


@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/health",
        "/admin.html",
        "/chat.html",
        "/api/config",
        "/style.css",
        "/app.js",
    ],
)
def test_routes(path):
    assert client.get(path).status_code == 200


def test_private():
    assert client.get("/api/analytics").status_code in (401, 403)
    assert (
        client.get(
            "/api/analytics", headers={"Authorization": "Bearer invalid"}
        ).status_code
        == 403
    )
    assert client.get("/training.json").status_code == 404


def test_flow():
    assert path == Path(tmp.name) / "tests.db"
    with db() as c:
        c.execute("delete from events")
    a, b = str(uuid.uuid4()), str(uuid.uuid4())
    x = ask("hosting", a).json()
    y = ask("tell me more", a).json()
    z = ask("zzzzz", b).json()
    assert y["topic"] == "hosting" and y["confidence"] is None
    assert z["topic"] == "unknown"

    def vote(sid, v):
        return client.post(
            "/api/feedback", json=dict(id=x["id"], session=sid, positive=v)
        )

    assert vote(b, True).status_code == 404
    assert vote(a, False).is_success
    assert vote(a, True).is_success
    d = client.get(
        "/api/analytics",
        headers={"Authorization": "Bearer " + os.environ["ADMIN_TOKEN"]},
    ).json()
    t = d["totals"]
    assert (
        t["queries"],
        t["conversations"],
        t["matched"],
        t["unmatched"],
        t["positive"],
        t["negative"],
    ) == (3, 2, 2, 1, 1, 0)
    assert t["latency"] == pytest.approx(sum(r["ms"] for r in (x, y, z)) / 3)
    assert t["confidence"] == pytest.approx((x["confidence"] + z["confidence"]) / 2)
    assert (
        d["topics"][0]["queries"] == 2
        and sum(row["queries"] for row in d["daily"]) == 3
    )
    assert a not in str(d) and "zzzzz" not in str(d)


def test_disabled_admin(monkeypatch):
    monkeypatch.delenv("ADMIN_TOKEN")
    assert (
        client.get(
            "/api/analytics", headers={"Authorization": "Bearer invalid"}
        ).status_code
        == 403
    )


def test_person_request():
    assert predict("Can I speak to a real person?")[0] == "contact"
