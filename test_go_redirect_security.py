from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    external_url = 'https://attacker.example/marker'

    with app.test_client() as client:
        response = client.get('/go', query_string={'next': external_url})

    if 300 <= response.status_code < 400:
        location = response.headers.get('Location', '')
        hostname = urlsplit(location).hostname
        assert hostname in (None, 'localhost'), (
            f'redirected to external host: {hostname}'
        )
