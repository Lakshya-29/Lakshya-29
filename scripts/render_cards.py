#!/usr/bin/env python3
"""Render the profile README cards as self-contained animated SVGs.

    python scripts/render_cards.py                      -> cards/*.svg
    STATIC=1 python scripts/render_cards.py             -> preview/ (final frame, plus index.html)
    STATIC=1 SAMPLE=1 python scripts/render_cards.py    -> preview with made-up, labelled data
"""
import base64, json, os, random, subprocess, tempfile, textwrap
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- edit me
NAME = "Lakshya Agarwal"
ABOUT = "B.Tech IT student at SKIT Jaipur building full-stack software, with an eye on security and AI."
REPOS_URL = "https://github.com/Lakshya-29?tab=repositories"
TILES = [  # slug, label, subtitle, link
    ("projects", "Projects", "see the code", REPOS_URL),
    ("linkedin", "LinkedIn", "let's connect", "https://www.linkedin.com/in/lakshya-agarwal-ghost/"),
    ("email", "Email", "say hello", "mailto:lakshyaagarwal29@gmail.com"),
]
REPOS = [
    {"slug": "papermind", "name": "PaperMind", "url": "https://github.com/parijain1705/PaperMind",
     "desc": "Research platform for working with academic papers through structured summaries, "
             "annotations and research workflows.",
     "tags": ["Next.js", "TypeScript", "Prisma", "PostgreSQL", "Groq"]},
    {"slug": "medisense", "name": "MediSense", "url": REPOS_URL,
     "desc": "Healthcare project exploring a personal digital health shadow for symptom-based analysis.",
     "tags": ["Python", "Flask", "HTML", "CSS", "JavaScript"]},
    {"slug": "birdclef", "name": "BirdCLEF Audio Classification", "url": REPOS_URL,
     "desc": "Machine learning project that identifies bird species from environmental audio recordings.",
     "tags": ["Python", "Audio Processing", "Feature Extraction"]},
]
BG, TILE, BORDER = "#0D1117", "#161B22", "#312E81"
INDIGO, VIOLET, BRIGHT, BLUE = "#4C1D95", "#6D28D9", "#A78BFA", "#2563EB"
TEXT, WHITE = "#C9D1D9", "#FFFFFF"
LEVELS = {"NONE": TILE, "FIRST_QUARTILE": "#312E81", "SECOND_QUARTILE": "#5B21B6",
          "THIRD_QUARTILE": "#7C3AED", "FOURTH_QUARTILE": BRIGHT}
# ------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
STATIC = os.environ.get("STATIC") == "1"
SAMPLE = STATIC and os.environ.get("SAMPLE") == "1"   # never written to cards/
OUT = ROOT / ("preview" if STATIC else "cards")
IST = timezone(timedelta(hours=5, minutes=30))
CHAR = 0.62  # Fira Code advance width, in em

CSS = """
text{font-family:'FC',monospace;font-weight:500}
.b{font-weight:700}
.rise{animation:rise .7s ease-out both}
.fade{animation:fade .5s ease-out both}
.grow{animation:grow .7s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:50% 100%}
.draw{stroke-dasharray:100;animation:draw 1s ease-out both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}
@keyframes fade{from{opacity:0}}
@keyframes grow{from{transform:scaleY(0)}}
@keyframes draw{from{stroke-dashoffset:100}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def anim(kind, delay):
    """Class and delay for an animated element. The un-animated state is the final frame."""
    return "" if STATIC else f' class="{kind}" style="animation-delay:{delay:.2f}s"'


def text(x, y, s, size, fill=TEXT, bold=False, anchor="start"):
    cls = ' class="b"' if bold else ""
    return (f'<text{cls} x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def group(body, kind, delay):
    return f"<g{anim(kind, delay)}>{body}</g>"


def font_face(weight, chars):
    src = ROOT / "fonts" / f"FiraCode-{'Bold' if weight == 700 else 'Medium'}.ttf"
    with tempfile.TemporaryDirectory() as tmp:
        txt, out = Path(tmp, "t.txt"), Path(tmp, "f.woff")
        txt.write_text(chars, encoding="utf-8")
        subprocess.run(["pyftsubset", str(src), f"--text-file={txt}", "--flavor=woff",
                        "--layout-features=", f"--output-file={out}"], check=True)
        data = base64.b64encode(out.read_bytes()).decode()
    return (f"@font-face{{font-family:'FC';font-weight:{weight};"
            f"src:url(data:font/woff;base64,{data}) format('woff')}}")


def write(slug, w, h, title, body):
    if SAMPLE and slug in ("activity", "graph"):
        body += text(w - 24, 38, "SAMPLE DATA", 11, "#F59E0B", True, "end")
    chars = "".join(sorted(set(
        "".join(part.split("<")[0] for part in body.split(">"))
        .replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))))
    css = font_face(500, chars) + font_face(700, chars) + CSS
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">'
           f"<title>{escape(title)}</title><style>{css}</style>"
           f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{BORDER}"/>'
           f"{body}</svg>\n")
    (OUT / f"{slug}.svg").write_text(svg, encoding="utf-8")


def portrait():
    for name, mime in (("portrait.jpg", "jpeg"), ("portrait.png", "png")):
        p = ROOT / "assets" / name
        if p.exists():
            return f"data:image/{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def hero():
    img = portrait()
    lines = textwrap.wrap(ABOUT, 50 if img else 70)
    body = (f'<defs><linearGradient id="g"><stop stop-color="{BORDER}"/><stop offset=".5" stop-color="{VIOLET}"/>'
            f'<stop offset="1" stop-color="{BLUE}"/></linearGradient></defs>')
    body += group(text(36, 52, "$ whoami", 15, BRIGHT), "fade", 0)
    body += group(text(36, 106, NAME, 42, WHITE, True), "rise", .15)
    body += f'<path d="M36 126H420" stroke="url(#g)" stroke-width="4" pathLength="100"{anim("draw", .4)}/>'
    for i, line in enumerate(lines):
        body += group(text(36, 162 + i * 26, line, 16), "rise", .55 + i * .12)
    if img:
        body += group(f'<clipPath id="c"><circle cx="720" cy="110" r="72"/></clipPath>'
                      f'<image href="{img}" x="648" y="38" width="144" height="144" clip-path="url(#c)" '
                      f'preserveAspectRatio="xMidYMid slice"/><circle cx="720" cy="110" r="76" fill="none" '
                      f'stroke="url(#g)" stroke-width="4"/>', "fade", .3)
    write("hero", 840, 220, f"{NAME}. {ABOUT}", body)


def tiles():
    for i, (slug, label, sub, _) in enumerate(TILES):
        inner = (f'<rect x="20" y="20" width="36" height="5" rx="2.5" fill="{[VIOLET, BLUE, BRIGHT][i % 3]}"/>'
                 + text(20, 66, label, 24, WHITE, True) + text(20, 96, sub, 14)
                 + text(248, 68, "↗", 24, BRIGHT, anchor="end"))
        write(slug, 270, 120, f"{label}: {sub}", group(inner, "rise", .9 + i * .15))


def repos():
    for i, r in enumerate(REPOS):
        d = 2.5 + i * .3
        body = f'<rect x="0" y="24" width="4" height="48" fill="{VIOLET}"{anim("grow", d)}/>'
        body += group(text(28, 46, r["name"], 22, WHITE, True) + text(812, 46, "↗", 22, BRIGHT, anchor="end"),
                      "rise", d)
        lines = textwrap.wrap(r["desc"], int(784 / (15 * CHAR)))
        body += group("".join(text(28, 78 + n * 23, s, 15) for n, s in enumerate(lines)), "rise", d + .1)
        x, y, chips = 28, 78 + len(lines) * 23, ""
        for tag in r["tags"]:
            width = round(len(tag) * 13 * CHAR + 22)
            chips += (f'<rect x="{x}" y="{y}" width="{width}" height="26" rx="13" fill="{TILE}" stroke="{INDIGO}"/>'
                      + text(x + width / 2, y + 18, tag, 13, BRIGHT, anchor="middle"))
            x += width + 8
        body += group(chips, "fade", d + .25)
        write(f"repo-{r['slug']}", 840, y + 46, f"{r['name']}: {r['desc']}", body)


def month_starts(today):
    """First day of each of the last 12 calendar months, oldest first."""
    n = today.year * 12 + today.month - 1
    return [date((n - k) // 12, (n - k) % 12 + 1, 1) for k in range(11, -1, -1)]


def load_days(today):
    """{date: (count, level)} from the Action's GraphQL response, or None before the first run."""
    start = month_starts(today)[0]
    if SAMPLE:
        rng, out, d = random.Random(29), {}, start
        names = list(LEVELS)
        while d <= today:
            level = rng.choice([0, 0, 0, 1, 1, 2, 3, 4])
            out[d] = (level * 3 and level * 3 - rng.randrange(3), names[level])
            d += timedelta(1)
        return out
    path = Path(os.environ.get("DATA", ROOT / "data" / "contributions.json"))
    if not path.exists():
        return None
    weeks = json.loads(path.read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    out = {}
    for week in weeks:
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            if start <= d <= today:
                out[d] = (day["contributionCount"], day["contributionLevel"])
    return out


def stats(days, today):
    count = lambda d: days.get(d, (0,))[0]
    start = month_starts(today)[0]
    d = today if count(today) else today - timedelta(1)  # today isn't over yet
    streak = 0
    while count(d):
        streak, d = streak + 1, d - timedelta(1)
    active = [k for k in days if count(k)]
    best = max(active, key=lambda k: (count(k), k)) if active else None
    months = [sum(c for k, (c, _) in days.items() if (k.year, k.month) == (m.year, m.month))
              for m in month_starts(today)]
    return {"streak": f"{streak}+" if d < start else str(streak), "active": len(active),
            "best": best, "best_count": count(best) if best else 0, "months": months}


def activity(days, today):
    body = group(text(28, 40, "Contributions per month", 20, WHITE, True), "rise", 1.4)
    s = stats(days, today) if days is not None else None
    boxes = [("current streak", f"{s['streak']} {'day' if s['streak'] == '1' else 'days'}" if s else "–", ""),
             ("active days", str(s["active"]) if s else "–", "last 12 months"),
             ("busiest day", str(s["best_count"]) if s and s["best"] else "–",
              f"{s['best']:%d %b %Y}" if s and s["best"] else "")]
    for i, (label, value, note) in enumerate(boxes):
        x = 28 + i * 265
        box = (f'<rect x="{x}" y="60" width="254" height="72" rx="10" fill="{TILE}"/>'
               + text(x + 14, 82, label, 12) + text(x + 14, 117, value, 28, BRIGHT, True)
               + text(x + 240, 117, note, 11, anchor="end"))
        body += group(box, "rise", 1.55 + i * .12)
    months = s["months"] if s else [0] * 12
    top = max(months) or 1
    for i, (m, v) in enumerate(zip(month_starts(today), months)):
        x = 36 + i * 65
        h = max(3, round(v / top * 110))
        body += (f'<rect x="{x}" y="{282-h}" width="44" height="{h}" rx="4" '
                 f'fill="{BRIGHT if i == 11 else VIOLET}"{anim("grow", 1.8 + i * .05)}/>')
        body += text(x + 22, 302, f"{m:%b}", 12, anchor="middle")
        if s:
            body += group(text(x + 22, 275 - h, str(v), 12, WHITE, anchor="middle"), "fade", 2.2 + i * .05)
    if not s:
        body += text(420, 215, "waiting for the first Action run", 14, BRIGHT, anchor="middle")
    title = ("Contribution stats: waiting for the first Action run" if not s else
             f"Current streak {s['streak']} days, {s['active']} active days, busiest day "
             f"{s['best_count']} contributions. Per month: {', '.join(map(str, months))}")
    write("activity", 840, 320, title, body)


def graph(days, today):
    start = month_starts(today)[0]
    first = start - timedelta((start.weekday() + 1) % 7)  # weeks begin on Sunday
    cols = {}
    d = start
    while d <= today:
        col, row = divmod((d - first).days, 7)
        level = (days or {}).get(d, (0, "NONE"))[1]
        cols.setdefault(col, "")
        cols[col] += f'<rect x="{23+col*15}" y="{62+row*15}" width="12" height="12" rx="3" fill="{LEVELS[level]}"/>'
        d += timedelta(1)
    total = sum(c for c, _ in (days or {}).values())
    head = (f"{total} contributions in the last 12 months" if days is not None
            else "Contribution graph · waiting for the first Action run")
    body = group(text(23, 38, head, 18, WHITE, True), "rise", 3.4)
    body += "".join(group(cells, "fade", 3.6 + col * .02) for col, cells in cols.items())
    body += text(23, 190, "Less", 11)
    body += "".join(f'<rect x="{58+i*15}" y="180" width="12" height="12" rx="3" fill="{c}"/>'
                    for i, c in enumerate(LEVELS.values()))
    body += text(137, 190, "More", 11)
    write("graph", 840, 206, head, body)


def preview_page():
    img = lambda slug, w="100%": f'<img src="{slug}.svg" width="{w}">'
    rows = [img("hero"), " ".join(img(t[0], "32.5%") for t in TILES), img("activity")]
    rows += [img(f"repo-{r['slug']}") for r in REPOS] + [img("graph")]
    (OUT / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>README preview</title>'
        '<body style="background:#0d1117;max-width:846px;margin:24px auto">'
        + "".join(f"<p>{r}</p>" for r in rows), encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    today = datetime.now(IST).date()
    days = load_days(today)
    hero()
    tiles()
    activity(days, today)
    repos()
    graph(days, today)
    if STATIC:
        preview_page()
    print(f"wrote cards to {OUT}")


if __name__ == "__main__":
    main()
