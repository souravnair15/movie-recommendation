"""Main window: header + search/filter bar + a responsive grid of poster
cards with a "Load more" pager, all backed by live TMDB data."""
from __future__ import annotations

import threading

import customtkinter as ctk

from app import config, tmdb_api
from app.ui import styles
from app.ui.filter_bar import FilterBar
from app.ui.movie_card import MovieCard
from app.ui.movie_detail import MovieDetailWindow

ctk.set_appearance_mode("dark")


class MovieApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("REEL — Find your next watch")
        self.geometry("1180x780")
        self.configure(fg_color=styles.BG)

        self.cards: list[MovieCard] = []
        self.results: list[dict] = []
        self.page = 1
        self.total_pages = 1
        self.query = ""
        self.filters = {"genre_id": "", "year": "", "language": "", "sort_by": "popularity.desc"}
        self._column_count = 6
        self._request_id = 0
        self._loading = False

        self._build_header()
        self._build_status_bar()
        self._build_grid_area()

        if config.has_valid_key():
            self._load_lookup_data()
        else:
            self._show_status(
                "No TMDB API key found. Copy .env.example to .env and add your "
                "free key from themoviedb.org/settings/api, then restart the app.",
                error=True,
            )

    # ---------- layout ----------

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color=styles.SURFACE, height=56, corner_radius=0)
        header.pack(fill="x", side="top")

        ctk.CTkLabel(
            header, text="REEL", font=("Arial Black", 20), text_color=styles.ACCENT,
        ).pack(side="left", padx=20, pady=10)

        self.filter_bar_container = ctk.CTkFrame(self, fg_color=styles.BG)
        self.filter_bar_container.pack(fill="x", side="top")

    def _build_status_bar(self):
        self.status_label = ctk.CTkLabel(
            self, text="", font=styles.FONT_BODY, text_color=styles.TEXT_MUTED,
        )
        self.status_label.pack(fill="x", padx=20, pady=(4, 0))

    def _build_grid_area(self):
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=styles.BG)
        self.scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.scroll.bind("<Configure>", self._on_resize)

        self.grid_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.grid_frame.pack(fill="x")

        self.load_more_btn = ctk.CTkButton(
            self.scroll, text="Load more", fg_color=styles.SURFACE_RAISED,
            hover_color=styles.BORDER, command=self._load_next_page,
        )

    # ---------- data loading ----------

    def _load_lookup_data(self):
        self._show_status("Loading genres and languages…")

        def worker():
            try:
                genres = tmdb_api.get_genres()
                languages = tmdb_api.get_languages()
                languages.sort(key=lambda l: l.get("english_name", ""))
                self.after(0, lambda: self._on_lookup_loaded(genres, languages))
            except tmdb_api.TmdbError as exc:
                self.after(0, lambda message=str(exc): self._show_status(message, error=True))

        threading.Thread(target=worker, daemon=True).start()

    def _on_lookup_loaded(self, genres, languages):
        self.filter_bar = FilterBar(
            self.filter_bar_container, genres, languages,
            on_change=self._on_filters_changed, on_search=self._on_search,
        )
        self.filter_bar.pack(fill="x", padx=20, pady=4)
        self._fetch_movies(reset=True)

    def _on_filters_changed(self, filters: dict):
        self.filters = filters
        self.query = self.filter_bar.search_var.get().strip()
        self._fetch_movies(reset=True)

    def _on_search(self, query: str):
        self.query = query
        self._fetch_movies(reset=True)

    def _load_next_page(self):
        if self._loading or self.page >= self.total_pages:
            return
        self._fetch_movies(reset=False)

    def _fetch_movies(self, reset: bool):
        # Advance on the UI thread. Even a callback already queued by a previous
        # worker must check this number before touching the visible state.
        self._request_id += 1
        request_id = self._request_id
        self._loading = True
        if reset:
            self.page = self.total_pages = 1
            if self.results:
                self.results = []
                self._render_grid()
        self._show_status("Loading movies…")
        self.load_more_btn.pack_forget()

        page = 1 if reset else self.page + 1
        query, filters = self.query, dict(self.filters)

        def worker():
            try:
                data = tmdb_api.discover_movies(
                    query=query,
                    year=filters.get("year", ""),
                    genre_id=filters.get("genre_id", ""),
                    language=filters.get("language", ""),
                    sort_by=filters.get("sort_by", "popularity.desc"),
                    page=page,
                )
                self.after(0, self._finish_request, request_id, page, data, None)
            except tmdb_api.TmdbError as exc:
                self.after(0, self._finish_request, request_id, page, None, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_request(self, request_id: int, page: int, data: dict | None, error: str | None):
        if request_id != self._request_id:
            return
        self._loading = False
        if error is not None:
            self._show_status(error, error=True)
            if page > 1:
                self.load_more_btn.pack(pady=16)
            return

        # Commit the page only on success, so retries request the same page.
        self.page = page
        self._on_movies_loaded(data, reset=page == 1)

    def _on_movies_loaded(self, data: dict, reset: bool):
        new_results = data.get("results", [])
        self.total_pages = data.get("total_pages", 1)

        if reset:
            self.results = new_results
        else:
            self.results.extend(new_results)

        if not self.results:
            self._show_status("No titles match these filters. Try widening your search.")
        else:
            count = data.get("total_results", len(self.results))
            self._show_status(f"{count:,} titles found")

        self._render_grid()

        if self.page < self.total_pages:
            self.load_more_btn.pack(pady=16)
        else:
            self.load_more_btn.pack_forget()

    # ---------- rendering ----------

    def _render_grid(self):
        for card in self.cards:
            card.destroy()
        self.cards = []

        cols = max(1, self._column_count)
        for i, movie in enumerate(self.results):
            card = MovieCard(self.grid_frame, movie, on_open=self._open_movie)
            row, col = divmod(i, cols)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="n")
            self.cards.append(card)

        for c in range(cols):
            self.grid_frame.grid_columnconfigure(c, weight=1)

    def _on_resize(self, event):
        gap = 12
        new_cols = max(1, event.width // (styles.POSTER_W + gap))
        if new_cols != self._column_count:
            self._column_count = new_cols
            if self.results:
                self._render_grid()

    def _open_movie(self, movie_id: int):
        MovieDetailWindow(self, movie_id, on_select_movie=self._open_movie)

    def _show_status(self, text: str, error: bool = False):
        self.status_label.configure(
            text=text, text_color=styles.ACCENT if error else styles.TEXT_MUTED
        )
