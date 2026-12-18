import io
import json
import unittest
import zipfile

from plato import takeout
from plato.store import TZ, empty_doc

CSV = b'Title,Note,URL,Tags,Comment\n"Haberdish","Fried chicken","https://www.google.com/maps/place/Haberdish/@35.2,-80.8,17z/data=!3d35.2463!4d-80.8064",,\n'
GEO = json.dumps({"type": "FeatureCollection", "features": [{
    "geometry": {"type": "Point", "coordinates": [-80.8064, 35.2463]},
    "properties": {"date": "2026-03-01T15:00:00Z", "google_maps_url": "http://maps.google.com/?cid=123",
                   "location": {"name": "Haberdish", "address": "3106 N Davidson St, Charlotte"}}}]}).encode()


class TakeoutTest(unittest.TestCase):
    def test_parse_url(self):
        info = takeout.parse_url("https://www.google.com/maps/place/Leah+%26+Louise/@35.1,-80.9,17z/data=!3d35.2423!4d-80.8512")
        self.assertEqual(info["name"], "Leah & Louise")
        self.assertAlmostEqual(info["lat"], 35.2423)
        self.assertEqual(takeout.parse_url("http://maps.google.com/?cid=42")["cid"], "42")

    @unittest.skipIf(getattr(TZ, "key", "") != "America/New_York", "tzdata not installed (start.ps1 installs it)")
    def test_parse_date_to_new_york(self):
        self.assertTrue(takeout.parse_date("2026-03-01T15:00:00Z").startswith("2026-03-01T10:00:00-05:00"))
        self.assertIsNone(takeout.parse_date("not a date"))

    def test_zip_csv_and_geojson(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("Takeout/Saved/Want to go.csv", CSV)
            zf.writestr("Takeout/Maps (your places)/Saved Places.json", GEO)
        rows, warnings, used = takeout.parse_files([("takeout.zip", buf.getvalue())])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["kind"], "geojson", "GeoJSON goes first: it has coordinates")
        self.assertEqual(warnings, [])

    def test_preview_finds_duplicate_by_distance(self):
        rows, _, _ = takeout.parse_files([("Saved/Want to go.csv", CSV), ("Saved Places.json", GEO)])
        preview = takeout.build_preview(empty_doc(), rows)
        self.assertEqual(preview["counts"], {"new": 1, "duplicate": 1, "failed": 0})

    def test_commit_sets_status_and_is_safe_to_repeat(self):
        doc = empty_doc()
        rows, _, _ = takeout.parse_files([("Saved/Want to go.csv", CSV)])
        summary = takeout.commit(doc, takeout.build_preview(doc, rows))
        self.assertEqual(summary["places_added"], 1)
        self.assertEqual(doc["places"][0]["status"], "want_to_try")
        self.assertEqual(doc["places"][0]["notes_private"], "Fried chicken", "Google notes stay private")
        self.assertTrue(doc["list_items"][0]["added_at_estimated"])
        first_added = doc["list_items"][0]["added_at"]
        rows, _, _ = takeout.parse_files([("Saved/Want to go.csv", CSV)])
        again = takeout.commit(doc, takeout.build_preview(doc, rows))
        self.assertEqual((again["places_added"], again["items_added"]), (0, 0))
        self.assertEqual(doc["list_items"][0]["added_at"], first_added, "added_at is never overwritten")

    def test_failed_geocode_goes_to_needs_pin(self):
        csv = b'Title,Note,URL\n"Mystery spot",,\n'
        doc = empty_doc()
        rows, _, _ = takeout.parse_files([("Saved/Favorites.csv", csv)])
        preview = takeout.build_preview(doc, rows)
        self.assertEqual(preview["counts"]["failed"], 1)
        takeout.commit(doc, preview)
        self.assertTrue(doc["places"][0]["needs_pin"])

    def test_unknown_files_warn(self):
        rows, warnings, _ = takeout.parse_files([("Saved/notes.csv", b"hello,world\n")])
        self.assertEqual(rows, [])
        self.assertTrue(warnings)


if __name__ == "__main__":
    unittest.main()
