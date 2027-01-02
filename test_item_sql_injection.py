import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_rows_for_injected_name(tmp_path, monkeypatch, route):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("requested-item",), ("other-item",)],
        )

    with app.test_client() as client:
        ordinary_response = client.get(route, query_string={"name": "requested-item"})
        assert ordinary_response.status_code == 200
        assert ordinary_response.get_json()["items"] == [[1, "requested-item"]]

        attack_response = client.get(route, query_string={"name": "' OR 'x'='x"})
        assert attack_response.status_code < 500, "item lookup errored on the supplied name"
        if attack_response.status_code < 400:
            assert attack_response.get_json()["items"] == [], (
                f"SQL injection returned rows from {route}: "
                f"{attack_response.get_json()['items']}"
            )
