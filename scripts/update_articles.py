"""Write the latest Hashnode articles into README.md.

Reads the blog's RSS feed and replaces everything between
<!-- HASHNODE:START --> and <!-- HASHNODE:END -->: the newest posts as
cover-image cards, the next few as a short list. Standard library only.

Run locally or from .github/workflows/hashnode-articles.yml:
    python3 scripts/update_articles.py
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = "https://ankitjha-consultant.hashnode.dev/rss.xml"
BLOG = "https://ankitjha-consultant.hashnode.dev"
CARDS = 4        # newest posts shown as cards, two per row
LIST = 4         # posts after that, shown as a list
COVER_W = 340    # px; two cards fit the profile README column
WORDS_PER_MIN = 230

README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- HASHNODE:START -->", "<!-- HASHNODE:END -->"
NS = {"content": "http://purl.org/rss/1.0/modules/content/"}


def fetch_posts():
    req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    posts = []
    for item in root.iter("item"):
        body = item.findtext("content:encoded", default="", namespaces=NS)
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        enclosure = item.find("enclosure")
        posts.append({
            "title": item.findtext("title", "").strip(),
            "url": item.findtext("link", "").strip(),
            "date": parsedate_to_datetime(item.findtext("pubDate")),
            "cover": enclosure.get("url") if enclosure is not None else None,
            "minutes": max(1, round(words / WORDS_PER_MIN)),
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def meta(post):
    return f'{post["date"]:%b} {post["date"].day}, {post["date"]:%Y} · {post["minutes"]} min read'


def card(post):
    title, url = html.escape(post["title"], quote=False), html.escape(post["url"])
    cover = (
        f'<a href="{url}"><img src="{html.escape(post["cover"])}" width="{COVER_W}" alt=""></a><br>\n'
        if post["cover"] else ""
    )
    return (
        f'<td width="50%" valign="top">\n{cover}'
        f'<a href="{url}"><b>{title}</b></a><br>\n'
        f'<sub>{meta(post)}</sub>\n</td>'
    )


def render(posts):
    if not posts:
        return f'<p><a href="{BLOG}">Articles on Hashnode</a></p>'
    cards = posts[:CARDS]
    rows = []
    for i in range(0, len(cards), 2):
        cells = "\n".join(card(p) for p in cards[i:i + 2])
        rows.append(f"<tr>\n{cells}\n</tr>")
    out = ["<table>", *rows, "</table>"]
    rest = posts[CARDS:CARDS + LIST]
    if rest:
        out.append("")
        out += [f'- [{p["title"]}]({p["url"]}) <sub>· {meta(p)}</sub>' for p in rest]
    return "\n".join(out)


def main():
    try:
        posts = fetch_posts()
    except Exception as exc:  # keep the README as it is if the feed is down
        print(f"feed unavailable, README left unchanged: {exc}", file=sys.stderr)
        return
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        sys.exit(f"markers {START} / {END} not found in {README}")
    updated = pattern.sub(lambda _: f"{START}\n{render(posts)}\n{END}", text)
    if updated != text:
        README.write_text(updated, encoding="utf-8")
        print(f"README updated with {min(len(posts), CARDS + LIST)} articles")
    else:
        print("README already up to date")


if __name__ == "__main__":
    main()
