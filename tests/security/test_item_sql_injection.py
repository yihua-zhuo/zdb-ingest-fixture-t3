import sqlite3

from app import app


def test_item_name_cannot_read_other_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'ordinary-item'), (2, 'private-marker')],
        )

    client = app.test_client()

    ordinary = client.get('/item', query_string={'name': 'ordinary-item'})
    assert ordinary.status_code == 200
    assert ordinary.json == {'items': [[1, 'ordinary-item']]}

    attack = client.get(
        '/item',
        query_string={'name': "' OR name='private-marker' --"},
    )
    assert attack.status_code == 200
    assert attack.json == {'items': []}, (
        'an injected name must not return rows belonging to another name'
    )
