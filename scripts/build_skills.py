"""Build assets/skills.svg from the SKILLS list below.

Edit the list, then run:  python3 scripts/build_skills.py
Chip widths are computed for a monospace font, so layout holds across systems.
"""
from pathlib import Path
from xml.sax.saxutils import escape

# (label, core?, chips). Core rows are the positioning: cost, evals, LLM systems.
SKILLS = [
    ("AI cost & unit economics", True, [
        "Cost per successful outcome", "Model routing", "Prompt caching",
        "Context trimming", "Token & retry budgets", "Showback",
        "FinOps", "SaaS margin per tenant",
    ]),
    ("Evals & reliability", True, [
        "Golden eval sets", "Eval gates in CI", "LLM-as-judge, calibrated",
        "Regression testing", "Fallbacks & retries", "Latency budgets",
    ]),
    ("LLM systems", True, [
        "RAG", "Agents · LangGraph", "Tool calling", "MCP servers",
        "Structured outputs", "Amazon Bedrock", "OpenAI", "Anthropic",
    ]),
    ("Observability", False, [
        "LLM tracing", "LangSmith", "CloudWatch", "AWS Cost & Usage Report",
        "Bedrock invocation logs", "Cost dashboards",
    ]),
    ("Cloud & platform", False, [
        "AWS", "Terraform", "Docker", "Kubernetes", "GitHub Actions", "CI/CD",
    ]),
    ("Backend & data", False, [
        "Python", "FastAPI", "TypeScript", "Node.js", "PostgreSQL",
        "Redis", "Kafka", "Pinecone",
    ]),
    ("Delivery", False, [
        "Discovery & scoping", "Stakeholder work", "Written async updates",
        "Handover & docs",
    ]),
]

WIDTH = 1200
PAD_X = 40
LABEL_W = 250
CHIP_X0 = PAD_X + LABEL_W
CHIP_X1 = WIDTH - PAD_X
CHIP_H = 30
CHIP_GAP = 8
CHIP_PAD = 14
FONT = 13
CHAR_W = FONT * 0.61  # monospace advance, with a little slack
ROW_GAP = 22
TOP = 72

SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def chip_width(text: str) -> float:
    return round(len(text) * CHAR_W + CHIP_PAD * 2)


def build() -> str:
    body = []
    y = TOP
    for i, (label, core, chips) in enumerate(SKILLS):
        if i:
            body.append(f'<line x1="{PAD_X}" y1="{y - ROW_GAP / 2}" x2="{CHIP_X1}" y2="{y - ROW_GAP / 2}" stroke="#31302d"/>')
        label_fill = "#e0906f" if core else "#a09d96"
        marker = "#cc785c" if core else "#5f5d57"
        body.append(f'<rect x="{PAD_X}" y="{y + 9}" width="3" height="12" rx="1.5" fill="{marker}"/>')
        body.append(
            f'<text x="{PAD_X + 14}" y="{y + 20}" class="mono" font-size="12" '
            f'letter-spacing="1.2" fill="{label_fill}">{escape(label.upper())}</text>'
        )
        x, row_y = CHIP_X0, y
        for chip in chips:
            w = chip_width(chip)
            if x + w > CHIP_X1:
                x, row_y = CHIP_X0, row_y + CHIP_H + CHIP_GAP
            fill, stroke, text = (
                ("#3a2a22", "#cc785c", "#f0b49c") if core else ("#30302e", "#3a3936", "#d6d3cc")
            )
            body.append(
                f'<rect x="{x}" y="{row_y}" width="{w}" height="{CHIP_H}" rx="{CHIP_H / 2}" '
                f'fill="{fill}" stroke="{stroke}" stroke-opacity="{0.6 if core else 1}"/>'
            )
            body.append(
                f'<text x="{x + w / 2}" y="{row_y + 20}" text-anchor="middle" class="mono" '
                f'font-size="{FONT}" fill="{text}">{escape(chip)}</text>'
            )
            x += w + CHIP_GAP
        y = row_y + CHIP_H + ROW_GAP
    height = y + 14

    every = "; ".join(f"{label}: {', '.join(chips)}" for label, _, chips in SKILLS)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">
  <title id="title">Skills, grouped by the outcome they serve</title>
  <desc id="desc">{escape(every)}</desc>
  <defs>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
    </style>
    <clipPath id="frame"><rect width="{WIDTH}" height="{height}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{height}" fill="#262624"/>
        <text x="{PAD_X}" y="42" class="mono" font-size="13" fill="#a09d96">skills --by-outcome</text>
    <g class="mono" font-size="12" fill="#a09d96">
      <rect x="{CHIP_X1 - 204}" y="31" width="10" height="10" rx="5" fill="#3a2a22" stroke="#cc785c"/>
      <text x="{CHIP_X1 - 188}" y="41">core offer</text>
      <rect x="{CHIP_X1 - 96}" y="31" width="10" height="10" rx="5" fill="#30302e" stroke="#5f5d57"/>
      <text x="{CHIP_X1 - 80}" y="41">foundation</text>
    </g>
    {chr(10).join("    " + line for line in body).lstrip()}
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="18" fill="none" stroke="#3a3936"/>
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "skills.svg"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
