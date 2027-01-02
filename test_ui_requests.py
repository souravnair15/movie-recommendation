"""Deterministic worker/UI tests. No windows, external requests or sleeps."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app import tmdb_api

# Only the widget base classes and appearance hook run at import time.
widgets = SimpleNamespace(CTk=object, CTkFrame=object, CTkToplevel=object,
                          set_appearance_mode=lambda _: None)
with patch.dict(sys.modules, {"customtkinter": widgets}):
    from app.ui.app_window import MovieApp
    from app.ui.movie_detail import MovieDetailWindow


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.callbacks = []
        self.workers = []
        self.app = MovieApp.__new__(MovieApp)
        self.app.after = self.after
        self.app._show_status = Mock()
        self.app._render_grid = Mock()
        self.app.load_more_btn = Mock()
        self.app.filters = {}
        self.app.query = ""
        self.app.page = self.app.total_pages = 1
        self.app.results = []
        self.app._request_id = 0
        self.app._loading = False
        self.app.filter_bar = Mock()
        self.app.filter_bar.search_var.get.return_value = ""

        def thread(*, target, daemon):
            return SimpleNamespace(start=lambda: self.workers.append(target))

        threads = patch("threading.Thread", side_effect=thread)
        threads.start()
        self.addCleanup(threads.stop)
        client = patch.object(tmdb_api, "discover_movies")
        self.search = client.start()
        self.addCleanup(client.stop)
        self.search.side_effect = lambda **kw: {
            "results": [kw["query"] + str(kw["page"])], "total_pages": 3
        }

    def after(self, delay, callback, *args):
        self.callbacks.append(lambda: callback(*args))

    def complete(self, index=0):
        self.workers.pop(index)()
        self.callbacks.pop(0)()

    def test_latest_search_wins_when_replies_arrive_backwards(self):
        self.app._on_search("Arrival")
        self.app._on_search("Inception")
        self.complete(1)
        self.complete()
        self.assertEqual(self.app.results, ["Inception1"])

    def test_already_queued_reply_is_ignored_if_filters_change(self):
        self.app._on_search("Arrival")
        self.workers.pop()()
        self.app._on_filters_changed({"language": "ml"})
        self.callbacks.pop()()
        self.assertEqual(self.app.results, [])
        self.assertTrue(self.app._loading)
        self.complete()
        self.assertEqual(self.search.call_args.kwargs["language"], "ml")
        self.assertEqual(self.search.call_args.kwargs["query"], "")

    def test_old_error_cannot_replace_new_results(self):
        self.app._on_search("old")
        self.app._on_search("new")
        self.complete(1)
        self.app._show_status.reset_mock()
        self.search.side_effect = tmdb_api.TmdbError("old failure")
        self.complete()
        self.app._show_status.assert_not_called()
        self.assertEqual(self.app.results, ["new1"])

    def test_failed_next_page_can_be_retried_without_skipping(self):
        self.app._on_search("A")
        self.complete()
        self.app._load_next_page()
        self.app._load_next_page()
        self.assertEqual(len(self.workers), 1)
        self.search.side_effect = tmdb_api.TmdbError("offline")
        self.complete()
        self.assertEqual(self.app.page, 1)
        self.assertEqual(self.app.results, ["A1"])
        self.app.load_more_btn.pack.assert_called()
        self.app._show_status.assert_called_with("offline", error=True)
        self.search.side_effect = None
        self.search.return_value = {"results": ["A2"], "total_pages": 2}
        self.app._load_next_page()
        self.complete()
        self.assertEqual(self.search.call_args.kwargs["page"], 2)
        self.assertEqual(self.app.results, ["A1", "A2"])
        self.app._load_next_page()
        self.assertFalse(self.workers)

    def test_old_page_cannot_append_to_a_new_search(self):
        self.app._on_search("A")
        self.complete()
        self.app._load_next_page()
        self.app._on_search("B")
        self.complete(1)
        self.complete()
        self.assertEqual(self.app.page, 1)
        self.assertEqual(self.app.results, ["B1"])

    def test_current_search_error_reaches_ui_after_handler_exits(self):
        self.search.side_effect = tmdb_api.TmdbError("try later")
        self.app._on_search("A")
        self.complete()
        self.app._show_status.assert_called_with("try later", error=True)
        self.assertFalse(self.app._loading)

    def test_lookup_error_is_safe_to_display_later(self):
        with patch.object(tmdb_api, "get_genres", side_effect=tmdb_api.TmdbError("lookup failed")):
            self.app._load_lookup_data()
            self.complete()
        self.app._show_status.assert_called_with("lookup failed", error=True)

    def test_detail_error_is_safe_to_display_later(self):
        window = MovieDetailWindow.__new__(MovieDetailWindow)
        window.after = self.after
        window.status_label = Mock()
        window.winfo_exists = lambda: True
        with patch.object(tmdb_api, "get_movie_details", side_effect=tmdb_api.TmdbError("unavailable")):
            window._fetch(11)
        self.callbacks.pop()()
        window.status_label.configure.assert_called_with(text="unavailable")


if __name__ == "__main__":
    unittest.main()
