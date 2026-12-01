"""Tests of creditlens/data/logos.py: the company logo of each card, from a free web service, cached.

The tests never call the internet: requests.get is replaced by small fakes (conftest.py blocks it anyway).
"""

import base64

import pytest
import requests

from creditlens.data import logos, sec_client

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 40  # the start of a PNG file: enough for the checks


class FakeResponse:
    def __init__(self, status=200, content=PNG, content_type="image/png"):
        self.status_code = status
        self.content = content
        self.headers = {"content-type": content_type}


@pytest.fixture
def calls(monkeypatch):
    """Record the URLs asked; answer with the response stored in calls.response."""
    class Calls(list):  # a list of URLs that also holds the next response
        response = FakeResponse()

    recorded = Calls()

    def fake_get(url, *args, **kwargs):
        recorded.append(url)
        return recorded.response

    monkeypatch.setattr(requests, "get", fake_get)
    return recorded


def test_a_logo_is_downloaded_once_then_read_from_the_cache(calls):
    first = logos.logo_data_uri("AAPL")
    second = logos.logo_data_uri("AAPL")

    assert first == second == "data:image/png;base64," + base64.b64encode(PNG).decode()
    assert calls == [logos.LOGO_URL.format(ticker="AAPL")]  # one download only
    assert (sec_client.CACHE_DIR / "logos" / "AAPL.png").read_bytes() == PNG


@pytest.mark.parametrize("response", [
    FakeResponse(status=404, content=b"Not Found", content_type="text/html"),  # unknown ticker
    FakeResponse(content=b"<html>error</html>", content_type="text/html"),  # not an image
    FakeResponse(content=b"GIF89a....", content_type="image/png"),  # says PNG but is not one
    FakeResponse(content=PNG + b"\x00" * logos.MAX_LOGO_BYTES),  # far too big for a logo
])
def test_no_logo_when_the_service_gives_no_proper_png(calls, response):
    calls.response = response

    assert logos.logo_data_uri("ZZZZ") is None
    assert not (sec_client.CACHE_DIR / "logos" / "ZZZZ.png").exists()  # nothing bad is cached


def test_a_missing_logo_is_not_asked_again_at_each_redraw(calls):
    calls.response = FakeResponse(status=404, content=b"Not Found", content_type="text/html")

    assert logos.logo_data_uri("NONE") is None
    assert logos.logo_data_uri("NONE") is None
    assert len(calls) == 1  # the page is redrawn at every click: one request only


def test_no_logo_and_no_error_without_internet(monkeypatch):
    def no_network(*args, **kwargs):
        raise requests.ConnectionError("no network")

    monkeypatch.setattr(requests, "get", no_network)

    assert logos.logo_data_uri("AAPL") is None  # the card shows the initials instead


def test_a_ticker_that_is_not_a_ticker_is_never_sent(calls):
    assert logos.logo_data_uri("../etc") is None
    assert logos.logo_data_uri("A B") is None
    assert calls == []


def test_a_class_share_ticker_with_a_dash_is_accepted(calls):
    assert logos.logo_data_uri("BRK-B") is not None
    assert calls == [logos.LOGO_URL.format(ticker="BRK-B")]


def test_initials_for_the_badge_when_there_is_no_logo():
    assert logos.initials("AAPL") == "AAPL"
    assert logos.initials("BRK-B") == "BRKB"
    assert logos.initials("GOOGLX") == "GOOG"  # at most 4 letters fit in the badge


def png(colour: tuple, background: tuple) -> bytes:
    """A small PNG: a 10 x 10 square of ``colour`` on a 20 x 20 ``background`` (RGBA)."""
    from io import BytesIO

    from PIL import Image

    image = Image.new("RGBA", (20, 20), background)
    image.paste(Image.new("RGBA", (10, 10), colour), (5, 5))
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.mark.parametrize("colour, background, light", [
    ((255, 255, 255, 255), (0, 0, 0, 0), True),  # a white logo on transparency (NKE): needs a dark tile
    ((0, 0, 0, 255), (0, 0, 0, 0), False),  # a black logo on transparency
    ((0, 0, 0, 255), (255, 255, 255, 255), False),  # a black logo on its own white square (AAPL)
])
def test_a_white_logo_on_transparency_is_told_apart(calls, colour, background, light):
    calls.response = FakeResponse(content=png(colour, background))

    assert logos.logo_data_uri("LOGO") is not None
    assert logos.is_light_logo("LOGO") is light


def test_no_logo_is_not_light():
    assert logos.is_light_logo("NONE") is False

