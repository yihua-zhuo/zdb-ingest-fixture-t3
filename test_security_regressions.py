import sqlite3

import pytest

from app import app


@pytest.fixture
def item_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('available',), ('private marker',)],
        )


@pytest.mark.parametrize('route', ['/item', '/item2'])
def test_item_name_cannot_return_unrelated_rows(route, item_database):
    client = app.test_client()

    ordinary = client.get(route, query_string={'name': 'available'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['items'] == [[1, 'available']]

    attack = client.get(route, query_string={'name': "' OR 1=1 -- "})
    assert b'private marker' not in attack.data, (
        'SQL injection returned an unrelated row'
    )


def test_go_does_not_redirect_to_external_site():
    client = app.test_client()

    ordinary = client.get('/go', query_string={'next': '/welcome'})
    assert ordinary.headers['Location'] == '/welcome'

    external = 'https://attacker.invalid/landing'
    attack = client.get('/go', query_string={'next': external})
    assert attack.headers.get('Location') != external, (
        'external redirect was allowed'
    )
