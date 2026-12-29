# REEL

A Python desktop app for finding a film to watch. Explore a grid of posters, search for a title, then open a film to see its cast, runtime, trailer and related recommendations.

**Python 3.10+** · **CustomTkinter** · **TMDB API** · **Pillow**

## Run locally

You’ll need Python with Tk support, an internet connection and your own [TMDB API key](https://www.themoviedb.org/settings/api). The app expects a v3 API key.

```bash
git clone https://github.com/souravnair15/movie-recommendation.git
cd movie-recommendation
python -m venv .venv
```

Activate the environment in your terminal.

| Terminal | Command |
| --- | --- |
| Windows PowerShell | ` .\.venv\Scripts\Activate.ps1 ` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| macOS or Linux | `source .venv/bin/activate` |

Install the dependencies.

```bash
python -m pip install -r requirements.txt
```

If your system uses `python3` or the Windows `py` launcher, use that command to create the virtual environment.

Set `TMDB_API_KEY` as an environment variable before starting the app. You can also use a local `.env` file next to `main.py` if that file is untracked and ignored by Git. Use the format below and replace the example value only on your machine.

```dotenv
TMDB_API_KEY=your_tmdb_api_key_here
```

```bash
python main.py
```

## Try it

1. **Browse** with an empty search field. Choose a genre, original language and year. Sort the results by popularity, rating, release date or revenue.
2. **Search** for a film by title. This mode uses the title and optional year. To return to browsing, empty the search field and press Enter.
3. **Open a poster** to read the synopsis and cast. Follow a recommendation or open a trailer in your browser when one is available.
4. **Resize the window** to see the grid reflow. Choose **Load more** to fetch the next page.

## How it works

| Component | Responsibility |
| --- | --- |
| [Window and grid](app/ui/app_window.py) | Loads lookup data, coordinates background requests and renders pages of results. |
| [TMDB client](app/tmdb_api.py) | Selects the search or discovery endpoint, retries eligible requests and fetches details with credits, videos and recommendations. |
| [Image cache](app/image_cache.py) | Downloads artwork in background threads and caches images in memory and in `~/.movie_recommender_cache`. |
| [Movie details](app/ui/movie_detail.py) | Displays cast, trailers and up to six related films. |
| [Configuration](app/config.py) | Loads the API key at startup from the environment or a local file. |

If the app reports a missing key, confirm that the variable is named `TMDB_API_KEY` and restart the app. If a poster is missing, try another title. Availability of artwork and trailers varies by film.

## Data source

This product uses the TMDB API but is not endorsed or certified by TMDB. Movie data and artwork are provided by [The Movie Database](https://www.themoviedb.org/).
