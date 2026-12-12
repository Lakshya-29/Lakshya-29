#!/usr/bin/env python3
"""Banner, badges, stats cards and footer wave for the profile README."""
import json, random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PINK, CYAN, VIOLET, ORANGE, WHITE, GREY, BG = "#FF5FD2", "#4DE1FF", "#8B5CF6", "#FB8C00", "#FFFFFF", "#A9B1C1", "#151822"


def t(x, y, s, size=13, fill=GREY, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>'


def write(name, w, h, body, bg=BG, border="#5A6072"):
    box = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="4" fill="{bg}" stroke="{border}"/>' if bg else ""
    (ROOT / "cards" / f"v8-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        "<style>text{font-family:'Segoe UI',Helvetica,Arial,sans-serif;font-weight:600}"
        ".f{animation:f 5s ease-in-out infinite}@keyframes f{50%{transform:translateY(-8px)}}"
        ".s{animation:s 3s ease-in-out infinite}@keyframes s{50%{opacity:.15}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f"{box}{body}</svg>\n", encoding="utf-8")


def banner():
    r = random.Random(29)
    b = ('<defs><linearGradient id="k" x2="0" y2="1"><stop stop-color="#140B3A"/><stop offset=".65" stop-color="#4B1785"/>'
         '<stop offset="1" stop-color="#C0268F"/></linearGradient><linearGradient id="p" x2="1" y2="1">'
         f'<stop stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/></linearGradient></defs>'
         '<rect width="840" height="280" fill="url(#k)"/>')
    b += "".join(f'<circle class="s" style="animation-delay:{r.random()*3:.1f}s" cx="{r.randrange(840)}" '
                 f'cy="{r.randrange(180)}" r="{r.choice((1,1.5,2))}" fill="#fff"/>' for _ in range(60))
    b += '<rect y="196" width="840" height="84" fill="#1B0B3B"/>'
    b += "".join(f'<path d="M{420+i*45} 196L{420+i*150} 280" stroke="{PINK}" opacity=".6"/>' for i in range(-10, 11))
    b += "".join(f'<path d="M0 {y}H840" stroke="{PINK}" opacity=".6"/>' for y in (196, 204, 216, 232, 252, 276))
    b += (f'<g class="f"><circle cx="112" cy="190" r="44" fill="url(#p)"/><ellipse cx="112" cy="190" rx="72" ry="14" '
          f'fill="none" stroke="{PINK}" stroke-width="4" transform="rotate(-14 112 190)"/></g>'
          f'<g class="f" style="animation-delay:-2s"><circle cx="738" cy="70" r="30" fill="#7C1FA8"/><ellipse cx="738" cy="70" '
          f'rx="52" ry="11" fill="none" stroke="{CYAN}" stroke-width="3" transform="rotate(-22 738 70)"/></g>')
    b += t(420, 100, "LAKSHYA AGARWAL", 50, WHITE, "middle", f'style="filter:drop-shadow(0 0 8px {PINK})"')
    b += t(420, 136, "Full-stack Developer", 28, "#FF9BE4", "middle", 'font-style="italic"')
    b += t(420, 172, "FULL-STACK  |  SECURITY  |  AI", 15, WHITE, "middle", 'letter-spacing="4"')
    write("banner", 840, 280, b, None)


def badges():
    for name, label, col, w in (("linkedin", "LINKEDIN", "#1877B5", 120), ("email", "EMAIL", "#D93A49", 100),
                                ("github", "GITHUB", "#24292F", 108)):
        write(name, w, 30, f'<rect width="{w}" height="30" fill="{col}"/>'
              + t(w / 2, 20, label, 12, WHITE, "middle", 'letter-spacing="1"'), None)


def load(name):
    p = ROOT / "data" / name
    return json.loads(p.read_text())["data"]["user"] if p.exists() else None


def cards():
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    cal = load("contributions.json")["contributionsCollection"]["contributionCalendar"]
    days = [(date.fromisoformat(d["date"]), d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    days = [x for x in days if x[0] <= today]
    total, run, longest = sum(c for _, c in days), 0, 0
    for i, (_, c) in enumerate(days):
        run = run + 1 if c else (run if i == len(days) - 1 else 0)
        longest = max(longest, run)

    b = "".join(f'<path d="M{x} 24V166" stroke="#5A6072"/>' for x in (140, 280))
    b += t(70, 92, total, 30, WHITE, "middle") + t(70, 120, "Total Contributions", 12, WHITE, "middle")
    b += t(70, 144, "last 12 months", 11, GREY, "middle")
    b += f'<circle cx="210" cy="78" r="40" fill="none" stroke="{ORANGE}" stroke-width="5"/>'
    b += t(210, 89, run, 30, WHITE, "middle") + t(210, 144, "Current Streak", 13, ORANGE, "middle")
    b += t(350, 92, longest, 30, WHITE, "middle") + t(350, 120, "Longest Streak", 12, WHITE, "middle")
    b += t(350, 144, "last 12 months", 11, GREY, "middle")
    write("streak", 420, 190, b)

    s = load("stats.json")
    b = t(22, 34, "# GitHub Stats", 16, WHITE)
    if s:
        repos = s["repositories"]["nodes"]
        rows = [("Total Stars Earned", sum(n["stargazerCount"] for n in repos)),
                ("Public Commits (1 year)", s["contributionsCollection"]["totalCommitContributions"]),
                ("Total PRs", s["pullRequests"]["totalCount"]), ("Total Issues", s["issues"]["totalCount"]),
                ("Contributed to", s["repositoriesContributedTo"]["totalCount"])]
        for i, (k, v) in enumerate(rows):
            b += t(22, 68 + i * 24, k + ":") + t(250, 68 + i * 24, v, fill=WHITE)
        b += f'<circle cx="345" cy="112" r="42" fill="none" stroke="{VIOLET}" stroke-width="6"/>'
        b += t(345, 116, s["repositories"]["totalCount"], 24, WHITE, "middle") + t(345, 134, "repos", 11, GREY, "middle")
    else:
        b += t(22, 100, "Appears after the first workflow run")
    write("stats", 410, 190, b)

    b = t(20, 32, "# Most Used Languages", 15, WHITE)
    sizes, colors = {}, {}
    for n in (s["repositories"]["nodes"] if s else []):
        for e in n["languages"]["edges"]:
            k = e["node"]["name"]
            sizes[k] = sizes.get(k, 0) + e["size"]
            colors[k] = e["node"]["color"] or GREY
    top = sorted(sizes, key=sizes.get, reverse=True)[:6]
    x, whole = 20, sum(sizes[k] for k in top) or 1
    for i, k in enumerate(top):
        w = 300 * sizes[k] / whole
        b += f'<rect x="{x:.1f}" y="52" width="{w:.1f}" height="8" fill="{colors[k]}"/>'
        x += w
        cx, cy = 26 + (i % 2) * 160, 90 + (i // 2) * 26
        b += f'<circle cx="{cx}" cy="{cy-4}" r="5" fill="{colors[k]}"/>' + t(cx + 12, cy, f"{k} {100*sizes[k]/whole:.1f}%", 11)
    if not top:
        b += t(20, 100, "Appears after the first workflow run")
    write("langs", 340, 180, b)

    weeks = [sum(c for _, c in days[i:i + 7]) for i in range(0, len(days), 7)]
    peak = max(weeks) or 1
    pts = " ".join(f"{215+i*245/max(1,len(weeks)-1):.1f},{150-v/peak*100:.1f}" for i, v in enumerate(weeks))
    b = t(20, 32, "Lakshya-29 (Lakshya Agarwal)", 15, "#FF6E8A")
    for i, line in enumerate((f"{total} contributions", "B.Tech IT, SKIT Jaipur", "Jaipur, India")):
        b += t(20, 70 + i * 26, line, 12, WHITE)
    b += f'<polygon points="215,150 {pts} 460,150" fill="#FF7B86"/><path d="M215 150H460" stroke="{GREY}"/>'
    b += t(215, 168, "12 months ago", 10) + t(460, 168, "today", 10, anchor="end")
    write("activity", 480, 180, b, "#1D1F31", "#1D1F31")


def wave():
    b = ('<defs><linearGradient id="g"><stop stop-color="#0E7C86"/><stop offset="1" stop-color="#B514B5"/></linearGradient></defs>'
         '<path d="M0 8C200 0 330 46 520 46S760 30 840 36V70H0Z" fill="url(#g)" opacity=".6"/>'
         '<path d="M0 34C190 20 340 62 560 52S760 46 840 48V70H0Z" fill="url(#g)"/>')
    write("wave", 840, 70, b, None)


banner(); badges(); cards(); wave()
