#!/usr/bin/env python3
"""Add a "Capability Wheel" button to every page of a capability-academy domain. Idempotent; safe to re-run.
 - Domain landing page: a pill button in the hero action row.
 - Inner pages that already carry the sla-hrnav bar: the wheel link is added as its first button.
 - Inner pages without the bar (CX): the bar is created (Wheel, Hub, All sectors).
Usage: python3 add-wheel-nav.py DOMAIN_ROOT "<Hub label>" "<aria label>" [--check]"""
import os, re, sys, glob
WHEEL = "https://nbnayak88.github.io/learning-township/"
LINK = f'<a href="{WHEEL}" class="sla-wheel">◎ Capability Wheel</a>'
BEGIN, END = "<!-- sla-hrnav:begin -->", "<!-- sla-hrnav:end -->"
STYLE = ("<style>@import url('https://fonts.googleapis.com/css2?family=Comfortaa:wght@700&display=swap');"
 ".sla-hrnav{all:initial;display:flex;flex-wrap:wrap;gap:8px;box-sizing:border-box;width:100%;padding:8px 12px;"
 "position:relative;z-index:2147483000}"
 ".sla-hrnav a{all:initial;box-sizing:border-box;display:inline-flex;align-items:center;min-height:36px;padding:6px 16px;"
 "border-radius:999px;border:2px solid #2E5A12;background:#fff;color:#2E5A12;cursor:pointer;"
 "font:700 14px/1.2 Comfortaa,system-ui,sans-serif}"
 ".sla-hrnav a:hover{background:#2E5A12;color:#fff}.sla-hrnav a:focus-visible{outline:3px solid #78B62E;outline-offset:2px}"
 "@media print{.sla-hrnav{display:none}}</style>")
REDIRECT = re.compile(r"http-equiv\s*=\s*[\"']?refresh", re.I)
BODY = re.compile(r"<body\b[^>]*>", re.I)
NAV = re.compile(r'(<nav class="sla-hrnav"[^>]*>)')
LCSS = ('<style id="sla-wheelbtn">.wheelbtn{display:inline-flex;align-items:center;gap:6px;background:#fff;color:#2E5A12;font-weight:700;'
        'text-decoration:none;border:2px solid #2E5A12;border-radius:12px;padding:8px 16px;font-size:clamp(12px,1.05vw,15px)}'
        '.wheelbtn:hover{background:#2E5A12;color:#fff}@media(max-width:760px){.wheelbtn{padding:6px 10px;font-size:11.5px}}</style>')

def main():
    root, hub, aria = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]; check = "--check" in sys.argv
    chg = {"landing": 0, "added": 0, "created": 0, "have": 0, "skipped": [] }
    # landing
    lp = os.path.join(root, "index.html"); s = open(lp, encoding="utf-8", newline="").read()
    if 'class="wheelbtn"' not in s:
        m = re.search(r'<div class="act">', s); assert m, lp
        s = s[:m.end()] + f'<a class="wheelbtn" href="{WHEEL}">◎ Capability Wheel</a>' + s[m.end():]
        s = s.replace("</head>", LCSS + "</head>", 1); chg["landing"] = 1
        if not check: open(lp, "w", encoding="utf-8", newline="").write(s)
    for p in sorted(glob.glob(os.path.join(root, "**", "*.html"), recursive=True)):
        if p == lp: continue
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        s = open(p, encoding="utf-8", newline="").read()
        if REDIRECT.search(s): chg["skipped"].append(rel + " (redirect)"); continue
        if 'class="sla-wheel"' in s: chg["have"] += 1; continue
        if BEGIN in s and NAV.search(s):
            out = NAV.sub(lambda m: m.group(1) + LINK, s, count=1); chg["added"] += 1
        else:
            top = rel.split("/")[0]
            if not re.match(r"^[A-Z]+\d\d-", top): chg["skipped"].append(rel + " (not in a stream)"); continue
            up = os.path.relpath(root, os.path.dirname(p)).replace(os.sep, "/")
            hubh = (up + "/index.html") if up != "." else "index.html"
            landing = os.path.relpath(os.path.join(root, top, "sectoral-case-studies", "index.html"), os.path.dirname(p)).replace(os.sep, "/")
            links = LINK + f'<a href="{hubh}">← {hub}</a>'
            tgt = os.path.normpath(os.path.join(root, top, "sectoral-case-studies", "index.html"))
            if tgt != os.path.normpath(p) and os.path.isfile(tgt):
                links += f'<a href="{landing}">All sectors</a>'
            blk = f'{BEGIN}{STYLE}<nav class="sla-hrnav" aria-label="{aria}">{links}</nav>{END}'
            m = BODY.search(s)
            if not m: chg["skipped"].append(rel + " (no body)"); continue
            out = s[:m.end()] + blk + s[m.end():]; chg["created"] += 1
        if not check: open(p, "w", encoding="utf-8", newline="").write(out)
    print(os.path.basename(root), {k: (v if k != "skipped" else len(v)) for k, v in chg.items()})
    for x in chg["skipped"][:6]: print("   skipped:", x)
main()
