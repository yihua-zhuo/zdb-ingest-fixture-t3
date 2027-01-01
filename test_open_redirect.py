from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_external_url():
    client = app.test_client()

    ordinary = client.get('/go', query_string={'next': '/'})
    assert ordinary.status_code == 302
    assert ordinary.headers['Location'] == '/'

    attack_url = 'https://attacker.invalid/marker'
    attacked = client.get('/go', query_string={'next': attack_url})
    location = attacked.headers.get('Location')
    parsed_location = urlsplit(location) if location else None
    assert (
        parsed_location is None
        or (parsed_location.scheme == '' and parsed_location.netloc == '')
    ), 'external redirect was returned'
