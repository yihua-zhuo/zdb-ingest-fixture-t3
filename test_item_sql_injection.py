import sqlite3

from app import app


def test_item_name_cannot_return_rows_outside_an_exact_match(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('ordinary-item',), ('private-marker',)],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'ordinary-item'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'ordinary-item']]

    attack = client.get('/item', query_string={'name': "' OR '1'='1"})
    attack_items = (attack.get_json(silent=True) or {}).get('items', [])
    assert (
        300 <= attack.status_code < 500
        or (200 <= attack.status_code < 300 and attack_items == [])
    ), f'SQL input returned database rows: {attack_items!r}'
