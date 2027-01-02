import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    conn = sqlite3.connect('shop.db')
    conn.execute('CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)')
    conn.executemany(
        'INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)',
        [(1, 5, 'front'), (2, 9, 'back')],
    )
    conn.commit()
    conn.close()

    with app.test_client() as client:
        ordinary = client.get('/stock', query_string={'shelf': 'front'})
        assert ordinary.status_code == 200
        assert ordinary.get_json()['stock'] == [[1, 5]]

        attack = client.get('/stock', query_string={'shelf': "' OR '1'='1"})
        assert attack.status_code == 200
        assert attack.get_json()['stock'] == []
