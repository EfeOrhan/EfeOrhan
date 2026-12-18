#!/usr/bin/env python3
"""Builds the SVG panels for the EfeOrhan profile README.

  python3 scripts/build_profile.py            # everything (portrait needs Pillow + scripts/avatar.png)
  python3 scripts/build_profile.py --dynamic  # only stats + activity (stdlib only, used by the daily Action)
"""
import hashlib, json, os, re, sys, urllib.request
from datetime import date, timedelta
from html import escape, unescape

USER = "EfeOrhan"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = 840
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark":  dict(red="#ff2b2b", red2="#b3121b", red3="#5c0c10", off="#ff2b2b", offop=0.07,
                  text="#e6e6e6", dim="#8b949e", faint="#30363d", empty="#161b22"),
    "light": dict(red="#d4101a", red2="#e85d63", red3="#f6c4c6", off="#d4101a", offop=0.06,
                  text="#1f2328", dim="#656d76", faint="#d0d7de", empty="#ebedf0"),
}

# ---------------------------------------------------------------- helpers
def svg(h, body, t, extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
            f'<style>text{{font-family:{MONO};}}'
            f'@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}.cur{{animation:blink 1.1s steps(1) infinite}}'
            f'{extra_css}</style>{body}</svg>\n')

def txt(x, y, s, fill, size=13, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')

def heading(x, y, title, cmd, t):
    return (f'<rect x="{x}" y="{y-11}" width="10" height="10" fill="{t["red"]}"/>'
            + txt(x + 18, y, title, t["text"], 15, 700)
            + txt(x + 26 + len(title) * 9.2, y, cmd, t["dim"], 12))

def save(theme, name, content):
    d = os.path.join(ROOT, "assets", theme)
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
}

def pixel_word(word, x0, y0, cell, t, delay0=0.0):
    out = []
    for i, ch in enumerate(word):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                x = x0 + (i * 6 + c) * cell
                y = y0 + r * cell
                if bit == "1":
                    out.append(f'<rect class="px" style="animation-delay:{delay0 + (i * 6 + c) * 0.012:.3f}s" '
                               f'x="{x}" y="{y}" width="{cell-2}" height="{cell-2}" rx="1" fill="{t["red"]}"/>')
                else:
                    out.append(f'<rect x="{x}" y="{y}" width="{cell-2}" height="{cell-2}" rx="1" '
                               f'fill="{t["off"]}" opacity="{t["offop"]}"/>')
    return "".join(out)

# ---------------------------------------------------------------- header
def portrait_cells():
    from PIL import Image, ImageOps, ImageDraw, ImageFilter
    gw, gh = 48, 56
    src = Image.open(os.path.join(ROOT, "scripts", "avatar.png")).convert("L")
    src = src.resize((460, 460)).crop((150, 115, 320, 315))
    src = ImageOps.autocontrast(src, cutoff=1)
    g = src.resize((gw, gh), Image.LANCZOS)
    S = 8
    m = Image.new("L", (gw * S, gh * S), 0)
    d = ImageDraw.Draw(m)
    sx, sy = gw / 170, gh / 200
    P = lambda x, y: (x * sx * S, y * sy * S)
    d.ellipse([*P(52, 30), *P(114, 128)], fill=255)
    d.rectangle([*P(66, 100), *P(102, 150)], fill=255)
    d.rounded_rectangle([*P(8, 135), *P(168, 215)], radius=40 * S * sx, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(10)).resize((gw, gh), Image.LANCZOS)
    cells = []
    for y in range(gh):
        for x in range(gw):
            v = g.getpixel((x, y)) / 255
            k = m.getpixel((x, y)) / 255
            v = (0.22 + 0.78 * v) * k
            if v > 0.04:
                cells.append((x, y, round(v, 2)))
    return gw, gh, cells

def build_header(t, cells):
    gw, gh, pts = cells
    cell = 5
    body = []
    px, py = 0, 14
    for x, y, v in pts:
        body.append(f'<rect x="{px + x*cell}" y="{py + y*cell}" width="{cell-1}" height="{cell-1}" '
                    f'fill="{t["red"]}" opacity="{v}"/>')
    nx = 290
    body.append(pixel_word("EFE", nx, 22, 18, t))
    body.append(pixel_word("ORHAN", nx, 160, 9, t, 0.25))
    body.append(txt(nx, 252, "Software Engineering student building with Python, SQL & LLMs", t["text"], 13, 600))
    body.append(f'<rect x="{nx}" y="263" width="8" height="8" fill="{t["red"]}"/>')
    body.append(txt(nx + 14, 271, "İstinye University · İstanbul, Türkiye", t["dim"], 12))
    body.append(f'<rect class="cur" x="{nx + 14 + 39*7.25}" y="261" width="8" height="12" fill="{t["red"]}"/>')
    css = ("@keyframes on{from{opacity:0}to{opacity:1}}"
           ".px{opacity:0;animation:on .25s ease-out forwards}")
    return svg(14 + gh * cell + 6, "".join(body), t, css)

# ---------------------------------------------------------------- about (git log --graph)
ABOUT = [
    ("HEAD -> main", "building SkillBridge: explainable CV-job matching with LLMs", "llm"),
    (None, "eval & testing: Hit@k, Recall@k, MRR + latency/cost benchmarks", "python"),
    (None, "shipped real-time chat moderation: INT8-quantized BERT, <50 ms/msg on CPU", "nlp"),
    (None, "business analyst for SWE307 inventory & order tracking", "react/node"),
    (None, "shuttle delay prediction with FalkorDB + Google Maps traffic", "graph-db"),
    (None, "focus: Python, SQL and web development", "focus"),
    (None, "foundations in C++ from academic studies", "c++"),
    (None, "init: Software Engineering student @ İstinye University", "istanbul"),
]

def build_about(t):
    body = [heading(0, 24, "about", "git log --graph --oneline", t)]
    y0, step = 62, 30
    n = len(ABOUT)
    body.append(f'<line x1="14" y1="{y0}" x2="14" y2="{y0 + (n-1)*step}" stroke="{t["red"]}" stroke-width="2"/>')
    for i, (ref, msg, tag) in enumerate(ABOUT):
        y = y0 + i * step
        h = hashlib.sha1(msg.encode()).hexdigest()[:7]
        body.append(f'<rect x="9" y="{y-5}" width="10" height="10" fill="{t["red"] if i == 0 else "none"}" '
                    f'stroke="{t["red"]}" stroke-width="2"/>')
        x = 34
        body.append(txt(x, y + 4, h, t["dim"], 12)); x += 66
        if ref:
            body.append(txt(x, y + 4, f"({ref})", t["red"], 12, 700)); x += 112
        body.append(txt(x, y + 4, msg, t["text"], 12.5))
        body.append(txt(W - 4, y + 4, tag, t["dim"], 11, anchor="end"))
    return svg(y0 + (n-1)*step + 22, "".join(body), t)

# ---------------------------------------------------------------- simple section headings
def build_heading(t, title, cmd):
    return svg(36, heading(0, 24, title, cmd, t), t)

# ---------------------------------------------------------------- projects
PROJECTS = [
    ("skillbridge", "SWE015 · team of 7",
     ["Explainable CV-job matching: BM25 + SBERT/FAISS +", "cross-encoder fused by RRF, explained by Gemini."],
     ["Python", "PyTorch", "FAISS", "Streamlit"]),
    ("chat-moderation", "SWE015 · use case 4",
     ["Live gaming-chat moderator on CPU-only hardware:", "INT8-quantized BERT within a 50 ms budget."],
     ["Python", "BERT", "PyTorch", "word2vec"]),
    ("swe307-stock-tracker", "SWE307 · business analyst",
     ["Stock, supplier & purchase-order tracking app.", "Requirements, use cases, diagrams, QR labels."],
     ["React", "Node.js", "Prisma", "PostgreSQL"]),
    ("shuttle-prediction", "graph db · live traffic",
     ["Predicts shuttle delays from Google Maps traffic,", "passenger density and routes in FalkorDB."],
     ["Python", "FalkorDB", "Google Maps", "Redis"]),
]

def build_card(t, p):
    name, meta, lines, tags = p
    cw, ch = 410, 150
    b = [f'<rect x="1" y="1" width="{cw-2}" height="{ch-2}" fill="none" stroke="{t["faint"]}"/>',
         f'<rect x="1" y="1" width="3" height="{ch-2}" fill="{t["red"]}"/>',
         f'<rect x="18" y="20" width="10" height="12" fill="none" stroke="{t["dim"]}" stroke-width="1.5"/>',
         txt(36, 31, name, t["red"], 14, 700),
         txt(cw - 16, 31, meta, t["dim"], 10.5, anchor="end")]
    for i, l in enumerate(lines):
        b.append(txt(18, 62 + i * 19, l, t["text"], 11.5))
    x = 18
    for tag in tags:
        b.append(f'<rect x="{x}" y="118" width="8" height="8" fill="{t["red"]}"/>')
        b.append(txt(x + 13, 126, tag, t["dim"], 11))
        x += 13 + len(tag) * 7 + 18
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}">'
            f'<style>text{{font-family:{MONO};}}</style>{"".join(b)}</svg>\n')

# ---------------------------------------------------------------- footer
def build_footer(t):
    css = ("@keyframes fill{from{width:0}to{width:620px}}.bar{animation:fill 2.6s steps(62) forwards}"
           "@keyframes show{to{opacity:1}}.done{opacity:0;animation:show .1s 2.7s forwards}")
    b = [txt(0, 20, "$", t["red"], 13, 700), txt(16, 20, "git push origin main", t["text"], 13, 600),
         txt(0, 42, "Writing objects: 100% — thanks for visiting!", t["dim"], 12),
         f'<rect x="0" y="54" width="620" height="10" fill="{t["red"]}" opacity="{t["offop"]*2}"/>',
         f'<rect class="bar" x="0" y="54" width="0" height="10" fill="{t["red"]}"/>',
         txt(W, 63, "everything up-to-date", t["red"], 11, 700, "end", 'class="done"')]
    return svg(76, "".join(b), t, css)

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
    own = [r for r in repos if not r["fork"]]
    langs = {}
    for r in own:
        try:
            for k, v in get(r["languages_url"]).items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            pass
    def search(q):
        try:
            return get(f"https://api.github.com/search/issues?q={q}")["total_count"]
        except Exception:
            return 0
    return dict(repos=user["public_repos"], stars=sum(r["stargazers_count"] for r in repos),
                followers=user["followers"], prs=search(f"author:{USER}+type:pr"), langs=langs)

def streaks(days):
    longest = cur = 0
    for _, c, _ in days:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    current = 0
    seq = list(days)
    if seq and seq[-1][1] == 0:  # today may still be empty
        seq = seq[:-1]
    for _, c, _ in reversed(seq):
        if not c:
            break
        current += 1
    return current, longest

def build_stats(t, s, total, longest):
    b = [heading(0, 24, "stats", "gh api /users/efeorhan | jq", t)]
    bars = [("contribs", total), ("repos", s["repos"]), ("PRs", s["prs"]),
            ("followers", s["followers"]), ("max streak", longest)]
    mx = max(v for _, v in bars) or 1
    base, cell, colw = 228, 9, 78
    for i, (label, v) in enumerate(bars):
        x = 6 + i * colw
        n = max(1, round(15 * (v / mx) ** 0.55)) if v else 0
        for k in range(15):
            y = base - (k + 1) * (cell + 2)
            on = k < n
            for c in range(5):
                b.append(f'<rect x="{x + c*(cell+2)}" y="{y}" width="{cell}" height="{cell}" '
                         f'fill="{t["red"]}" opacity="{1 if on else t["offop"]}"/>')
        b.append(txt(x + 27, base - n * (cell + 2) - 8, f"{v:,}", t["text"], 13, 700, "middle"))
        b.append(txt(x + 27, base + 18, label, t["dim"], 11, anchor="middle"))
    # languages waffle
    langs = sorted(s["langs"].items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in langs) or 1
    top = langs[:4]
    other = tot - sum(v for _, v in top)
    if other > 0:
        top.append(("Other", other))
    shades = [t["red"], t["red2"], t["red3"], t["dim"], t["faint"]]
    counts = [round(100 * v / tot) for _, v in top]
    if counts:
        counts[0] += 100 - sum(counts)
    gx, gy, gc = 440, 56, 15
    b.append(txt(gx, 46, "languages", t["dim"], 11))
    idx = 0
    for li, cnt in enumerate(counts):
        for _ in range(cnt):
            r, c = divmod(idx, 10)
            b.append(f'<rect x="{gx + c*gc}" y="{gy + r*gc}" width="{gc-3}" height="{gc-3}" fill="{shades[li]}"/>')
            idx += 1
    lx = gx + 10 * gc + 22
    for li, (name, v) in enumerate(top):
        y = gy + 12 + li * 26
        b.append(f'<rect x="{lx}" y="{y-9}" width="10" height="10" fill="{shades[li]}"/>')
        b.append(txt(lx + 18, y, name, t["text"], 12))
        b.append(txt(W - 4, y, f"{100*v/tot:.1f}%", t["dim"], 12, anchor="end"))
    return svg(base + 30, "".join(b), t)

def build_activity(t, days, total, current, longest):
    b = [heading(0, 24, "streak", "git log --since='1 year ago' --format=%ad", t)]
    cell, gap = 12, 3
    x0, y0 = 34, 66
    if days:
        start = days[0][0] - timedelta(days=(days[0][0].weekday() + 1) % 7)
        lastm = None
        for d, c, lvl in days:
            wk = (d - start).days // 7
            dow = (d.weekday() + 1) % 7
            x, y = x0 + wk * (cell + gap), y0 + dow * (cell + gap)
            fill = [t["empty"], t["red3"], t["red2"], t["red"], t["red"]][lvl]
            op = 0.75 if lvl == 3 else 1
            b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}" opacity="{op}"/>')
            if dow == 0 and d.month != lastm and d.day <= 7:
                b.append(txt(x, y0 - 8, d.strftime("%b"), t["dim"], 10))
                lastm = d.month
    for i, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(txt(0, y0 + i * (cell + gap) + 10, lab, t["dim"], 10))
    y = y0 + 7 * (cell + gap) + 26
    items = [("contributions / year", f"{total:,}"), ("current streak", f"{current} days"),
             ("longest streak", f"{longest} days")]
    for i, (k, v) in enumerate(items):
        x = i * 280
        b.append(f'<rect x="{x}" y="{y-10}" width="8" height="8" fill="{t["red"]}"/>')
        b.append(txt(x + 14, y - 2, v, t["text"], 13, 700))
        b.append(txt(x + 14 + len(v) * 8.2 + 8, y - 2, k, t["dim"], 11.5))
    return svg(y + 8, "".join(b), t)

# ---------------------------------------------------------------- main
def main():
    dynamic_only = "--dynamic" in sys.argv
    days = fetch_contributions()
    total = sum(c for _, c, _ in days)
    current, longest = streaks(days)
    stats = fetch_stats()
    cells = None if dynamic_only else portrait_cells()
    for name, t in THEMES.items():
        save(name, "stats.svg", build_stats(t, stats, total, longest))
        save(name, "activity.svg", build_activity(t, days, total, current, longest))
        if dynamic_only:
            continue
        save(name, "header.svg", build_header(t, cells))
        save(name, "about.svg", build_about(t))
        save(name, "stack.svg", build_heading(t, "stack", "ls ~/stack | wc -l  # 14"))
        save(name, "projects.svg", build_heading(t, "projects", "gh repo list --pinned"))
        save(name, "connect.svg", build_heading(t, "connect", "cat ~/.contact"))
        save(name, "footer.svg", build_footer(t))
        for p in PROJECTS:
            save(name, f"card-{p[0]}.svg", build_card(t, p))
    print(f"ok: {total} contributions, streak {current}/{longest}, {stats}")

if __name__ == "__main__":
    main()
