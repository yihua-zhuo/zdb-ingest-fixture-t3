import sqlite3

from app import app


def test_item_name_filter_does_not_return_other_items(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Public",), ("Hidden marker",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "Public"})
    assert ordinary_response.json == {"items": [[1, "Public"]]}

    attack_response = client.get(
        "/item", query_string={"name": "' OR name='Hidden marker"}
    )
    assert attack_response.json["items"] == [], (
        "injected name filter returned an unrelated item"
    )
