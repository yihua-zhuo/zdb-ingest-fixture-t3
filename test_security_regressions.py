import sqlite3

import pytest

from app import app


@pytest.mark.parametrize('route', ['/item', '/item2'])
def test_item_search_does_not_return_other_rows(tmp_path, monkeypatch, route):
    monkeypatch.chdir(tmp_path)
    connection = sqlite3.connect('shop.db')
    connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
    connection.execute('INSERT INTO items (id, name) VALUES (?, ?)', (1, 'catalog-item'))
    connection.execute('INSERT INTO items (id, name) VALUES (?, ?)', (2, 'private-row-marker'))
    connection.commit()
    connection.close()

    client = app.test_client()
    ordinary_response = client.get(f'{route}?name=catalog-item')
    assert ordinary_response.get_json() == {'items': [[1, 'catalog-item']]}

    response = client.get(f'{route}?name=%27%20OR%201%3D1--%20')
    assert 'private-row-marker' not in response.get_data(as_text=True)


def test_go_does_not_redirect_to_an_external_destination():
    client = app.test_client()

    ordinary_response = client.get('/go')
    assert ordinary_response.headers['Location'] == '/'

    attack_destination = 'https://attacker.invalid/landing'
    response = client.get('/go', query_string={'next': attack_destination})
    assert response.headers['Location'] != attack_destination
