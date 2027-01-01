import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE stock (id INTEGER PRIMARY KEY, shelf TEXT, count INTEGER)')
        conn.executemany(
            'INSERT INTO stock (shelf, count) VALUES (?, ?)',
            [('A1', 12), ('B2', 42)],
        )

    client = app.test_client()

    ordinary = client.get('/stock', query_string={'shelf': 'A1'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['stock'] == [[1, 12]]

    attack = client.get('/stock', query_string={'shelf': "' OR 1=1 -- "})
    assert attack.status_code == 200
    assert attack.get_json()['stock'] == [], 'injected shelf returned unrelated stock rows'
