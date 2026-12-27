import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import get_spotify_token as helper


class SetupTests(unittest.TestCase):
    def test_callback(self):
        url = helper.REDIRECT_URI
        self.assertEqual(helper.callback_code(url + "?code=a%2Bb&state=s", "s"), "a+b")
        for bad in ["?code=x", "?state=s", "?state=s&code=", "?state=s&code=+",
                    "?state=s&error=denied&code=x", "?state=s&code=x&code=y",
                    "?state=s&state=s&code=x", "?state=t&code=x", "?state=s&code=x#extra"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                helper.callback_code(url + bad, "s")
        for bad in [url + "/", url.replace("8888", "8000"), url.replace("127.0.0.1", "localhost")]:
            with self.assertRaises(ValueError):
                helper.callback_code(bad + "?code=x&state=s", "s")

    def test_exchange(self):
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b'{"refresh_token":"sample"}')) as send:
            self.assertEqual(helper.exchange("id", "secret", "a+b"), "sample")
        request = send.call_args.args[0]
        self.assertEqual(request.full_url, "https://accounts.spotify.com/api/token")
        self.assertEqual(send.call_args.kwargs["timeout"], 20)
        self.assertEqual(parse_qs(request.data.decode()), {
            "code": ["a+b"], "redirect_uri": [helper.REDIRECT_URI], "grant_type": ["authorization_code"]})

    def test_bad_response(self):
        for body in [b'{}', b'[]', b'{"refresh_token":false}', b'{"refresh_token":" "}']:
            with patch("urllib.request.urlopen", return_value=io.BytesIO(body)), self.assertRaises(ValueError):
                helper.exchange("id", "secret", "code")

    def test_header(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "secrets.h"
            with self.assertRaises(ValueError):
                helper.write_header(path, "id", "bad\nvalue", "token")
            helper.write_header(path, "id", 'a"b', "token")
            with self.assertRaises(FileExistsError):
                helper.write_header(path, "new", "secret", "other")
            self.assertIn(r'#define CLIENT_SECRET "a\"b"', path.read_text())

    def test_setup(self):
        for state in ["match", "wrong"]:
            callback = helper.REDIRECT_URI + "?code=hidden-code&state=" + state
            output = io.StringIO()
            with tempfile.TemporaryDirectory() as folder, redirect_stdout(output), (
                patch.object(helper, "HEADER", Path(folder) / "secrets.h")
            ), patch("builtins.input", return_value="id"), patch(
                "getpass.getpass", side_effect=["hidden-secret", callback]
            ), patch("secrets.token_urlsafe", return_value="match"), patch(
                "webbrowser.open", return_value=True
            ) as browser, patch.object(helper, "exchange", return_value="hidden-token") as exchange:
                self.assertEqual(helper.main(), int(state != "match"))
                query = parse_qs(urlsplit(browser.call_args.args[0]).query)
                self.assertEqual(query["state"], ["match"])
                self.assertEqual(query["redirect_uri"], [helper.REDIRECT_URI])
                self.assertNotIn("hidden-", output.getvalue())
                if state == "match":
                    self.assertIn("hidden-token", helper.HEADER.read_text())
                else:
                    exchange.assert_not_called()
                    self.assertFalse(helper.HEADER.exists())
