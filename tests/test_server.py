"""Runs the real HTTP server on a free port against a temp data file."""
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

os.environ["PLATO_DATA"] = os.path.join(tempfile.mkdtemp(prefix="plato-srv-"), "plato.json")
for key in ("AIDEN_URL", "AIDEN_TOKEN", "ANTHROPIC_API_KEY"):   # empty beats the .env file (load_env never overrides)
    os.environ[key] = ""
import server  # noqa: E402
from tests.helpers import sample_doc  # noqa: E402


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server.EXPORTS_DIR = tempfile.mkdtemp(prefix="plato-exports-")
        cls.httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                raw = res.read()
                return res.status, (json.loads(raw) if res.headers.get_content_type() == "application/json" else raw)
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read() or b"{}")

    def test_healthz_has_version(self):
        status, body = self.call("GET", "/healthz")
        self.assertEqual(status, 200)
        self.assertRegex(body["version"], r"^v\d+\.\d+\.\d+ \([0-9a-f]{7}\)$")

    def test_pages_and_files(self):
        status, html = self.call("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"/js/aiden.js", html)
        self.assertEqual(self.call("GET", "/vendor/basemap/basemap.json")[0], 200)
        self.assertEqual(self.call("GET", "/../server.py")[0], 404)

    def test_shared_look_is_the_unchanged_advisor_copy(self):
        """D-009: web/css/aiden-bootstrap.css is never edited here; the app and shared pages load it."""
        with open(os.path.join(server.ROOT, "Advisor", "aiden-bootstrap.css"), encoding="utf-8") as fh:
            master = fh.read()
        with open(server.CSS_FILE, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), master)
        self.assertIn(b"/css/aiden-bootstrap.css", self.call("GET", "/")[1])
        self.assertEqual(self.call("GET", "/css/aiden-bootstrap.css")[0], 200)

    def test_data_round_trip_and_share(self):
        self.assertEqual(self.call("PUT", "/api/data", sample_doc())[0], 200)
        status, doc = self.call("GET", "/api/data")
        self.assertEqual(len(doc["places"]), 3)
        status, res = self.call("POST", "/api/share/ls_1")
        self.assertEqual(status, 200)
        status, page = self.call("GET", res["url"])
        self.assertEqual(status, 200)
        self.assertNotIn(b"Ask for the bar", page)
        self.assertEqual(self.call("POST", "/api/share/nope")[0], 404)

    def test_tile_has_counts_and_a_place(self):
        self.call("PUT", "/api/data", sample_doc())
        status, body = self.call("GET", "/api/tile")
        self.assertEqual((status, body["app"]), (200, "Plato"))
        self.assertEqual([(f["value"], f["label"]) for f in body["faces"]], [("2", "places to try"), ("3", "places saved")])
        self.assertIn(body["faces"][0]["detail"], ("Today: Leah & Louise", "Today: No Pin Diner"))
        self.assertNotIn("secret", json.dumps(body))

    def test_bad_requests(self):
        self.assertEqual(self.call("PUT", "/api/data", {"places": 3})[0], 400)
        self.assertEqual(self.call("GET", "/api/nothing")[0], 404)
        self.assertEqual(self.call("POST", "/api/geocode", {})[0], 400)
        self.assertEqual(self.call("POST", "/api/ask", {"question": "hi"})[0], 404, "no key = Ask Plato off")

    def test_aiden_status_without_settings(self):
        status, body = self.call("GET", "/api/aiden")
        self.assertEqual((status, body["configured"]), (200, False))
        status, body = self.call("POST", "/api/aiden/sync")
        self.assertFalse(body["result"]["configured"])


if __name__ == "__main__":
    unittest.main()
