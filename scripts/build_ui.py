"""Build the README's buttons, section headings and text cards in the website theme.

Edit the content below, then run:  python3 scripts/build_ui.py
Writes assets/btn/*, assets/h/* (light + dark variants) and assets/*.svg cards.
"""
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent / "assets"

PILOT_PLACES = "1 of 3 places left"

SERIF = "'Cormorant Garamond', Copernicus, 'Tiempos Headline', Garamond, Georgia, 'Times New Roman', serif"
SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
STYLE = f"<style>.serif{{font-family:{SERIF}}}.sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}</style>"

# Website tokens (src: ankitjha.pro CSS custom properties)
THEMES = {
    "dark": dict(
        fill="#30302e", line="#3a3936", ink="#faf9f5", body="#c2bfb6",
        muted="#a09d96", accent="#e0906f",
    ),
    "light": dict(
        fill="#faf9f5", line="#e6dfd8", ink="#141413", body="#3d3d3a",
        muted="#6a6862", accent="#b05c3d",
    ),
}
CARD = dict(bg="#262624", panel="#1f1e1b", line="#3a3936", soft="#31302d", ink="#faf9f5",
            body="#c2bfb6", muted="#a09d96", accent="#e0906f", coral="#cc785c", btn="#b05c3d")

# --- icons: 16x16, stroked in the given color -------------------------------
ICONS = {
    "calendar": '<rect x="1.5" y="2.5" width="13" height="12" rx="2"/><path d="M1.5 6.5h13M5 1v3M11 1v3"/>',
    "globe": '<circle cx="8" cy="8" r="6.5"/><ellipse cx="8" cy="8" rx="2.8" ry="6.5"/><path d="M1.5 8h13"/>',
    "hashnode": '<rect x="3" y="3" width="10" height="10" rx="3" transform="rotate(45 8 8)"/><circle cx="8" cy="8" r="2"/>',
    "linkedin": '<rect x="1.5" y="1.5" width="13" height="13" rx="3"/><path d="M5 7v4.5M5 4.6v.1M8 11.5V7M8 9c0-2.4 3.5-2.6 3.5 0v2.5"/>',
    "mail": '<rect x="1.5" y="3" width="13" height="10" rx="2"/><path d="M2 4l6 5 6-5"/>',
    "arrow": '<path d="M2 8h11M9 4l4 4-4 4"/>',
}


def icon(name, x, y, color):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'<defs>{STYLE}</defs>{body}</svg>\n')


def write(rel, text):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote assets/{rel}")


# --- buttons ----------------------------------------------------------------
def button(label, icon_name=None, primary=False, theme="dark", arrow=False):
    size, h, pad = 14, 40, 18
    text_w = len(label) * size * 0.52
    icon_w = 24 if icon_name else 0
    arrow_w = 22 if arrow else 0
    w = round(pad * 2 + icon_w + text_w + arrow_w)
    if primary:
        bg, stroke, fg = CARD["btn"], CARD["btn"], "#ffffff"
    else:
        t = THEMES[theme]
        bg, stroke, fg = t["fill"], t["line"], t["ink"]
    parts = [f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{bg}" stroke="{stroke}"/>']
    x = pad
    if icon_name:
        parts.append(icon(icon_name, x, 12, fg))
        x += icon_w
    parts.append(f'<text x="{x}" y="25" class="sans" font-size="{size}" font-weight="500" fill="{fg}">{escape(label)}</text>')
    if arrow:
        parts.append(icon("arrow", w - pad - 16, 12, fg))
    return svg(w, h, label, "".join(parts))


BUTTONS = {
    # name: (label, icon, primary, arrow)
    "cost-check": ("Get a free cost check", "calendar", True, False),
    "website": ("ankitjha.pro", "globe", False, False),
    "hashnode": ("Hashnode", "hashnode", False, False),
    "linkedin": ("LinkedIn", "linkedin", False, False),
    "email": ("Email", "mail", False, False),
    "audit": ("See the AI audit", None, False, True),
    "cloud-audit": ("Cloud Cost Audit", None, False, True),
    "margin-audit": ("SaaS Margin Audit", None, False, True),
    "articles": ("All articles on Hashnode", None, False, True),
    "hire": ("Stack, systems and time zone", None, False, True),
    "cv": ("Email for a CV", "mail", False, False),
}


# --- section headings ---------------------------------------------------------
def heading(kicker, parts, theme):
    t = THEMES[theme]
    spans = "".join(
        f'<tspan font-style="italic" fill="{t["accent"]}">{escape(s)}</tspan>' if it else escape(s)
        for s, it in parts
    )
    body = (
        f'<text x="0" y="22" class="mono" font-size="12" letter-spacing="1.8" fill="{t["accent"]}">{escape(kicker)}</text>'
        f'<text x="0" y="66" class="serif" font-size="38" font-weight="500" fill="{t["ink"]}">{spans}</text>'
        f'<line x1="0" y1="84.5" x2="900" y2="84.5" stroke="{t["line"]}"/>'
    )
    return svg(900, 86, "".join(s for s, _ in parts), body)


HEADINGS = {
    "work": ("SERVICES", [("How we'd ", False), ("work together", True)]),
    "think": ("PRINCIPLES", [("How I ", False), ("think", True)]),
    "skills": ("CAPABILITIES", [("Skills, ", False), ("by outcome", True)]),
    "writing": ("INSIGHTS · ENGINEERING ECONOMICS", [("Latest ", False), ("writing", True)]),
    "hiring": ("FOR HIRING MANAGERS", [("Open to ", False), ("applied AI", True), (" roles", False)]),
}


# --- cards --------------------------------------------------------------------
def card_frame(w, h, inner, border=None):
    return (f'<rect width="{w}" height="{h}" rx="14" fill="{CARD["bg"]}"/>{inner}'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" '
            f'stroke="{border or CARD["line"]}"/>')


def quotes_card():
    quotes = [
        "Our Bedrock bill doubled, and usage didn't.",
        "Our AI usage is growing, and our gross margin is shrinking.",
        "Every time we try a cheaper model, someone complains about quality.",
        "We find out about regressions when customers report them.",
    ]
    w, h = 900, 250
    out = [
        f'<text x="32" y="40" class="mono" font-size="12" letter-spacing="1.8" fill="{CARD["accent"]}">WHAT TEAMS TELL ME</text>',
        f'<text x="32" y="76" class="serif" font-size="30" font-weight="500" fill="{CARD["ink"]}">Sound <tspan font-style="italic" fill="{CARD["accent"]}">familiar?</tspan></text>',
        f'<line x1="32" y1="98.5" x2="{w - 32}" y2="98.5" stroke="{CARD["soft"]}"/>',
    ]
    for i, q in enumerate(quotes):
        x = 32 + (i % 2) * 430
        y = 136 + (i // 2) * 66
        out.append(f'<text x="{x}" y="{y + 8}" class="serif" font-size="40" fill="{CARD["coral"]}">“</text>')
        for j, line in enumerate(wrap(q, 40)):
            out.append(f'<text x="{x + 26}" y="{y + j * 24}" class="serif" font-size="20" '
                       f'font-style="italic" fill="{CARD["body"]}">{escape(line)}</text>')
    return svg(w, h, "Sound familiar? " + " ".join(quotes), card_frame(w, h, "".join(out)))


def pilot_card():
    w, h = 900, 150
    cta = "Apply for a pilot place"
    cta_w = round(36 + len(cta) * 14 * 0.52 + 22)
    cx, cy = w - 32 - cta_w, 54
    out = [
        f'<rect x="32" y="28" width="62" height="22" rx="11" fill="{CARD["btn"]}"/>',
        f'<text x="63" y="43" text-anchor="middle" class="mono" font-size="11" letter-spacing="1.2" fill="#ffffff">PILOT</text>',
        f'<text x="106" y="44" class="mono" font-size="12" letter-spacing="1.4" fill="{CARD["accent"]}">{escape(PILOT_PLACES.upper())}</text>',
        f'<text x="32" y="86" class="serif" font-size="26" font-weight="500" fill="{CARD["ink"]}">Get a free AI cost &amp; <tspan font-style="italic" fill="{CARD["accent"]}">reliability audit</tspan>.</text>',
        f'<text x="32" y="112" class="sans" font-size="14.5" fill="{CARD["body"]}">Every fix priced in dollars per month. You keep the savings;</text>',
        f'<text x="32" y="132" class="sans" font-size="14.5" fill="{CARD["body"]}">I get a case study, a testimonial and your feedback.</text>',
        f'<g transform="translate({cx} {cy})"><rect width="{cta_w}" height="40" rx="8" fill="{CARD["btn"]}"/>'
        f'<text x="18" y="25" class="sans" font-size="14" font-weight="500" fill="#ffffff">{cta}</text>'
        f'{icon("arrow", cta_w - 34, 12, "#ffffff")}</g>',
    ]
    label = f"Pilot: {PILOT_PLACES}. Get a free AI cost & reliability audit. Every fix priced in dollars per month. You keep the savings; I get a case study, a testimonial and your feedback."
    return svg(w, h, label, card_frame(w, h, "".join(out), border="#6b4334"))


def principles_card():
    items = [
        ("Measure cost per successful outcome, not cost per request.",
         "A cheap request that fails costs more than an expensive one that works, in retries, support time and churn."),
        ("No eval, no cost cut.",
         "A cost cut that quietly lowers quality isn't a saving. Every change is checked against an eval first."),
        ("Architecture before pricing.",
         "Context size, retries and model routing set the bill before the price per token does."),
        ("Fixes ship in your codebase, not in a slide deck.",
         "A finding only counts once it's merged, gated by evals and measured against the baseline."),
    ]
    w, cell_h = 900, 178
    h = cell_h * 2
    out = [
        f'<line x1="450.5" y1="24" x2="450.5" y2="{h - 24}" stroke="{CARD["soft"]}"/>',
        f'<line x1="24" y1="{cell_h + 0.5}" x2="{w - 24}" y2="{cell_h + 0.5}" stroke="{CARD["soft"]}"/>',
    ]
    for i, (title, body) in enumerate(items):
        x = 32 + (i % 2) * 450
        y = (i // 2) * cell_h + 40
        out.append(f'<text x="{x}" y="{y}" class="mono" font-size="12" fill="{CARD["coral"]}">0{i + 1}</text>')
        ty = y + 32
        for line in wrap(title, 34):
            out.append(f'<text x="{x}" y="{ty}" class="serif" font-size="23" font-weight="500" fill="{CARD["ink"]}">{escape(line)}</text>')
            ty += 27
        by = ty + 4
        for line in wrap(body, 56):
            out.append(f'<text x="{x}" y="{by}" class="sans" font-size="14" fill="{CARD["body"]}">{escape(line)}</text>')
            by += 21
    label = "How I think: " + " ".join(f"{t} {b}" for t, b in items)
    return svg(w, h, label, card_frame(w, h, "".join(out)))


if __name__ == "__main__":
    for name, (label, ic, primary, arrow) in BUTTONS.items():
        if primary:
            write(f"btn/{name}.svg", button(label, ic, primary=True, arrow=arrow))
        else:
            for theme in THEMES:
                write(f"btn/{name}-{theme}.svg", button(label, ic, theme=theme, arrow=arrow))
    for name, (kicker, parts) in HEADINGS.items():
        for theme in THEMES:
            write(f"h/{name}-{theme}.svg", heading(kicker, parts, theme))
    write("quotes.svg", quotes_card())
    write("pilot.svg", pilot_card())
    write("principles.svg", principles_card())
