import sqlite3

from app import app


def test_item_name_cannot_expand_the_lookup(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "tea"), (2, "coffee")],
        )

    with app.test_client() as client:
        benign_response = client.get("/item", query_string={"name": "tea"})
        response = client.get("/item", query_string={"name": "tea' OR '1'='1"})

    assert benign_response.status_code == 200
    assert benign_response.get_json() == {"items": [[1, "tea"]]}
    assert response.status_code == 200
    assert response.get_json() == {"items": []}, (
        "SQL syntax in the item name must not return unrelated rows"
    )
