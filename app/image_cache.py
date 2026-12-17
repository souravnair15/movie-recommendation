"""Downloads and caches poster/backdrop images, and loads them off the
main thread so the UI never freezes while scrolling a grid of posters.
"""
from __future__ import annotations

import hashlib
import io
import threading
from pathlib import Path

import requests
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

CACHE_DIR = Path.home() / ".movie_recommender_cache"
CACHE_DIR.mkdir(exist_ok=True)

_memory_cache: dict[str, Image.Image] = {}

_session = requests.Session()
_retry = Retry(total=3, connect=3, read=3, backoff_factor=1.0)
_session.mount("https://", HTTPAdapter(max_retries=_retry))
_session.headers.update(
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        )
    }
)


def _cache_path(url: str) -> Path:
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{digest}.img"


def _load_sync(url: str) -> Image.Image | None:
    if url in _memory_cache:
        return _memory_cache[url]

    path = _cache_path(url)
    try:
        if path.exists():
            data = path.read_bytes()
        else:
            resp = _session.get(url, timeout=20)
            resp.raise_for_status()
            data = resp.content
            path.write_bytes(data)
        image = Image.open(io.BytesIO(data)).convert("RGB")
        _memory_cache[url] = image
        return image
    except Exception:
        return None


def load_async(url: str | None, callback) -> None:
    """Fetch `url` on a background thread, then call `callback(image)` on
    that same thread. Callers must hop back to the Tk main thread (e.g.
    via `widget.after(0, ...)`) before touching any widgets.
    """
    if not url:
        callback(None)
        return

    if url in _memory_cache:
        callback(_memory_cache[url])
        return

    def worker():
        image = _load_sync(url)
        callback(image)

    threading.Thread(target=worker, daemon=True).start()
