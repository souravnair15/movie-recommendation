<img src="./reel.jpg" width="100%" alt="REEL — Movie discovery for desktop">

**REEL** is a Python desktop app for finding a film to watch. Browse by language, genre and year, or search for a title. Open a poster to see the cast, watch a trailer or follow a recommendation.

[Try the browser preview](https://portfolio-2e1c.vercel.app/#reel) &nbsp; · &nbsp; [Run locally](#run-locally) &nbsp; · &nbsp; [Try it](#try-it) &nbsp; · &nbsp; [Explore the code](#explore-the-code)

The browser preview matches genres in a sample catalogue. The desktop app uses TMDB for live search, film details and recommendations.

## Run locally

You’ll need **Python 3.10 or later** with Tk support, an internet connection and your own [TMDB v3 API key](https://www.themoviedb.org/settings/api).

```bash
git clone https://github.com/souravnair15/movie-recommendation.git
cd movie-recommendation
python -m venv .venv
```

If your system uses `python3` or the Windows `py` launcher, use that command to create the environment. Then activate it and copy the sample configuration. Skip the copy step if you already have a local `.env` file.

| Terminal | Activate | Create local configuration |
| --- | --- | --- |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` | `Copy-Item .env.example .env` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` | `copy .env.example .env` |
| macOS or Linux | `source .venv/bin/activate` | `cp .env.example .env` |

Open `.env` beside `main.py` and replace the placeholder for `TMDB_API_KEY` with your own key. Keep the real value local. You can also set the environment variable directly and skip the file.

```bash
python -m pip install -r requirements.txt
python main.py
```

## Try it

1. **Browse** with an empty search field. Pick an original language, genre and year, then sort by rating, popularity, release date or revenue.
2. **Search** by title and optionally narrow the results by year. To return to browsing, empty the search field and press Enter.
3. **Open a poster** to see details, up to six related films and a trailer link when available. Trailers open in your browser.
4. **Resize the window** to see the grid adjust. Choose **Load more** for the next page.

## How REEL loads a film

```mermaid
flowchart TD
    A[Search or browse] --> B[Background request]
    B --> C[TMDB API]
    C --> D[Results grid]
    D --> E{Poster cached?}
    E -->|Yes| F[Read from memory or disk]
    E -->|No| G[Download and cache]
    F --> H[Update on the UI thread]
    G --> H
```

## When searches overlap

Imagine searching for *Arrival* and then *Inception*. If *Arrival* returns last, the app should still display *Inception*. Each request gets an increasing number. The UI checks that number before applying either results or an error. Old requests can finish in the background without overwriting the current search.

The page number advances only after a successful response. If loading page two fails, **Load more** retries page two. Changing a filter uses the current search field, so clearing it restores discovery.

## Run the tests

After installing the dependencies, run `python -m unittest -v`. The tests replace the HTTP session with a mock. They check search filters, details, missing artwork and safe error handling without using a real key or connecting to TMDB.

The [UI tests](test_ui_requests.py) run the request handlers with a simulated event queue. They finish searches in reverse order, retry failed pages and delay error callbacks until the exception handler has exited. The tests run without a display. To check the desktop interface manually, search for a title, clear the filters, then try loading another page.

## Explore the code

| Question | Where to look |
| --- | --- |
| How does the app choose between searching and browsing? | [TMDB client](app/tmdb_api.py) routes requests to the title search or discovery endpoint. |
| What happens when a poster appears twice? | [Image cache](app/image_cache.py) checks memory, then disk, before downloading. Files persist in `~/.movie_recommender_cache`. |
| How does the interface stay responsive? | [App window](app/ui/app_window.py) runs requests in background threads and schedules display updates on the UI thread. |
| How are details and recommendations loaded? | [Movie details](app/ui/movie_detail.py) displays the film, credits, videos and recommendations from one combined API response. |
| Where is the key loaded? | [Configuration](app/config.py) reads the environment and local configuration at startup. |

If the app reports a missing key, confirm the variable name and restart the app. Artwork and trailers vary by title.

## Data source

This product uses the TMDB API but is not endorsed or certified by TMDB. [The Movie Database](https://www.themoviedb.org/) provides the film data and artwork.

[More projects by Sourav Sudhakar](https://github.com/souravnair15)
