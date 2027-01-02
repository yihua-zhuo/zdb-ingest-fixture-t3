import sqlite3

from app import app


def test_stock_shelf_input_cannot_select_other_shelves(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)')
        conn.executemany(
            'INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)',
            [(1, 12, 'A'), (2, 7, 'B')],
        )

    client = app.test_client()

    ordinary_response = client.get('/stock', query_string={'shelf': 'A'})
    assert ordinary_response.get_json()['stock'] == [[1, 12]]

    attack_response = client.get(
        '/stock', query_string={'shelf': "A' OR shelf = 'B' --"}
    )
    assert attack_response.get_json()['stock'] == [], (
        'injected shelf returned rows from other shelves'
    )
