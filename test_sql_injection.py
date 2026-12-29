import sqlite3

import pytest

from app import app


@pytest.mark.parametrize('route', ['/item', '/item2'])
def test_item_name_is_treated_as_data(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        conn.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'Widget'), (2, "O'Brien")],
        )

    response = app.test_client().get(route, query_string={'name': "O'Brien"})

    assert response.status_code == 200
    assert response.get_json() == {'items': [[2, "O'Brien"]]}
