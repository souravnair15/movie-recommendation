"""A single poster card in the browse grid."""
from __future__ import annotations

import customtkinter as ctk
from PIL import Image

from app import image_cache, tmdb_api
from app.ui import styles


class MovieCard(ctk.CTkFrame):
    def __init__(self, master, movie: dict, on_open):
        super().__init__(
            master,
            width=styles.POSTER_W,
            height=styles.POSTER_H + 46,
            corner_radius=8,
            fg_color=styles.SURFACE,
        )
        self.movie = movie
        self.on_open = on_open
        self.grid_propagate(False)

        self.poster_label = ctk.CTkLabel(
            self,
            text="",
            width=styles.POSTER_W,
            height=styles.POSTER_H,
            fg_color=styles.SURFACE_RAISED,
            corner_radius=8,
        )
        self.poster_label.pack(fill="x")

        year = (movie.get("release_date") or "")[:4] or "TBA"
        rating = movie.get("vote_average") or 0

        title = movie.get("title", "")
        if len(title) > 28:
            title = title[:26] + "…"

        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=styles.FONT_SMALL,
            text_color=styles.TEXT,
            anchor="w",
            justify="left",
        )
        self.title_label.pack(fill="x", padx=4, pady=(6, 0))

        self.meta_label = ctk.CTkLabel(
            self,
            text=f"{year}   ★ {rating:.1f}",
            font=("Arial", 10),
            text_color=styles.GOLD if rating else styles.TEXT_MUTED,
            anchor="w",
        )
        self.meta_label.pack(fill="x", padx=4, pady=(0, 4))

        for widget in (self, self.poster_label, self.title_label, self.meta_label):
            widget.bind("<Button-1>", self._open)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

        self._load_poster()

    def _open(self, _event=None):
        self.on_open(self.movie["id"])

    def _on_enter(self, _event=None):
        self.configure(fg_color=styles.SURFACE_RAISED)

    def _on_leave(self, _event=None):
        self.configure(fg_color=styles.SURFACE)

    def _load_poster(self):
        url = tmdb_api.poster_url(self.movie.get("poster_path"))

        def on_loaded(image: Image.Image | None):
            self.after(0, lambda: self._apply_poster(image))

        image_cache.load_async(url, on_loaded)

    def _apply_poster(self, image: Image.Image | None):
        if not self.winfo_exists():
            return
        if image is None:
            self.poster_label.configure(text="No\nImage", font=styles.FONT_SMALL)
            return
        resized = image.resize((styles.POSTER_W, styles.POSTER_H))
        ctk_image = ctk.CTkImage(light_image=resized, dark_image=resized,
                                  size=(styles.POSTER_W, styles.POSTER_H))
        self.poster_label.configure(image=ctk_image, text="")
        self.poster_label.image = ctk_image  # keep a reference
