import os
import tempfile
import unittest

from plato import share
from plato.store import normalize
from tests.helpers import sample_doc


class ShareTest(unittest.TestCase):
    def setUp(self):
        self.doc = normalize(sample_doc())
        self.lst = self.doc["lists"][0]

    def test_private_notes_never_shared(self):
        payload = share.public_payload(self.doc, self.lst)
        names = [p["name"] for p in payload["places"]]
        self.assertEqual(names, ["Leah & Louise", "Optimist Hall"], "newest first")
        html = share.render(self.doc, self.lst)
        for secret in ("Ask for the bar", "secret", "notes_private"):
            self.assertNotIn(secret, html)
        self.assertIn("Book ahead", html)

    def test_script_cannot_be_closed(self):
        self.doc["places"][0]["name"] = "</script><script>alert(1)</script>"
        self.assertNotIn("</script><script>alert(1)", share.render(self.doc, self.lst))

    def test_slugs_are_unique(self):
        self.assertEqual(share.slugify("Best Coffee in Philly!"), "best-coffee-in-philly")
        self.assertNotEqual(share.unique_slug(self.doc, "Want to go"), "want-to-go")

    def test_export_writes_file(self):
        folder = tempfile.mkdtemp()
        path = share.export(self.doc, self.lst, folder, os.path.join(folder, "missing.css"))
        self.assertTrue(os.path.isfile(path))

    def test_export_loads_nothing_from_the_internet(self):
        """OpenStreetMap's tile policy needs a Referer, which a file on disk cannot send."""
        html = share.render(self.doc, self.lst, css_text="")
        self.assertNotRegex(html, r"<script[^>]+src=|<link[^>]+href=")
        self.assertIn("window.PLATO_BASEMAP = {", html)
        self.assertNotIn("Bridesburg", html, "neighborhoods are not passed on")
        self.assertNotIn("PLATO_BASEMAP = {", share.render(self.doc, self.lst), "live page keeps normal tiles")


if __name__ == "__main__":
    unittest.main()
