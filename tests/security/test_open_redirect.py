from urllib.parse import urlsplit

from app import app


def test_go_allows_local_redirect_but_rejects_external_destination():
    client = app.test_client()

    ordinary = client.get('/go', query_string={'next': '/dashboard'})
    assert ordinary.status_code == 302
    assert ordinary.headers['Location'] == '/dashboard'

    attack = client.get('/go', query_string={'next': 'https://attacker.invalid/marker'})
    location = attack.headers.get('Location', '')
    destination = urlsplit(location)
    assert not destination.scheme and not destination.netloc, (
        f'external redirect allowed: {location}'
    )
