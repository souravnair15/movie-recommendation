"""Thin wrapper around The Movie Database (TMDB) REST API.

All functions raise TmdbError on failure so the UI layer can show a
friendly message instead of crashing.
"""
from __future__ import annotations

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.config import TMDB_API_KEY

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE = "https://image.tmdb.org/t/p"


class TmdbError(Exception):
    pass


def _build_session() -> requests.Session:
    """A session with automatic retries + backoff. This absorbs the
    intermittent 'connection reset' errors some antivirus/firewall setups
    cause on the first attempt, instead of failing the whole request."""
    session = requests.Session()
    retry = Retry(
        total=4,
        connect=4,
        read=4,
        backoff_factor=1.5,  # 0s, 1.5s, 3s, 4.5s between attempts
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            ),
            "Accept": "application/json",
        }
    )
    return session


_session = _build_session()


def poster_url(path: str | None, size: str = "w342") -> str | None:
    return f"{IMAGE_BASE}/{size}{path}" if path else None


def backdrop_url(path: str | None, size: str = "w780") -> str | None:
    return f"{IMAGE_BASE}/{size}{path}" if path else None


def _get(path: str, params: dict | None = None) -> dict:
    if not TMDB_API_KEY or TMDB_API_KEY == "your_tmdb_api_key_here":
        raise TmdbError(
            "Missing TMDB API key. Copy .env.example to .env and add your "
            "key from themoviedb.org/settings/api"
        )
    params = dict(params or {})
    params["api_key"] = TMDB_API_KEY
    try:
        resp = _session.get(f"{BASE_URL}{path}", params=params, timeout=20)
    except requests.RequestException as exc:
        raise TmdbError(
            f"Network error after retries: {exc}\n\n"
            "If this keeps happening, it's usually antivirus/firewall "
            "software intercepting Python's connections. Try temporarily "
            "disabling antivirus real-time protection to confirm, then add "
            "a permanent exception for python.exe."
        ) from exc

    if not resp.ok:
        try:
            message = resp.json().get("status_message", resp.reason)
        except ValueError:
            message = resp.reason
        raise TmdbError(f"TMDB error ({resp.status_code}): {message}")

    return resp.json()


def get_genres() -> list[dict]:
    return _get("/genre/movie/list")["genres"]


def get_languages() -> list[dict]:
    return _get("/configuration/languages")


def get_trending(time_window: str = "week") -> list[dict]:
    return _get(f"/trending/movie/{time_window}")["results"]


def get_popular(page: int = 1) -> dict:
    return _get("/movie/popular", {"page": page})


def discover_movies(
    query: str = "",
    year: str = "",
    genre_id: str = "",
    language: str = "",
    sort_by: str = "popularity.desc",
    page: int = 1,
) -> dict:
    """Unified search/filter used by the main browse grid."""
    if query:
        return _get(
            "/search/movie",
            {"query": query, "page": page, "year": year or None},
        )
    return _get(
        "/discover/movie",
        {
            "with_genres": genre_id or None,
            "primary_release_year": year or None,
            "with_original_language": language or None,
            "sort_by": sort_by,
            "page": page,
        },
    )


def get_movie_details(movie_id: int) -> dict:
    return _get(
        f"/movie/{movie_id}",
        {"append_to_response": "credits,videos,recommendations"},
    )
