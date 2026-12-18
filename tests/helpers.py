"""Shared bits for the tests: a temp data file and a small sample document."""
import os
import tempfile

from plato.store import Store, empty_doc


def temp_store(doc=None):
    folder = tempfile.mkdtemp(prefix="plato-test-")
    store = Store(os.path.join(folder, "plato.json"))
    if doc is not None:
        store.replace(doc)
    return store


def sample_doc():
    doc = empty_doc()
    doc["lists"] = [{"id": "ls_1", "name": "Want to go", "color": "#d9534f", "share_slug": "want-to-go",
                     "is_shared": True, "description": ""}]
    doc["places"] = [
        {"id": "pl_a1", "name": "Leah & Louise", "address": "301 Camp Rd, Charlotte, NC", "lat": 35.24, "lng": -80.85,
         "google_maps_url": "https://maps.google.com/?cid=1", "tags": ["Southern", "southern"], "price": 3,
         "status": "want_to_try", "notes_public": "Book ahead", "notes_private": "Ask for the bar",
         "must_order": ["catfish"]},
        {"id": "pl_b2", "name": "Optimist Hall", "address": "1115 N Brevard St", "lat": 35.23, "lng": -80.83,
         "tags": ["food hall"], "status": "been", "notes_public": "", "notes_private": "secret"},
        {"id": "pl_c3", "name": "No Pin Diner", "address": "", "lat": None, "lng": None, "tags": [],
         "status": "want_to_try"},
    ]
    doc["list_items"] = [
        {"list_id": "ls_1", "place_id": "pl_a1", "added_at": "2026-12-01T10:00:00-05:00", "note": "Date night"},
        {"list_id": "ls_1", "place_id": "pl_b2", "added_at": "2026-11-01T10:00:00-05:00", "note": ""},
        {"list_id": "ls_1", "place_id": "pl_missing", "added_at": "2026-11-01T10:00:00-05:00", "note": ""},
    ]
    return doc
