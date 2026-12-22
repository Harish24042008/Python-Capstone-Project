import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db"), "SECRET_KEY": "test"})
    return app.test_client()


def post(client, url, **data):
    client.get("/")
    with client.session_transaction() as s:
        data["csrf"] = s["csrf"]
    return client.post(url, data=data, follow_redirects=True)


def test_add_and_delete(client):
    r = post(client, "/add", spent_on="2026-12-22", category="Food", amount="120.50", note="Lunch")
    assert "Total: ₹120.50" in r.get_data(as_text=True)
    assert "Lunch" in client.get("/export.csv").get_data(as_text=True)
    assert "No expenses yet" in post(client, "/delete/1").get_data(as_text=True)


@pytest.mark.parametrize("amount", ["-5", "abc", "NaN", "1.234"])
def test_bad_amount(client, amount):
    r = post(client, "/add", spent_on="2026-12-22", category="Food", amount=amount)
    assert "No expenses yet" in r.get_data(as_text=True)


def test_csrf_required(client):
    assert client.post("/add", data={}).status_code == 400
