"""Exercise the TMDB client without a real key or network access."""
import traceback
import unittest
from unittest.mock import patch

import requests

from app import tmdb_api as api


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.key = "offline-test-only"
        key_patch = patch.object(api, "TMDB_API_KEY", self.key)
        key_patch.start()
        self.addCleanup(key_patch.stop)
        session_patch = patch.object(api, "_session")
        self.session = session_patch.start()
        self.addCleanup(session_patch.stop)
        self.response = self.session.get.return_value
        self.response.ok = True
        self.response.json.return_value = {"results": []}

    def test_missing_key_makes_no_request(self):
        with patch.object(api, "TMDB_API_KEY", ""):
            with self.assertRaisesRegex(api.TmdbError, "Missing"):
                api.get_popular()
        self.session.get.assert_not_called()

    def test_title_search(self):
        result = api.discover_movies(query="Paper Planes", year="2020", page=2)
        self.assertEqual(result, {"results": []})
        self.session.get.assert_called_once_with(
            api.BASE_URL + "/search/movie",
            params={"query": "Paper Planes", "year": "2020", "page": 2, "api_key": self.key},
            timeout=20,
        )

    def test_discovery_uses_filters(self):
        api.discover_movies(genre_id="18", language="ml", year="2020", sort_by="vote_average.desc")
        args, kwargs = self.session.get.call_args
        self.assertTrue(args[0].endswith("/discover/movie"))
        params = kwargs["params"]
        self.assertEqual(params["primary_release_year"], "2020")
        self.assertEqual(params["with_genres"], "18")
        self.assertEqual(params["with_original_language"], "ml")
        self.assertEqual(params["sort_by"], "vote_average.desc")
        self.assertNotIn("query", params)

    def test_details_request_includes_related_data(self):
        api.get_movie_details(42)
        args, kwargs = self.session.get.call_args
        self.assertTrue(args[0].endswith("/movie/42"))
        self.assertEqual(kwargs["params"]["append_to_response"], "credits,videos,recommendations")

    def test_network_error_hides_key_in_message_and_traceback(self):
        self.session.get.side_effect = requests.ConnectionError("url?api_key=" + self.key)
        try:
            api.get_popular()
        except api.TmdbError as exc:
            self.assertNotIn(self.key, str(exc))
            self.assertNotIn(self.key, traceback.format_exc())
        else:
            self.fail("Expected a network failure")

    def test_server_text_never_reaches_the_user(self):
        self.response.ok = False
        self.response.status_code = 401
        self.response.json.return_value = {"status_message": self.key}
        with self.assertRaisesRegex(api.TmdbError, "401") as caught:
            api.get_popular()
        self.assertNotIn(self.key, str(caught.exception))

    def test_bad_json_becomes_a_safe_error(self):
        self.response.json.side_effect = ValueError(self.key)
        with self.assertRaisesRegex(api.TmdbError, "unreadable") as caught:
            api.get_popular()
        self.assertNotIn(self.key, str(caught.exception))

    def test_missing_artwork(self):
        self.assertIsNone(api.poster_url(None))
        self.assertIsNone(api.backdrop_url(""))
        self.assertEqual(api.poster_url("/art.jpg"), api.IMAGE_BASE + "/w342/art.jpg")


if __name__ == "__main__":
    unittest.main()
