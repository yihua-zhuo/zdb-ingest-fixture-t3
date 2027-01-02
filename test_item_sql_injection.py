import sqlite3

import pytest

from app import app


@pytest.fixture
def shop_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    connection = sqlite3.connect('shop.db')
    connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
    connection.executemany(
        'INSERT INTO items (id, name) VALUES (?, ?)',
        [(1, 'apple'), (2, 'unrequested-marker')],
    )
    connection.commit()
    connection.close()


def test_item_name_filter_does_not_return_other_rows(shop_database):
    with app.test_client() as client:
        ordinary = client.get('/item', query_string={'name': 'apple'})
        assert ordinary.status_code == 200
        assert ordinary.get_json() == {'items': [[1, 'apple']]}

        attack = client.get('/item', query_string={'name': "' OR 1=1 -- "})
        if attack.status_code == 200:
            assert [2, 'unrequested-marker'] not in attack.get_json()['items'], (
                'SQL filter bypass returned an unrequested row'
            )
        else:
            assert 400 <= attack.status_code < 500, (
                'the attack should return no rows or a client error'
            )
