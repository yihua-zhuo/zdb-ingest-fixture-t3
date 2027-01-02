import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE stock (id INTEGER, shelf TEXT, count INTEGER)")
        conn.executemany(
            "INSERT INTO stock (id, shelf, count) VALUES (?, ?, ?)",
            [(1, "A", 5), (2, "B", 12)],
        )

    with app.test_client() as client:
        ordinary = client.get("/stock", query_string={"shelf": "A"})
        assert ordinary.status_code == 200
        assert ordinary.get_json()["stock"] == [[1, 5]]

        attack = client.get("/stock", query_string={"shelf": "' OR 'x'='x"})
        assert attack.status_code == 200
        assert attack.get_json()["stock"] == [], (
            "injected shelf query returned rows from other shelves"
        )
