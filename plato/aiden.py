"""Aiden reporter: sends each "Want to try" place to Aiden as a story for Ammar.

Rule D-004: Plato writes into Aiden only through the API Aiden opened for it
(POST /api/v1/me/stories with Plato's own token). Never edits or deletes in Aiden.

Settings (.env or the stack's environment):
  AIDEN_URL            e.g. http://192.168.0.125:8765
  AIDEN_TOKEN          Plato's write token (Aiden > Settings > People)
  AIDEN_SYNC_MINUTES   how often to check, default 15 (0 = only the "Send now" button)

Skipping places already sent:
  - doc["aiden_sent"] = {place_id: {"key": "AID-12", "at": iso}} is kept by the server
    (like the geocode cache), so a browser save never wipes it.
  - Each story's description ends with "plato:<place_id>". Before sending, Plato reads
    GET /me/stories?sent=1 and skips any place already there (safe after a data reset).
Without settings it does nothing; if Aiden is down it records the error and tries later.
"""
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from . import env
from .store import now_iso

MARK_RE = re.compile(r"plato:(pl_[A-Za-z0-9]+)")
TIMEOUT = 10
STATE = {"last_run": None, "last_error": "", "last_sent": 0, "running": False}
_LOCK = threading.Lock()


def settings():
    return env.get("AIDEN_URL").rstrip("/"), env.get("AIDEN_TOKEN")


def configured():
    url, token = settings()
    return bool(url and token)


def pending(doc):
    """Want-to-try places that have not been sent yet."""
    sent = doc.get("aiden_sent") or {}
    return [p for p in doc.get("places", []) if p.get("status") == "want_to_try" and p.get("id") not in sent]


def map_link(place):
    url = str(place.get("google_maps_url") or "").strip()
    if url.startswith(("https://", "http://")):
        return url
    if isinstance(place.get("lat"), (int, float)) and isinstance(place.get("lng"), (int, float)):
        return f"https://www.google.com/maps/search/?api=1&query={place['lat']},{place['lng']}"
    query = place.get("address") or place.get("name") or ""
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(query) if query else ""


def story_for(doc, place):
    """The story Aiden gets: title plus a short markdown description."""
    lists = {l["id"]: l.get("name", "") for l in doc.get("lists", [])}
    on_lists = [lists[i["list_id"]] for i in doc.get("list_items", [])
                if i.get("place_id") == place.get("id") and i.get("list_id") in lists]
    lines = []
    if place.get("address"):
        lines.append(f"**Address:** {place['address']}")
    link = map_link(place)
    if link:
        lines.append(f"**Map:** {link}")
    if place.get("price"):
        lines.append("**Price:** " + "$" * int(place["price"]))
    if place.get("tags"):
        lines.append("**Tags:** " + ", ".join(place["tags"]))
    if on_lists:
        lines.append("**Lists:** " + ", ".join(on_lists))
    if place.get("must_order"):
        lines.append("**Must order:** " + ", ".join(place["must_order"]))
    for key, label in (("notes_public", "Note"), ("notes_private", "Private note")):
        if str(place.get(key) or "").strip():
            lines.append(f"**{label}:** {place[key].strip()}")
    lines.append(f"_Sent by Plato (Want to try). plato:{place['id']}_")
    return {"title": f"Try {place.get('name') or 'a new place'}", "notes": "\n\n".join(lines)}


def _call(method, path, body=None, opener=None):
    url, token = settings()
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url + path, data=data, method=method, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "Plato"})
    with (opener or urllib.request.urlopen)(req, timeout=TIMEOUT) as res:
        return json.loads(res.read().decode("utf-8") or "{}")


def _remember(store, place_id, key, at):
    store.update(lambda doc: doc.setdefault("aiden_sent", {}).__setitem__(place_id, {"key": key, "at": at}))


def sync(store, opener=None):
    """Send every unsent Want-to-try place. Returns a summary dict; never raises."""
    if not configured():
        return {"ok": False, "configured": False, "sent": 0, "error": "Aiden is not set up (AIDEN_URL / AIDEN_TOKEN)"}
    if not _LOCK.acquire(blocking=False):
        return {"ok": False, "configured": True, "sent": 0, "error": "already sending"}
    sent = matched = 0
    error = ""
    try:
        STATE["running"] = True
        doc = store.snapshot()
        todo = pending(doc)
        if todo:                                     # no calls at all when nothing is new
            already = {}
            for story in _call("GET", "/api/v1/me/stories?sent=1", opener=opener).get("stories", []):
                for pid in MARK_RE.findall(str(story.get("description") or "")):
                    already.setdefault(pid, story.get("key"))
            for place in todo:
                if place["id"] in already:
                    _remember(store, place["id"], already[place["id"]], now_iso())
                    matched += 1
                    continue
                res = _call("POST", "/api/v1/me/stories", story_for(doc, place), opener=opener)
                _remember(store, place["id"], (res.get("story") or {}).get("key"), now_iso())
                sent += 1
    except urllib.error.HTTPError as err:
        try:
            detail = json.loads(err.read().decode("utf-8")).get("error") or err.reason
        except Exception:
            detail = err.reason
        error = f"Aiden said {err.code}: {detail}"
    except (urllib.error.URLError, OSError, ValueError) as err:
        error = f"Aiden could not be reached: {getattr(err, 'reason', err)}"
    finally:
        STATE.update(running=False, last_run=now_iso(), last_error=error, last_sent=sent)
        _LOCK.release()
    return {"ok": not error, "configured": True, "sent": sent, "matched": matched, "error": error}


def status(doc):
    return {"ok": True, "configured": configured(), "pending": len(pending(doc)),
            "sent_total": len(doc.get("aiden_sent") or {}), **{k: STATE[k] for k in ("last_run", "last_error", "last_sent")}}


def start_background(store):
    """Check every AIDEN_SYNC_MINUTES (default 15) while the server runs."""
    try:
        minutes = float(env.get("AIDEN_SYNC_MINUTES", "15"))
    except ValueError:
        minutes = 15
    if minutes <= 0 or not configured():
        return None

    def loop():
        time.sleep(20)
        while True:
            result = sync(store)
            if result.get("sent") or result.get("error"):
                print(f"[plato] Aiden: sent {result.get('sent', 0)} {result.get('error', '')}".rstrip())
            time.sleep(minutes * 60)
    thread = threading.Thread(target=loop, name="aiden-sync", daemon=True)
    thread.start()
    return thread
