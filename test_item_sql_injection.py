import sqlite3

from app import app


def test_item_search_returns_only_an_exact_name_match(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        conn.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "pear"), (2, "marker")],
        )

    with app.test_client() as client:
        benign = client.get("/item", query_string={"name": "pear"})
        assert benign.status_code == 200
        assert benign.get_json()["items"] == [[1, "pear"]]

        injected = client.get("/item", query_string={"name": "' OR name='marker"})
        assert (
            400 <= injected.status_code < 500
            or injected.status_code == 200
            and injected.get_json()["items"] == []
        ), "SQL search must not return a different item for a crafted name"
