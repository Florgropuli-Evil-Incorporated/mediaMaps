#media api connector 

import os
import re

import requests

TMDB = "https://api.themoviedb.org/3"
OPEN_LIBRARY = "https://openlibrary.org"
OL_HEADERS = {"User-Agent": "mediaMaps (contact: your-team-email@example.com)"}

#regex handler
VALID_ID = {
    "tmdb": re.compile(r"^(movie|tv)/\d+$"),
    "openlibrary": re.compile(r"^/works/OL\d+W$"),
}

def _tmdb_headers():
    return {"Authorization": f"Bearer {os.environ['TMDB_TOKEN']}"}


def _year(text):
    text = str(text or "")[:4]
    return int(text) if text.isdigit() else None


def search(query):
    #searches both api and returns mixed list of both
    results = []

    try:
        r = requests.get(f"{TMDB}/search/multi", params={"query": query},
                         headers=_tmdb_headers(), timeout=5)
        for m in r.json().get("results", []):
            if m.get("media_type") not in ("movie", "tv"):
                continue  # skip actors
            results.append({
                "source": "tmdb",
                "externalID": f"{m['media_type']}/{m['id']}",
                "type": "movie" if m["media_type"] == "movie" else "show",
                "name": m.get("title") or m.get("name"),
                "year": _year(m.get("release_date") or m.get("first_air_date")),
            })
            if len(results) >= 5:
                break
    except (requests.RequestException, ValueError, KeyError):
        pass  # IMPORTANT if tmdb is down or not set up, still show books

    try:
        r = requests.get(f"{OPEN_LIBRARY}/search.json",
                         params={"q": query, "fields": "key,title,first_publish_year", "limit": 5},
                         headers=OL_HEADERS, timeout=5)
        for b in r.json().get("docs", []):
            results.append({
                "source": "openlibrary",
                "externalID": b["key"],
                "type": "book",
                "name": b.get("title"),
                "year": b.get("first_publish_year"),
            })
    except (requests.RequestException, ValueError, KeyError):
        pass

    return results


def details(source, external_id):
    #full info on one object
    if source not in VALID_ID or not VALID_ID[source].match(external_id):
        return None

    try:
        if source == "tmdb":
            m = requests.get(f"{TMDB}/{external_id}", headers=_tmdb_headers(), timeout=5).json()
            poster = m.get("poster_path")
            return {
                "type": "movie" if external_id.startswith("movie/") else "show",
                "name": m.get("title") or m.get("name"),
                "releaseYear": _year(m.get("release_date") or m.get("first_air_date")),
                "description": m.get("overview"),
                "imageUrl": f"https://image.tmdb.org/t/p/w342{poster}" if poster else None,
            }

        b = requests.get(f"{OPEN_LIBRARY}{external_id}.json", headers=OL_HEADERS, timeout=5).json()
        desc = b.get("description")
        if isinstance(desc, dict):  # open library sometimes wraps it
            desc = desc.get("value")
        covers = b.get("covers") or []
        return {
            "type": "book",
            "name": b.get("title"),
            "releaseYear": _year(b.get("first_publish_date")),
            "description": desc,
            "imageUrl": f"https://covers.openlibrary.org/b/id/{covers[0]}-M.jpg" if covers else None,
        }
    except (requests.RequestException, ValueError, KeyError):
        return None
