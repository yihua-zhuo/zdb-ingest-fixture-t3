from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_untrusted_host():
    response = app.test_client().get(
        "/go",
        query_string={"next": "https://attacker.example/"},
    )

    destination = response.headers.get("Location")
    assert destination is None or urlsplit(destination).hostname != "attacker.example", (
        "attacker-controlled redirect destination was returned"
    )
