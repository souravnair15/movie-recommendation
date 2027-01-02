"""Offline integration check with real CustomTkinter widgets and a display.

Run with 'python desktop_smoke.py' or 'xvfb-run -a python desktop_smoke.py'.
A fake catalogue replaces all TMDB calls. No API key is needed.
"""
from time import monotonic
from unittest.mock import patch

from app import config, tmdb_api
from app.ui.app_window import MovieApp


def catalogue(**filters):
    title = filters["query"] or "Default"
    return {"results": [{"id": 1, "title": title, "release_date": "2024-01-01"}],
            "total_pages": 1, "total_results": 1}


def run():
    deadline = monotonic() + 15
    with (patch.object(config, "has_valid_key", return_value=True),
          patch.object(tmdb_api, "get_genres", return_value=[]),
          patch.object(tmdb_api, "get_languages", return_value=[]),
          patch.object(tmdb_api, "discover_movies", side_effect=catalogue)):
        app = MovieApp()
        errors = []
        completed = []

        def fail(_kind, error, _traceback):
            errors.append(error)
            app.quit()

        def step(number=0):
            if monotonic() > deadline:
                raise AssertionError(f"No results at step {number}: {app.status_label.cget('text')}")
            if not app.cards or app._loading:
                app.after(40, step, number)
                return
            title = app.cards[0].title_label
            assert title.winfo_exists()
            assert title.cget("text") == ("Default", "Arrival", "Default")[number]
            if number == 0:
                app.filter_bar.search_var.set("Arrival")
                app.filter_bar.on_search(app.filter_bar.search_var.get())
            elif number == 1:
                app.filter_bar.clear()
            else:
                assert app.filter_bar.search_var.get() == ""
                assert app.query == ""
                completed.append(True)
                app.quit()
                return
            app.after(40, step, number + 1)

        app.report_callback_exception = fail
        app.after(40, step)
        try:
            app.mainloop()
        finally:
            app.destroy()
        if errors:
            raise errors[0]
        assert completed
    print("REEL window, search, results and filter reset passed.")


if __name__ == "__main__":
    run()
