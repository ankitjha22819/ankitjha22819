"""Write the latest Hashnode articles into README.md as website-themed cards.

Reads the blog's RSS feed, draws one SVG card per article into assets/articles/
(the newest as a wide featured card, the next four as a 2x2 grid), and replaces
everything between <!-- HASHNODE:START --> and <!-- HASHNODE:END -->.
Standard library only.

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
from textwrap import wrap
from xml.sax.saxutils import escape

FEED = "https://ankitjha-consultant.hashnode.dev/rss.xml"
GRID = 4  # posts after the featured one, two per row
WORDS_PER_MIN = 230

REPO = Path(__file__).resolve().parent.parent
README = REPO / "README.md"
CARD_DIR = REPO / "assets" / "articles"
START, END = "<!-- HASHNODE:START -->", "<!-- HASHNODE:END -->"
NS = {"content": "http://purl.org/rss/1.0/modules/content/"}

# Website tokens, same as scripts/build_ui.py
BG, LINE, SOFT = "#262624", "#3a3936", "#31302d"
INK, BODY, MUTED = "#faf9f5", "#c2bfb6", "#a09d96"
ACCENT, CORAL, BTN = "#e0906f", "#cc785c", "#b05c3d"
SERIF = "'Cormorant Garamond', Copernicus, 'Tiempos Headline', Garamond, Georgia, 'Times New Roman', serif"
SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
STYLE = f"<style>.serif{{font-family:{SERIF}}}.sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}</style>"
ARROW = '<path d="M2 8h11M9 4l4 4-4 4"/>'


def fetch_posts():
    req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    posts = []
    for item in root.iter("item"):
        body = item.findtext("content:encoded", default="", namespaces=NS)
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        url = item.findtext("link", "").strip()
        posts.append({
            "title": re.sub(r"\s+:", ":", item.findtext("title", "").strip()),
            "url": url,
            "slug": re.sub(r"[^a-z0-9-]", "", url.rstrip("/").rsplit("/", 1)[-1].lower())[:80],
            "brief": html.unescape(item.findtext("description", "")).strip(),
            "tags": [c.text.strip() for c in item.findall("category") if c.text][:3],
            "date": parsedate_to_datetime(item.findtext("pubDate")),
            "minutes": max(1, round(words / WORDS_PER_MIN)),
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def meta(post):
    d = post["date"]
    return f'{d:%b} {d.day}, {d:%Y} · {post["minutes"]} min read'


def lines(text, width, max_lines):
    out = wrap(text, width)
    if len(out) > max_lines:
        out = out[:max_lines]
        out[-1] = out[-1].rstrip(" .,;:…") + "…"
    return out


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'<defs>{STYLE}</defs>{body}</svg>\n')


def arrow(x, y, color):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round">{ARROW}</g>')


def featured_card(post):
    w, h = 900, 270  # card height; the SVG adds a 12px transparent gutter below
    out = [
        f'<rect width="{w}" height="{h}" rx="14" fill="{BG}"/>',
        f'<rect x="32" y="30" width="70" height="22" rx="11" fill="{BTN}"/>',
        f'<text x="67" y="45" text-anchor="middle" class="mono" font-size="11" letter-spacing="1.2" fill="#ffffff">LATEST</text>',
        f'<text x="116" y="46" class="mono" font-size="12" letter-spacing="1" fill="{ACCENT}">{escape(meta(post).upper())}</text>',
    ]
    y = 96
    for line in lines(post["title"], 46, 2):
        out.append(f'<text x="32" y="{y}" class="serif" font-size="32" font-weight="500" fill="{INK}">{escape(line)}</text>')
        y += 38
    y += 6
    for line in lines(post["brief"], 92, 2):
        out.append(f'<text x="32" y="{y}" class="sans" font-size="15" fill="{BODY}">{escape(line)}</text>')
        y += 22
    x = 32
    for tag in post["tags"]:
        tw = round(len(tag) * 12 * 0.61 + 24)
        out.append(f'<rect x="{x}" y="{h - 52}" width="{tw}" height="26" rx="13" fill="#30302e" stroke="{LINE}"/>')
        out.append(f'<text x="{x + tw / 2}" y="{h - 35}" text-anchor="middle" class="mono" font-size="12" fill="{MUTED}">{escape(tag.lower())}</text>')
        x += tw + 8
    cta = "Read the article"
    cw = round(36 + len(cta) * 14 * 0.52 + 22)
    cx = w - 32 - cw
    out.append(f'<g transform="translate({cx} {h - 59})"><rect width="{cw}" height="40" rx="8" fill="{BTN}"/>'
               f'<text x="18" y="25" class="sans" font-size="14" font-weight="500" fill="#ffffff">{cta}</text>'
               f'{arrow(cw - 34, 12, "#ffffff")}</g>')
    out.append(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="#6b4334"/>')
    return svg(w, h + 12, f'{post["title"]}. {meta(post)}.', "".join(out))


def grid_card(post, index, side):
    # 450-wide tile with a 6px transparent gutter on the inner side and 12px
    # below, so two tiles at width="50%" sit 12px apart and line up with the
    # full-width featured card.
    w, h, gut = 450, 240, 6
    x0 = 0 if side == "left" else gut
    cw, ch = w - gut, h - 12
    out = [f'<rect x="{x0}" y="0" width="{cw}" height="{ch}" rx="14" fill="{BG}"/>',
           f'<text x="{x0 + 28}" y="40" class="mono" font-size="12" fill="{CORAL}">0{index}</text>',
           f'<text x="{x0 + 56}" y="40" class="mono" font-size="11.5" letter-spacing="0.8" fill="{MUTED}">{escape(meta(post).upper())}</text>']
    y = 82
    for line in lines(post["title"], 32, 3):
        out.append(f'<text x="{x0 + 28}" y="{y}" class="serif" font-size="24" font-weight="500" fill="{INK}">{escape(line)}</text>')
        y += 29
    out.append(f'<line x1="{x0 + 28}" y1="{ch - 52.5}" x2="{x0 + cw - 28}" y2="{ch - 52.5}" stroke="{SOFT}"/>')
    out.append(f'<text x="{x0 + 28}" y="{ch - 24}" class="sans" font-size="14" font-weight="500" fill="{ACCENT}">Read on Hashnode</text>')
    out.append(arrow(x0 + cw - 28 - 16, ch - 36, ACCENT))
    out.append(f'<rect x="{x0 + 0.5}" y="0.5" width="{cw - 1}" height="{ch - 1}" rx="14" fill="none" stroke="{LINE}"/>')
    return svg(w, h, f'{post["title"]}. {meta(post)}.', "".join(out))


def render(posts):
    CARD_DIR.mkdir(parents=True, exist_ok=True)
    keep = set()

    def save(name, text):
        keep.add(name)
        path = CARD_DIR / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
        return f"assets/articles/{name}"

    def alt(p):
        return html.escape(f'{p["title"]}. {meta(p)}.')

    lead, grid = posts[0], posts[1:1 + GRID]
    src = save(f'{lead["slug"]}-featured.svg', featured_card(lead))
    tiles = [f'<a href="{html.escape(lead["url"])}"><img src="{src}" width="100%" alt="{alt(lead)}"></a>']
    for i, p in enumerate(grid):
        side = "left" if i % 2 == 0 else "right"
        src = save(f'{p["slug"]}-{side}.svg', grid_card(p, i + 2, side))
        tiles.append(f'<a href="{html.escape(p["url"])}"><img src="{src}" width="50%" alt="{alt(p)}"></a>')
    # One paragraph, no whitespace between images: the featured card fills a
    # row, then the tiles wrap two per row with the same gutters.
    for old in CARD_DIR.glob("*.svg"):
        if old.name not in keep:
            old.unlink()
    return "<p>" + "".join(tiles) + "</p>"


def main():
    try:
        posts = fetch_posts()
    except Exception as exc:  # keep the README as it is if the feed is down
        print(f"feed unavailable, README left unchanged: {exc}", file=sys.stderr)
        return
    if not posts:
        print("feed has no posts, README left unchanged")
        return
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        sys.exit(f"markers {START} / {END} not found in {README}")
    updated = pattern.sub(lambda _: f"{START}\n{render(posts)}\n{END}", text)
    if updated != text:
        README.write_text(updated, encoding="utf-8")
        print(f"README updated with {min(len(posts), 1 + GRID)} articles")
    else:
        print("README already up to date")


if __name__ == "__main__":
    main()
