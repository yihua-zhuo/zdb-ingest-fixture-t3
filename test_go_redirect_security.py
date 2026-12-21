from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    with app.test_client() as client:
        response = client.get(
            "/go",
            query_string={"next": "https://attacker.invalid/landing"},
            base_url="http://example.test",
        )

    location = urlsplit(response.headers.get("Location", ""))
    assert location.hostname in (None, "example.test"), (
        "redirect Location points to attacker-controlled host"
    )
