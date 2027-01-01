import sqlite3

from app import app


def test_item_lookup_does_not_return_other_items_through_union(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
        )
        connection.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("public-item",), ("marker-item",)],
        )

    with app.test_client() as client:
        ordinary_response = client.get("/item", query_string={"name": "public-item"})
        assert ordinary_response.status_code == 200
        assert ordinary_response.get_json()["items"] == [[1, "public-item"]]

        attack_response = client.get(
            "/item",
            query_string={
                "name": "missing-item' UNION SELECT id, name FROM items -- "
            },
        )

    items = (attack_response.get_json(silent=True) or {}).get("items", [])
    assert [2, "marker-item"] not in items, "injected lookup exposed marker-item"
