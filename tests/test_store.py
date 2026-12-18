import json
import unittest

from plato.store import normalize, norm_tag
from tests.helpers import sample_doc, temp_store


class StoreTest(unittest.TestCase):
    def test_normalize_tags_and_orphans(self):
        doc = normalize(sample_doc())
        self.assertEqual(doc["places"][0]["tags"], ["southern"], "tags are lowercase and unique")
        self.assertIn("food hall", [t["name"] for t in doc["tags"]], "tags are created on first use")
        self.assertEqual(len(doc["list_items"]), 2, "items pointing at missing places are dropped")
        self.assertEqual(norm_tag("  Korean   BBQ "), "korean bbq")

    def test_missing_keys_get_defaults(self):
        doc = normalize({"places": []})
        for key in ("lists", "list_items", "tags", "geocode_cache", "aiden_sent", "settings"):
            self.assertIn(key, doc)
        self.assertIn("home_lat", doc["settings"])

    def test_saves_to_disk(self):
        store = temp_store(sample_doc())
        with open(store.path, encoding="utf-8") as fh:
            self.assertEqual(len(json.load(fh)["places"]), 3)

    def test_browser_save_keeps_server_owned_parts(self):
        store = temp_store(sample_doc())
        store.update(lambda d: d["geocode_cache"].__setitem__("q", {"lat": 1}))
        store.update(lambda d: d["aiden_sent"].__setitem__("pl_a1", {"key": "AID-1"}))
        from_browser = store.snapshot()
        from_browser["geocode_cache"], from_browser["aiden_sent"] = {}, {}
        store.replace(from_browser)
        self.assertIn("q", store.doc["geocode_cache"])
        self.assertIn("pl_a1", store.doc["aiden_sent"])

    def test_replace_rejects_bad_document(self):
        store = temp_store()
        with self.assertRaises(ValueError):
            store.replace({"places": "nope"})

    def test_corrupt_file_is_moved_aside(self):
        store = temp_store(sample_doc())
        with open(store.path, "w", encoding="utf-8") as fh:
            fh.write("{broken")
        store.load()
        self.assertEqual(store.doc["places"], [])


if __name__ == "__main__":
    unittest.main()
