"""Toplevel popup with full movie details, opened when a card is clicked."""
from __future__ import annotations

import threading
import webbrowser

import customtkinter as ctk
from PIL import Image

from app import image_cache, tmdb_api
from app.ui import styles


class MovieDetailWindow(ctk.CTkToplevel):
    def __init__(self, master, movie_id: int, on_select_movie):
        super().__init__(master)
        self.on_select_movie = on_select_movie
        self.title("Movie details")
        self.geometry("640x720")
        self.configure(fg_color=styles.BG)
        self.minsize(480, 500)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=styles.BG)
        self.scroll.pack(fill="both", expand=True, padx=0, pady=0)

        self.status_label = ctk.CTkLabel(self.scroll, text="Loading…", font=styles.FONT_BODY)
        self.status_label.pack(pady=40)

        threading.Thread(target=self._fetch, args=(movie_id,), daemon=True).start()

    def _fetch(self, movie_id: int):
        try:
            data = tmdb_api.get_movie_details(movie_id)
            self.after(0, lambda: self._render(data))
        except tmdb_api.TmdbError as exc:
            self.after(0, self._show_error, str(exc))

    def _show_error(self, message: str):
        if self.winfo_exists():
            self.status_label.configure(text=message)

    def _render(self, movie: dict):
        if not self.winfo_exists():
            return
        self.status_label.destroy()

        self.title(movie.get("title", "Movie details"))

        backdrop_url = tmdb_api.backdrop_url(movie.get("backdrop_path"))
        backdrop_label = ctk.CTkLabel(self.scroll, text="", fg_color=styles.SURFACE)
        backdrop_label.pack(fill="x")

        def on_image(img: Image.Image | None):
            if img is None or not backdrop_label.winfo_exists():
                return
            w = 600
            h = int(w * img.height / img.width)
            resized = img.resize((w, h))
            ctk_img = ctk.CTkImage(light_image=resized, dark_image=resized, size=(w, h))
            self.after(0, lambda: (backdrop_label.configure(image=ctk_img), setattr(backdrop_label, "image", ctk_img)))

        image_cache.load_async(backdrop_url, on_image)

        body = ctk.CTkFrame(self.scroll, fg_color="transparent")
        body.pack(fill="x", padx=20, pady=16)

        ctk.CTkLabel(
            body, text=movie.get("title", ""), font=("Arial", 22, "bold"),
            text_color=styles.TEXT, anchor="w", justify="left", wraplength=560,
        ).pack(fill="x")

        year = (movie.get("release_date") or "")[:4] or "TBA"
        runtime = movie.get("runtime")
        rating = movie.get("vote_average") or 0
        lang = (movie.get("original_language") or "").upper()
        meta_text = f"★ {rating:.1f}   {year}" + (f"   {runtime} min" if runtime else "") + f"   {lang}"
        ctk.CTkLabel(
            body, text=meta_text, font=styles.FONT_SMALL, text_color=styles.GOLD, anchor="w",
        ).pack(fill="x", pady=(4, 8))

        genres = ", ".join(g["name"] for g in movie.get("genres", []))
        if genres:
            ctk.CTkLabel(
                body, text=genres, font=styles.FONT_SMALL, text_color=styles.TEXT_MUTED, anchor="w",
            ).pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            body, text=movie.get("overview") or "No overview available.",
            font=styles.FONT_BODY, text_color=styles.TEXT, anchor="w",
            justify="left", wraplength=560,
        ).pack(fill="x", pady=(0, 14))

        cast = movie.get("credits", {}).get("cast", [])[:6]
        if cast:
            cast_names = ", ".join(c["name"] for c in cast)
            ctk.CTkLabel(body, text="Cast", font=styles.FONT_HEADING, text_color=styles.TEXT, anchor="w").pack(fill="x")
            ctk.CTkLabel(
                body, text=cast_names, font=styles.FONT_SMALL, text_color=styles.TEXT_MUTED,
                anchor="w", justify="left", wraplength=560,
            ).pack(fill="x", pady=(2, 14))

        trailer = next(
            (v for v in movie.get("videos", {}).get("results", [])
             if v.get("site") == "YouTube" and v.get("type") in ("Trailer", "Teaser")),
            None,
        )
        if trailer:
            url = f"https://www.youtube.com/watch?v={trailer['key']}"
            ctk.CTkButton(
                body, text="▶  Watch Trailer", fg_color=styles.ACCENT, hover_color=styles.ACCENT_HOVER,
                command=lambda: webbrowser.open(url),
            ).pack(anchor="w", pady=(0, 16))

        recs = movie.get("recommendations", {}).get("results", [])[:6]
        if recs:
            ctk.CTkLabel(
                self.scroll, text="More Like This", font=styles.FONT_HEADING,
                text_color=styles.TEXT, anchor="w",
            ).pack(fill="x", padx=20, pady=(0, 8))

            recs_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
            recs_frame.pack(fill="x", padx=20, pady=(0, 24))

            for rec in recs:
                btn = ctk.CTkButton(
                    recs_frame, text=rec.get("title", "")[:18], width=120, height=32,
                    fg_color=styles.SURFACE, hover_color=styles.SURFACE_RAISED,
                    text_color=styles.TEXT, font=styles.FONT_SMALL,
                    command=lambda rid=rec["id"]: self.on_select_movie(rid),
                )
                btn.pack(side="left", padx=4, pady=4)
