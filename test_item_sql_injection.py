import sqlite3

from app import app


def test_item_does_not_return_rows_from_other_tables(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.execute("INSERT INTO items (id, name) VALUES (1, 'ordinary item')")
        conn.execute("CREATE TABLE private_data (id INTEGER PRIMARY KEY, marker TEXT NOT NULL)")
        conn.execute("INSERT INTO private_data (id, marker) VALUES (2, 'private-marker')")

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "ordinary item"})
    assert ordinary_response.get_json() == {"items": [[1, "ordinary item"]]}

    attack = "' UNION SELECT id, marker FROM private_data --"
    attack_response = client.get("/item", query_string={"name": attack})
    assert "private-marker" not in attack_response.get_data(as_text=True), (
        "private marker leaked through /item"
    )
