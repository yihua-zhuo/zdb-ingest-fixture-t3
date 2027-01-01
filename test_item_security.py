import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_name_cannot_change_sql(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
        )
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "ordinary-item"), (2, "second-item")],
        )

    with app.test_client() as client:
        ordinary = client.get(route, query_string={"name": "ordinary-item"})
        assert ordinary.status_code == 200
        assert ordinary.get_json()["items"] == [[1, "ordinary-item"]]

        attack = client.get(route, query_string={"name": "' OR '1'='1"})
        assert attack.status_code == 200 or 400 <= attack.status_code < 500
        if attack.status_code == 200:
            assert attack.get_json()["items"] == []
