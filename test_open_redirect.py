from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_destination():
    external_destination = 'https://outside.example/marker'

    response = app.test_client().get('/go', query_string={'next': external_destination})

    location = response.headers.get('Location')
    parsed_location = urlsplit(location) if location else None
    assert parsed_location is None or (
        not parsed_location.scheme and not parsed_location.netloc
    ), f'external redirect destination was returned: {location}'
