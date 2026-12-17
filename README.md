# REEL — Movie Recommendation Desktop App (Python)

A Netflix-style desktop app for browsing and searching movies. Built with
**CustomTkinter** and live data from **TMDB** (The Movie Database) — nothing
is hardcoded; every poster, title, rating, and detail is fetched from the
internet when the app runs.

## Features
- Search movies by title
- Filter by **year**, **genre**, **language**, and sort order (popularity,
  rating, newest, oldest, revenue)
- Responsive poster grid that reflows as you resize the window
- Click any poster for a detail popup: overview, cast, runtime, genres,
  trailer link (opens in your browser), and "More Like This" recommendations
- Dark, Netflix-inspired theme with hover highlighting and a star-rating
  badge per poster
- Images are cached on disk so repeat launches load faster

## Setup

1. **Install Python 3.10+** if you don't have it.

2. **Create a virtual environment and install dependencies:**
   ```bash
   cd movie-recommender-py
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Add your TMDB API key** (free — sign up at
   [themoviedb.org/settings/api](https://www.themoviedb.org/settings/api)):
   ```bash
   cp .env.example .env
   ```
   Then open `.env` and paste your key:
   ```
   TMDB_API_KEY=your_actual_key_here
   ```

4. **Run it:**
   ```bash
   python main.py
   ```

## Project structure
```
movie-recommender-py/
├── main.py                  # entry point
├── requirements.txt
├── .env.example
└── app/
    ├── config.py             # loads TMDB_API_KEY from .env
    ├── tmdb_api.py            # all TMDB HTTP calls
    ├── image_cache.py         # async image download + disk cache
    └── ui/
        ├── styles.py          # color/font tokens
        ├── filter_bar.py      # search box + year/genre/language/sort dropdowns
        ├── movie_card.py      # poster thumbnail widget
        ├── movie_detail.py    # popup window with full movie info
        └── app_window.py      # main window, grid layout, pagination
```

## Notes
- The app calls TMDB's `/discover/movie` endpoint when filters are active and
  `/search/movie` when you type a search query, so search and filters can be
  combined (e.g. search "war" + year 1998 + genre Drama).
- Image and lookup-data requests run on background threads so scrolling and
  clicking never freezes the UI.
- If you ever see "Missing TMDB API key" in the status bar, double check
  your `.env` file is in the same folder as `main.py` and the key has no
  extra quotes or spaces.
