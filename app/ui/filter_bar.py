"""Top filter/search bar: text search + year, genre, language, sort
dropdowns. Calls `on_change()` any time a control changes."""
from __future__ import annotations

import datetime

import customtkinter as ctk

from app.ui import styles

CURRENT_YEAR = datetime.date.today().year
YEARS = ["All Years"] + [str(y) for y in range(CURRENT_YEAR, 1919, -1)]

SORT_OPTIONS = {
    "Most Popular": "popularity.desc",
    "Top Rated": "vote_average.desc",
    "Newest": "primary_release_date.desc",
    "Oldest": "primary_release_date.asc",
    "Highest Grossing": "revenue.desc",
}


class FilterBar(ctk.CTkFrame):
    def __init__(self, master, genres: list[dict], languages: list[dict], on_change, on_search):
        super().__init__(master, fg_color="transparent")
        self.on_change = on_change
        self.on_search = on_search

        self.genre_lookup = {"All Genres": ""}
        self.genre_lookup.update({g["name"]: str(g["id"]) for g in genres})

        self.language_lookup = {"All Languages": ""}
        self.language_lookup.update(
            {l["english_name"]: l["iso_639_1"] for l in languages if l.get("english_name")}
        )

        # --- search box ---
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(side="left", padx=(0, 16), pady=8)

        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Search titles…",
            width=240,
            fg_color=styles.SURFACE,
            border_color=styles.BORDER,
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<Return>", lambda e: self.on_search(self.search_var.get().strip()))

        ctk.CTkButton(
            search_frame,
            text="Search",
            width=70,
            fg_color=styles.ACCENT,
            hover_color=styles.ACCENT_HOVER,
            command=lambda: self.on_search(self.search_var.get().strip()),
        ).pack(side="left", padx=(8, 0))

        # --- filter dropdowns ---
        filters_frame = ctk.CTkFrame(self, fg_color="transparent")
        filters_frame.pack(side="left", pady=8)

        self.genre_menu = self._make_dropdown(filters_frame, list(self.genre_lookup.keys()))
        self.year_menu = self._make_dropdown(filters_frame, YEARS)
        self.language_menu = self._make_dropdown(filters_frame, list(self.language_lookup.keys()))
        self.sort_menu = self._make_dropdown(filters_frame, list(SORT_OPTIONS.keys()))
        self.sort_menu.set("Most Popular")

        ctk.CTkButton(
            filters_frame,
            text="Clear",
            width=70,
            fg_color="transparent",
            border_width=1,
            border_color=styles.BORDER,
            hover_color=styles.SURFACE_RAISED,
            command=self.clear,
        ).pack(side="left", padx=(8, 0))

    def _make_dropdown(self, parent, values):
        menu = ctk.CTkOptionMenu(
            parent,
            values=values,
            width=140,
            fg_color=styles.SURFACE,
            button_color=styles.SURFACE_RAISED,
            button_hover_color=styles.BORDER,
            dropdown_fg_color=styles.SURFACE,
            command=lambda _v: self.on_change(self.get_filters()),
        )
        menu.set(values[0])
        menu.pack(side="left", padx=(0, 8))
        return menu

    def get_filters(self) -> dict:
        year = self.year_menu.get()
        return {
            "genre_id": self.genre_lookup.get(self.genre_menu.get(), ""),
            "year": "" if year == "All Years" else year,
            "language": self.language_lookup.get(self.language_menu.get(), ""),
            "sort_by": SORT_OPTIONS.get(self.sort_menu.get(), "popularity.desc"),
        }

    def clear(self):
        self.genre_menu.set("All Genres")
        self.year_menu.set("All Years")
        self.language_menu.set("All Languages")
        self.sort_menu.set("Most Popular")
        self.search_var.set("")
        self.on_change(self.get_filters())
