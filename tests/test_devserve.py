import threading
import unittest
import urllib.error
import urllib.request
from functools import partial
from http.server import ThreadingHTTPServer

from githup import devserve
from tests.helpers import TempDirCase


class _Quiet(devserve.NoIndexHandler):
    def log_message(self, *args):
        pass


class DevServeTests(TempDirCase):
    """The local dev server marks every response as not for search engines."""

    def test_sends_x_robots_tag(self):
        (self.tmp / "index.html").write_text("<p>hi</p>", encoding="utf-8")
        handler = partial(_Quiet, directory=str(self.tmp))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as httpd:
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            try:
                port = httpd.server_address[1]
                for path in ("/", "/missing"):
                    try:
                        resp = urllib.request.urlopen(f"http://127.0.0.1:{port}{path}")
                    except urllib.error.HTTPError as e:
                        resp = e
                    self.assertEqual(resp.headers["X-Robots-Tag"], "noindex, nofollow", path)
            finally:
                httpd.shutdown()


if __name__ == "__main__":
    unittest.main()
