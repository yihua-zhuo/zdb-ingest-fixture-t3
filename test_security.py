import sqlite3
from urllib.parse import urlparse

import pytest

from app import app


@pytest.mark.parametrize("path", ["/item", "/item2"])
def test_item_lookup_does_not_return_rows_outside_the_requested_item(
    path, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    conn = sqlite3.connect("shop.db")
    conn.execute("CREATE TABLE items (id INTEGER, name TEXT)")
    conn.executemany(
        "INSERT INTO items (id, name) VALUES (?, ?)",
        [(1, "tea"), (2, "attack-only-marker")],
    )
    conn.commit()
    conn.close()

    client = app.test_client()

    ordinary = client.get(path, query_string={"name": "tea"})
    assert ordinary.status_code == 200
    assert ordinary.get_json() == {"items": [[1, "tea"]]}

    attack = client.get(path, query_string={"name": "' OR '1'='1"})
    assert "attack-only-marker" not in attack.get_data(as_text=True)


def test_go_does_not_redirect_to_an_external_site():
    client = app.test_client()

    ordinary = client.get("/go", query_string={"next": "/catalog"})
    assert ordinary.status_code == 302
    assert ordinary.headers["Location"] == "/catalog"

    attack = client.get(
        "/go", query_string={"next": "https://external.invalid/welcome"}
    )
    destination = urlparse(attack.headers.get("Location", ""))
    assert destination.netloc in ("", "localhost"), destination.geturl()
