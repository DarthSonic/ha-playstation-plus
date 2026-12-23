"""Capture a small, trimmed snapshot of the live PlayStation Plus sources as test fixtures.

Run it when Sony changes an answer, then re-run the tests:

    .venv/Scripts/python.exe -I scripts/capture_fixtures.py tests/fixtures

It keeps a few products per list and drops descriptions. The blog posts keep only what the
parser reads: pictures, headings, the lines that name a game and the sentences with a date.
"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

REGION = "de-DE"
STORE = "https://web.np.playstation.com/api/graphql/v1/op"
FEED = "https://www.playstation.com/bin/imagic/gameslist"
BLOG = "https://blog.playstation.com/category/ps-plus/feed/"
CATEGORIES = {
    "games": ("3a7006fe-e26f-49fe-87e5-4473d7ed0fb2", 26),
    "classics": ("8056ad23-7f30-485c-a628-b99f9d5aec5d", 8),
}
# Kept besides the newest games: a title with two products, one with a localized name.
ALWAYS = ("God of War Ragnarök", "Horizon Forbidden West™", "Poppy Playtime")
PRODUCT = "EP9000-PPSA21567_00-0000000000000000"  # ASTRO BOT
ROLES = {"MASTER", "GAMEHUB_COVER_ART", "BACKGROUND", "SIXTEEN_BY_NINE_BANNER"}
TEXT_MAX = 420
LINE_MAX = 200
SHORT = 60


def load_operations() -> dict[str, str]:
    """The query hashes of api.py, read as text: importing it would need Home Assistant."""
    root = Path(__file__).resolve().parent.parent
    code = (root / "custom_components" / "playstation_plus" / "api.py").read_text("utf-8")
    return dict(re.findall(r'"(\w+)": \(?\s*"([0-9a-f]{64})"', code))


def get(url: str, params: dict[str, str] | None = None, headers: dict[str, str] | None = None):
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    request = urllib.request.Request(
        url + query, headers={"User-Agent": "HomeAssistant-PlayStationPlus", **(headers or {})}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def store(operation: str, variables: dict[str, Any]) -> dict[str, Any]:
    extensions = {"persistedQuery": {"version": 1, "sha256Hash": load_operations()[operation]}}
    answer = get(
        STORE,
        {
            "operationName": operation,
            "variables": json.dumps(variables, separators=(",", ":")),
            "extensions": json.dumps(extensions, separators=(",", ":")),
        },
        {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "x-psn-store-locale-override": REGION,
        },
    )
    return json.loads(answer)["data"]


def grid(category: str) -> list[dict[str, Any]]:
    sort = {"name": "contentCollections.contentCollectionStartDate", "isAscending": False}
    variables = {
        "id": category,
        "pageArgs": {"size": 1000, "offset": 0},
        "sortBy": sort,
        "filterBy": [],
        "facetOptions": [],
    }
    return store("categoryGridRetrieve", variables)["categoryGridRetrieve"]["products"]


def feed(name: str, locale: str) -> list[dict[str, Any]]:
    data = json.loads(get(FEED, {"locale": locale, "categoryList": name}))
    return [game for bucket in data for game in bucket["games"]]


def pick_rows(rows: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    kept = [
        row for i, row in enumerate(rows) if i < count or str(row.get("name")).startswith(ALWAYS)
    ]
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "npTitleId": row.get("npTitleId"),
            "platforms": row.get("platforms"),
            "storeDisplayClassification": row.get("storeDisplayClassification"),
            "price": {
                k: v
                for k, v in (row.get("price") or {}).items()
                if k in ("basePrice", "discountedPrice", "isFree", "upsellText")
            },
            "media": [
                {"role": m["role"], "type": m["type"], "url": m["url"]}
                for m in row.get("media") or []
                if m.get("role") in ROLES
            ],
        }
        for row in kept
    ]


def pick_feed(games: list[dict[str, Any]], products: set[str] | None, concepts: set[int] | None):
    kept = [
        game
        for game in games
        if (products is None and concepts is None)
        or (products and game.get("productId") in products)
        or (concepts and game.get("conceptId") in concepts)
    ]
    for game in kept:
        rating = game.get("ageRating") or {}
        game["ageRating"] = {k: rating[k] for k in ("description", "name") if k in rating}
    return kept


def blog_items(text: str) -> str:
    """The posts about games, without their prose."""
    items = []
    for item in re.findall(r"<item>(.*?)</item>", text, re.S):
        title = re.search(r"<title>(.*?)</title>", item, re.S)[1]
        if not re.search(r"Game Catalog for|Monthly Games for", title):
            continue
        body = re.search(r"<content:encoded><!\[CDATA\[(.*?)\]\]>", item, re.S)[1]
        parts = []
        for match in re.finditer(r"<img\b[^>]*>|<(h[1-6]|p)\b[^>]*>.*?</\1>", body, re.S):
            block = match[0]
            if block.startswith("<img"):
                source = re.search(r'\bsrc="([^"]+)"', block)
                if source and (not parts or source[1] not in parts[-1]):
                    parts.append(f'<img src="{source[1]}" />')
                continue
            inner = re.sub(r"\s+", " ", re.sub(r"<br\s*/?>", "\ue000", block))
            plain = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
            tag = match[1]
            dated = re.search(r"\bavailable\b|\buntil\b|\bfrom \w+day\b", plain)
            if "|" in plain:
                # The game's line, and the start of a text that follows it in the same block.
                plain = plain[: plain.index("|") + SHORT]
            elif tag == "p" and dated:
                if len(plain) > LINE_MAX:
                    sentences = re.split(r"(?<=[.!?])\s+", plain)
                    plain = " ".join(s for s in sentences if re.search(r"available|until|from", s))
                plain = plain[:TEXT_MAX]
            elif tag == "p":
                continue
            shown = html.escape(plain, quote=False).replace("\ue000", "<br>")
            bold = "strong" if "<strong" in block else None
            parts.append(
                f"<{tag}><{bold}>{shown}</{bold}></{tag}>" if bold else f"<{tag}>{shown}</{tag}>"
            )
        link = re.search(r"<link>(.*?)</link>", item)[1]
        date = re.search(r"<pubDate>(.*?)</pubDate>", item)[1]
        items.append(
            f"<item><title>{title}</title><link>{link}</link><pubDate>{date}</pubDate>\n"
            "<content:encoded><![CDATA[" + "\n".join(parts) + "]]></content:encoded></item>"
        )
    return "\n".join(items)


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        rows = {k: pool.submit(grid, c) for k, (c, _) in CATEGORIES.items()}
        feeds = {
            (name, locale): pool.submit(feed, name, locale)
            for locale in ("de-de", "en-us")
            for name in ("plus-games-list", "plus-classics-list", "plus-monthly-games-list")
        }
        product = pool.submit(store, "metGetProductById", {"productId": PRODUCT})
        rating = pool.submit(store, "wcaProductStarRatingRetrive", {"productId": PRODUCT})
        pages = [pool.submit(get, BLOG), pool.submit(get, BLOG, {"paged": "2"})]
    files: dict[str, Any] = {}
    products: set[str] = set()
    for kind, (_, count) in CATEGORIES.items():
        files[f"store_{kind}"] = pick_rows(rows[kind].result(), count)
        products |= {row["id"] for row in files[f"store_{kind}"]}
    german = {
        name: pick_feed(
            feeds[name, "de-de"].result(), None if "monthly" in name else products, None
        )
        for name in ("plus-games-list", "plus-classics-list", "plus-monthly-games-list")
    }
    concepts = {game["conceptId"] for games in german.values() for game in games}
    files["feed_de"] = german
    files["feed_en"] = {
        name: [
            {"conceptId": g["conceptId"], "name": g["name"]}
            for g in pick_feed(feeds[name, "en-us"].result(), None, concepts)
        ]
        for name in ("plus-games-list", "plus-classics-list")
    }
    detail = product.result()["productRetrieve"]
    detail["concept"] = {
        k: v for k, v in (detail.get("concept") or {}).items() if k in ("id", "media", "name")
    }
    detail["concept"]["media"] = (detail["concept"].get("media") or [])[:12]
    detail["descriptions"] = [
        {"type": "LONG", "value": "Erste Zeile.<br/><br/>Zweite &amp; <b>dritte</b> Zeile."}
    ]
    for key in ("media", "privacyPolicy", "screenLanguages", "spokenLanguages"):
        detail.pop(key, None)
    files["product"] = detail
    files["rating"] = rating.result()["productRetrieve"]["starRating"]
    for name, data in files.items():
        text = json.dumps(data, indent=1, ensure_ascii=False)
        (out / f"{name}.json").write_text(text + "\n", "utf-8", newline="\n")
    channel = "\n".join(blog_items(page.result()) for page in pages)
    (out / "blog.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" '
        'xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel>\n'
        f"{channel}\n</channel></rss>\n",
        "utf-8",
        newline="\n",
    )
    for path in sorted(out.iterdir()):
        print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "tests/fixtures"))
