"""What Plato's tile on the phone's home screen shows: GET /api/tile.

Every app answers in the same shape, so the widget needs no code per app:
    {"app": "Plato", "faces": [{"value": "12", "label": "places to try", "detail": "Optimist Hall"}]}
"""


def _face(n, one, many, detail=""):
    return {"value": str(n), "label": one if n == 1 else many, "detail": detail}


def tile(doc, today):
    """today: a date. The suggested place changes once a day, not on every refresh."""
    places = doc.get("places", [])
    to_try = sorted((p for p in places if p.get("status") == "want_to_try"), key=lambda p: str(p.get("id")))
    pick = str(to_try[today.toordinal() % len(to_try)].get("name") or "") if to_try else ""
    faces = [_face(len(to_try), "place to try", "places to try", f"Today: {pick}" if pick else ""),
             _face(len(places), "place saved", "places saved")]
    return {"app": "Plato", "faces": faces}
