"""Company logos for the summary cards.

The SEC filings have no logo, so the logo comes from a free web service (no key):
``https://financialmodelingprep.com/image-stock/<TICKER>.png`` (Arthur's choice, 2026-12-01). Like the SEC files,
each logo is downloaded once and saved in the local cache (``app/cache/logos/``, not committed), so the demo works
offline once a company has been shown.

A logo is decoration: when there is none (unknown ticker, no internet, not a proper PNG), the card shows the
ticker's letters in a round badge instead, and nothing else changes. No number comes from this service.
"""

from __future__ import annotations

import base64
import re
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, UnidentifiedImageError

from creditlens.data import sec_client

LOGO_URL = "https://financialmodelingprep.com/image-stock/{ticker}.png"
TIMEOUT = 3  # seconds: a slow logo must not slow the screen down much
MAX_LOGO_BYTES = 200_000  # a logo is a few kB; anything bigger is not what we asked for
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
LIGHT_LUMINANCE = 200  # 0-255: above this, the visible part of a logo is too pale for a white tile
TICKER_PATTERN = re.compile(r"[A-Z0-9-]{1,10}")  # what display.parse_tickers lets through (BRK.B becomes BRK-B)

# Logos the service could not give, while the app runs: the page is redrawn at every click, and asking again each
# time would make it wait up to TIMEOUT per company. Keyed by the cache file, so each test's temporary cache is apart.
_no_logo: set[Path] = set()


def logo_file(ticker: str) -> Path:
    """Where the logo of ``ticker`` is kept (read at call time, so the tests' temporary cache is used)."""
    return sec_client.CACHE_DIR / "logos" / f"{ticker}.png"


def _download(ticker: str) -> bytes | None:
    """The PNG bytes from the service, or None when it gives no proper PNG logo."""
    try:
        response = requests.get(LOGO_URL.format(ticker=ticker), timeout=TIMEOUT)
        content = response.content or b""
        is_png_logo = (response.status_code == 200
                       and response.headers.get("content-type", "").startswith("image/png")
                       and content.startswith(PNG_SIGNATURE)
                       and len(content) <= MAX_LOGO_BYTES)
    except Exception:  # noqa: BLE001 - broad on purpose: a missing or odd logo answer must never stop the page
        return None
    return content if is_png_logo else None


def logo_data_uri(ticker: str) -> str | None:
    """The logo of ``ticker`` as a ``data:`` URI to put in an ``<img>``, or None when there is no logo.

    The image is embedded in the page, so the viewer's browser never contacts the logo service.
    """
    if not TICKER_PATTERN.fullmatch(ticker):
        return None  # never send something that is not a ticker
    path = logo_file(ticker)
    if path.exists():
        content = path.read_bytes()
    elif path in _no_logo:
        return None  # already asked while the app runs: no new request
    else:
        content = _download(ticker)
        if content is None:
            _no_logo.add(path)
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return "data:image/png;base64," + base64.b64encode(content).decode("ascii")


def initials(ticker: str) -> str:
    """The letters shown in the round badge when there is no logo: the ticker without signs, 4 letters at most."""
    return re.sub(r"[^A-Z0-9]", "", ticker)[:4]


def is_light_logo(ticker: str) -> bool:
    """True when the saved logo is pale shapes on a transparent background (Nike's white swoosh): it would vanish
    on a white tile, so the card puts it on a dark one. A logo with its own background is never "light"."""
    path = logo_file(ticker)
    if not path.exists():
        return False
    try:
        image = Image.open(BytesIO(path.read_bytes())).convert("RGBA")
    except (OSError, UnidentifiedImageError):
        return False
    alpha = image.getchannel("A")
    if alpha.getextrema()[0] == 255:
        return False  # no transparency: the logo brings its own background
    grey = image.convert("L")
    visible = [g for g, a in zip(grey.tobytes(), alpha.tobytes()) if a > 128]
    return bool(visible) and sum(visible) / len(visible) > LIGHT_LUMINANCE
