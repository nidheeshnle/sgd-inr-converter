from app import app


def test_health():
    assert app.test_client().get("/health").json["status"] == "ok"


def test_convert_valid():
    r = app.test_client().get("/api/convert?amount=10")
    assert r.status_code == 200
    assert r.json["inr"] > 0


def test_convert_invalid():
    assert app.test_client().get("/api/convert?amount=abc").status_code == 400
