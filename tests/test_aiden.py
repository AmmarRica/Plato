import io
import json
import os
import unittest
import urllib.error
from unittest import mock

from plato import aiden
from tests.helpers import sample_doc, temp_store

ENV = {"AIDEN_URL": "http://aiden.test:8765/", "AIDEN_TOKEN": "tok-123"}


class FakeAiden:
    """Stands in for urllib.request.urlopen and remembers every call."""

    def __init__(self, sent=(), fail=None):
        self.sent, self.fail, self.calls, self.next_key = list(sent), fail, [], 100

    def __call__(self, req, timeout=None):
        body = json.loads(req.data.decode()) if req.data else None
        self.calls.append((req.get_method(), req.full_url, body, req.get_header("Authorization")))
        if self.fail:
            raise self.fail
        if req.get_method() == "GET":
            out = {"stories": self.sent}
        else:
            self.next_key += 1
            story = {"key": f"AID-{self.next_key}", "title": body["title"], "description": body["notes"]}
            self.sent.append(story)
            out = {"story": story}
        return io.BytesIO(json.dumps(out).encode())


@mock.patch.dict(os.environ, ENV)
class AidenTest(unittest.TestCase):
    def setUp(self):
        self.store = temp_store(sample_doc())

    def test_sends_each_want_to_try_once(self):
        fake = FakeAiden()
        result = aiden.sync(self.store, opener=fake)
        self.assertEqual((result["ok"], result["sent"]), (True, 2))
        posts = [c for c in fake.calls if c[0] == "POST"]
        self.assertEqual([c[2]["title"] for c in posts], ["Try Leah & Louise", "Try No Pin Diner"])
        self.assertTrue(all(c[1] == "http://aiden.test:8765/api/v1/me/stories" for c in posts))
        self.assertEqual(posts[0][3], "Bearer tok-123")
        self.assertEqual(self.store.doc["aiden_sent"]["pl_a1"]["key"], "AID-101")
        fake.calls.clear()
        again = aiden.sync(self.store, opener=fake)
        self.assertEqual((again["sent"], fake.calls), (0, []), "nothing new = no calls to Aiden")

    def test_skips_places_aiden_already_has(self):
        fake = FakeAiden(sent=[{"key": "AID-7", "description": "... plato:pl_a1_"}])
        result = aiden.sync(self.store, opener=fake)
        self.assertEqual((result["sent"], result["matched"]), (1, 1))
        self.assertEqual(self.store.doc["aiden_sent"]["pl_a1"]["key"], "AID-7")

    def test_story_has_place_details(self):
        story = aiden.story_for(self.store.snapshot(), self.store.doc["places"][0])
        for text in ("301 Camp Rd", "https://maps.google.com/?cid=1", "$$$", "southern", "Want to go",
                     "catfish", "Book ahead", "plato:pl_a1"):
            self.assertIn(text, story["notes"])
        no_pin = aiden.story_for(self.store.snapshot(), self.store.doc["places"][2])
        self.assertIn("query=No%20Pin%20Diner", no_pin["notes"])

    def test_aiden_down_is_quiet(self):
        fake = FakeAiden(fail=urllib.error.URLError("connection refused"))
        result = aiden.sync(self.store, opener=fake)
        self.assertFalse(result["ok"])
        self.assertIn("could not be reached", result["error"])
        self.assertEqual(self.store.doc["aiden_sent"], {})
        self.assertEqual(aiden.status(self.store.snapshot())["pending"], 2)

    def test_refused_token(self):
        err = urllib.error.HTTPError("http://aiden.test", 403, "Forbidden", {}, io.BytesIO(b'{"error": "read-only token"}'))
        result = aiden.sync(self.store, opener=FakeAiden(fail=err))
        self.assertEqual(result["error"], "Aiden said 403: read-only token")

    def test_not_configured(self):
        with mock.patch.dict(os.environ, {"AIDEN_TOKEN": ""}):
            result = aiden.sync(self.store, opener=FakeAiden())
            self.assertFalse(result["configured"])
            self.assertIsNone(aiden.start_background(self.store))


if __name__ == "__main__":
    unittest.main()
