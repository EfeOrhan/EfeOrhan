#!/usr/bin/env python3
"""Builds the image parts of the EfeOrhan profile README (header banner, stats, streak, footer).
All other README content is plain Markdown.

  python3 scripts/build_profile.py            # everything (header needs Pillow + scripts/avatar.png)
  python3 scripts/build_profile.py --dynamic  # only stats + streak (stdlib only, used by the daily Action)
"""
import json, os, re, sys, urllib.request
from datetime import date, timedelta
from html import escape, unescape

USER = "EfeOrhan"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = 840
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"

# GitHub's own contribution greens
THEMES = {
    "dark":  dict(acc="#39d353", l3="#26a641", l2="#006d32", l1="#0e4429", empty="#161b22",
                  text="#e6edf3", dim="#8b949e", faint="#30363d", offop=0.08),
    "light": dict(acc="#1a7f37", l3="#30a14e", l2="#40c463", l1="#9be9a8", empty="#ebedf0",
                  text="#1f2328", dim="#656d76", faint="#d0d7de", offop=0.07),
}
BANNER = THEMES["dark"]  # the header is a dark banner in both modes

# ---------------------------------------------------------------- helpers
def svg(w, h, body, extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>text{{font-family:{MONO};}}'
            f'@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}.cur{{animation:blink 1.1s steps(1) infinite}}'
            f'{extra_css}</style>{body}</svg>\n')

def txt(x, y, s, fill, size=13, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')

def save(theme, name, content):
    d = os.path.join(ROOT, "assets", theme) if theme else os.path.join(ROOT, "assets")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), "w", encoding="utf-8") as f:
        f.write(content)

def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-builder"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read().decode("utf-8")
    return data if raw else json.loads(data)

# ---------------------------------------------------------------- pixel font (5x7)
FONT = {
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    " ": ["00000"] * 7,
}

def pixel_word(word, x0, y0, cell, t):
    out = []
    for i, ch in enumerate(word):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                x, y = x0 + (i * 6 + c) * cell, y0 + r * cell
                if bit == "1":
                    out.append(f'<rect class="px" style="animation-delay:{(i*6+c)*0.01:.2f}s" x="{x}" y="{y}" '
                               f'width="{cell-1.5}" height="{cell-1.5}" rx="1" fill="{t["acc"]}"/>')
                elif ch != " ":
                    out.append(f'<rect x="{x}" y="{y}" width="{cell-1.5}" height="{cell-1.5}" rx="1" '
                               f'fill="{t["acc"]}" opacity="{t["offop"]}"/>')
    return "".join(out)

# ---------------------------------------------------------------- header banner
def portrait_cells(gw=44, gh=52):
    from PIL import Image, ImageOps
    src = Image.open(os.path.join(ROOT, "scripts", "avatar.png")).convert("L")
    src = src.resize((460, 460)).crop((150, 115, 320, 315))
    src = ImageOps.autocontrast(src, cutoff=2)
    g = src.resize((gw, gh), Image.LANCZOS)
    cells = []
    for y in range(gh):
        for x in range(gw):
            v = g.getpixel((x, y)) / 255
            dx, dy = (x - gw / 2) / (gw / 2), (y - gh * 0.42) / (gh * 0.58)
            v *= min(1, max(0, 1 - (dx * dx + dy * dy) ** .5 * 0.9) * 1.6)
            cells.append((x, y, round(min(1, v ** 0.75 * 1.1), 2)))
    return gw, gh, cells

def build_header(cells):
    t = BANNER
    gw, gh, pts = cells
    cell, pad = 4.5, 22
    ph = gh * cell
    H = int(ph + pad * 2)
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="#0d1117" stroke="{t["faint"]}"/>']
    for x, y, v in pts:
        b.append(f'<rect x="{pad + x*cell:.1f}" y="{pad + y*cell:.1f}" width="{cell-1}" height="{cell-1}" '
                 f'fill="{t["acc"]}" opacity="{max(v, 0.05)}"/>')
    nx = pad + gw * cell + 40
    b.append(txt(nx, 62, "$ whoami", t["dim"], 13))
    b.append(pixel_word("EFE ORHAN", nx, 78, 9, t))
    y = 78 + 7 * 9 + 38
    b.append(txt(nx, y, "Software Engineering Student", t["text"], 19, 700))
    b.append(txt(nx, y + 26, "Python  ·  SQL  ·  Web Development  ·  LLMs", t["dim"], 13))
    b.append(f'<rect x="{nx}" y="{y + 56}" width="9" height="9" rx="1" fill="{t["acc"]}"/>')
    b.append(txt(nx + 17, y + 65, "İstinye University · İstanbul, Türkiye", t["text"], 13))
    b.append(f'<rect class="cur" x="{nx + 17 + 39*7.9}" y="{y + 54}" width="8" height="14" fill="{t["acc"]}"/>')
    css = "@keyframes on{from{opacity:0}to{opacity:1}}.px{opacity:0;animation:on .3s ease-out forwards}"
    return svg(W, H, "".join(b), css)

# ---------------------------------------------------------------- footer
def build_footer(t):
    css = ("@keyframes fill{from{width:0}to{width:600px}}.bar{animation:fill 2.6s steps(60) forwards}"
           "@keyframes show{to{opacity:1}}.done{opacity:0;animation:show .1s 2.7s forwards}")
    b = [txt(0, 18, "$", t["acc"], 13, 700), txt(16, 18, "git push origin main", t["text"], 13, 600),
         f'<rect x="0" y="32" width="600" height="8" rx="2" fill="{t["acc"]}" opacity="{t["offop"]*2}"/>',
         f'<rect class="bar" x="0" y="32" width="0" height="8" rx="2" fill="{t["acc"]}"/>',
         txt(W, 40, "everything up-to-date ✓", t["acc"], 12, 700, "end", 'class="done"')]
    return svg(W, 50, "".join(b), css)

# ---------------------------------------------------------------- dynamic data
def fetch_contributions():
    html = get(f"https://github.com/users/{USER}/contributions", raw=True)
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        cnt = re.match(r"(\d[\d,]*) contribution", unescape(m.group(2)).strip())
        tips[m.group(1)] = int(cnt.group(1).replace(",", "")) if cnt else 0
    days = []
    for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', html):
        days.append((date.fromisoformat(m.group(1)), tips.get(m.group(2), 0), int(m.group(3))))
    days.sort()
    return days

def fetch_stats():
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100")
    user = get(f"https://api.github.com/users/{USER}")
    langs = {}
    for r in repos:
        if r["fork"]:
            continue
        try:
            for k, v in get(r["languages_url"]).items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            pass
    try:
        prs = get(f"https://api.github.com/search/issues?q=author:{USER}+type:pr")["total_count"]
    except Exception:
        prs = 0
    return dict(repos=user["public_repos"], followers=user["followers"], prs=prs, langs=langs)

def streaks(days):
    longest = cur = 0
    for _, c, _ in days:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    seq = days[:-1] if days and days[-1][1] == 0 else days  # today may still be empty
    current = 0
    for _, c, _ in reversed(seq):
        if not c:
            break
        current += 1
    return current, longest

def build_stats(t, s, total, longest):
    b = []
    bars = [("contributions", total), ("repos", s["repos"]), ("pull requests", s["prs"]),
            ("followers", s["followers"]), ("best streak", longest)]
    mx = max(v for _, v in bars) or 1
    base, cell, colw, rows = 196, 9, 82, 14
    for i, (label, v) in enumerate(bars):
        x = 22 + i * colw
        n = max(1, round(rows * (v / mx) ** 0.55)) if v else 0
        for k in range(rows):
            y = base - (k + 1) * (cell + 2)
            for c in range(5):
                b.append(f'<rect x="{x + c*(cell+2)}" y="{y}" width="{cell}" height="{cell}" rx="1" '
                         f'fill="{t["acc"]}" opacity="{1 if k < n else t["offop"]}"/>')
        b.append(txt(x + 27, base - n * (cell + 2) - 8, f"{v:,}", t["text"], 14, 700, "middle"))
        b.append(txt(x + 27, base + 18, label, t["dim"], 11, anchor="middle"))
    langs = sorted(s["langs"].items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in langs) or 1
    top = langs[:4]
    if tot - sum(v for _, v in top) > 0:
        top.append(("Other", tot - sum(v for _, v in top)))
    shades = [t["acc"], t["l3"], t["l2"], t["l1"], t["faint"]]
    counts = [round(100 * v / tot) for _, v in top]
    if counts:
        counts[0] += 100 - sum(counts)
    gx, gy, gc = 470, 24, 15
    b.append(txt(gx, 14, "top languages", t["dim"], 11))
    idx = 0
    for li, cnt in enumerate(counts):
        for _ in range(cnt):
            r, c = divmod(idx, 10)
            b.append(f'<rect x="{gx + c*gc}" y="{gy + r*gc}" width="{gc-3}" height="{gc-3}" rx="2" fill="{shades[li]}"/>')
            idx += 1
    lx = gx + 10 * gc + 22
    for li, (name, v) in enumerate(top):
        y = gy + 14 + li * 27
        b.append(f'<rect x="{lx}" y="{y-10}" width="11" height="11" rx="2" fill="{shades[li]}"/>')
        b.append(txt(lx + 19, y, name, t["text"], 12.5))
        b.append(txt(W - 4, y, f"{100*v/tot:.1f}%", t["dim"], 12, anchor="end"))
    return svg(W, base + 28, "".join(b))

def build_activity(t, days, total, current, longest):
    b = []
    cell, gap = 12, 3
    x0, y0 = 34, 22
    if days:
        start = days[0][0] - timedelta(days=(days[0][0].weekday() + 1) % 7)
        lastm = None
        for d, c, lvl in days:
            wk, dow = (d - start).days // 7, (d.weekday() + 1) % 7
            x, y = x0 + wk * (cell + gap), y0 + dow * (cell + gap)
            fill = [t["empty"], t["l1"], t["l2"], t["l3"], t["acc"]][lvl]
            b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}"/>')
            if dow == 0 and d.month != lastm and d.day <= 7:
                b.append(txt(x, y0 - 8, d.strftime("%b"), t["dim"], 10))
                lastm = d.month
    for i, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(txt(0, y0 + i * (cell + gap) + 10, lab, t["dim"], 10))
    y = y0 + 7 * (cell + gap) + 28
    items = [(f"{total:,}", "contributions this year"), (f"{current} day" + ("" if current == 1 else "s"), "current streak"),
             (f"{longest} day" + ("" if longest == 1 else "s"), "longest streak")]
    for i, (v, k) in enumerate(items):
        x = i * 280
        b.append(f'<rect x="{x}" y="{y-10}" width="9" height="9" rx="1" fill="{t["acc"]}"/>')
        b.append(txt(x + 16, y - 1, v, t["text"], 13.5, 700))
        b.append(txt(x + 16 + len(v) * 8.4 + 8, y - 1, k, t["dim"], 11.5))
    return svg(W, y + 8, "".join(b))

# ---------------------------------------------------------------- main
def main():
    dynamic_only = "--dynamic" in sys.argv
    days = fetch_contributions()
    total = sum(c for _, c, _ in days)
    current, longest = streaks(days)
    stats = fetch_stats()
    for name, t in THEMES.items():
        save(name, "stats.svg", build_stats(t, stats, total, longest))
        save(name, "activity.svg", build_activity(t, days, total, current, longest))
        if not dynamic_only:
            save(name, "footer.svg", build_footer(t))
    if not dynamic_only:
        save(None, "header.svg", build_header(portrait_cells()))
    print(f"ok: {total} contributions, streak {current}/{longest}, {stats}")

if __name__ == "__main__":
    main()
