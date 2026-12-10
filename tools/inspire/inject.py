#!/usr/bin/env python3
"""Add Field Book style inspiration to existing SuccessLabs pages. Safe to re-run.

Top: an English quote with author line (the daily header quote gets Dr. Niladri Bihari Nayak's author line;
pages without one get a quote band under the first heading).
Footer, in order: Sanskrit verse (different per page on the same day), then Intention, Affirmation,
Visualization, Gratitude (the page's own wording is kept where it has it), then the page's own footer line.

Usage: python3 inject.py --domain HR|CX [--landing path/index.html] page.html [page.html ...]
Run it again after any builder regenerates pages.
"""
import argparse, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import domains

E = lambda s: html.escape(str(s), quote=True)
ORDER = ("Intention", "Affirmation", "Visualization", "Gratitude")
CSS = (".sla-verse{margin:14px 0 0;padding:10px 12px;border-radius:10px;background:rgba(11,11,11,.62);color:#f1fbdc;line-height:1.45;text-align:center}"
       ".sla-verse b{display:block;font-family:'Noto Sans Devanagari',Comfortaa,sans-serif;font-size:17px;font-weight:600;color:#d9f5a8;margin-bottom:2px}"
       ".sla-verse span{font-size:13px}"
       ".sla-soft4{display:grid;grid-template-columns:repeat(4,1fr);gap:6px 14px;margin:10px 0 0;padding:8px 10px;border-radius:10px;background:rgba(11,11,11,.62);font-size:12px;line-height:1.4;color:#eaf8cf;text-align:left}"
       ".sla-soft4 b{display:block;font-weight:700;color:#C6EE74;letter-spacing:.03em}"
       ".sla-fine{margin:8px 0 0}"
       "body p.sla-lq{margin:10px 0!important;padding:8px 12px!important;border-left:4px solid #78B62E!important;background:#F9FCF2!important;border-radius:8px;color:#14361f!important;font-style:italic;font-size:15px!important;line-height:1.4;max-width:60em}"
       "body p.sla-lq b{display:block!important;font-style:normal;font-size:.78em;font-weight:700;color:#4f7a35!important;margin-top:2px}"
       "@media(max-width:760px){.sla-soft4{grid-template-columns:1fr 1fr;font-size:10.5px}.sla-verse b{font-size:14px}.sla-verse span{font-size:11px}}"
       "@media print{.sla-verse,.sla-verse b,.sla-soft4,.sla-soft4 b{color:#000;background:none}}")
LCSS = (".lq{margin:0;padding:6px 12px;border-left:4px solid #78B62E;background:#F9FCF2;border-radius:8px;color:#14361f;font-size:clamp(12px,min(1.25vw,2vh),16px);line-height:1.4}"
        ".lq span{font-style:italic}.lq b{display:block;font-size:.72em;font-weight:700;color:#4f7a35;margin-top:2px}"
        "footer{flex-wrap:wrap;align-items:stretch}footer .sla-verse{margin:0;padding:2px 0;background:none;text-align:left;flex:1 1 300px}"
        "footer .sla-soft4{margin:0;flex:2 1 520px;font-size:10.5px;line-height:1.3;padding:5px 8px;gap:2px 12px}"
        "@media(max-width:760px){.lq{font-size:11px;padding:4px 8px}.lq b{font-size:9px}footer .sla-verse{text-align:center;flex:none}footer .sla-soft4{flex:none;font-size:9px;gap:1px 8px;padding:4px 6px}}")
HEAD = '<link id="sla-dev-font" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@600&display=swap"><style id="sla-inspire">{css}</style>'
SOFT_RE = r'<div class="(?:sla-soft4|sla-soft|soft)">(?:\s*<div>.*?</div>)*\s*</div>'


def verse(D, off):
    s = D["shlokas"][off % len(D["shlokas"])]
    return (f'<p class="sla-verse" data-off="{off}" aria-label="Sanskrit verse of the day"><b lang="sa">{s[0]}</b>'
            f'<span>{E(s[2])} ({E(s[1])})</span></p>')


def soft(items):
    return '<div class="sla-soft4">' + "".join(f'<div><b>{k}</b>{items[k]}</div>' for k in ORDER) + '</div>'


def js(D):
    S = [[a, c, b] for a, b, c in D["shlokas"]]
    return ('<script id="sla-verse-js">(function(){var S=' + json.dumps(S, ensure_ascii=False)
            + ";var d=Math.floor((Date.now()+19800000)/864e5);document.querySelectorAll('.sla-verse').forEach(function(p){"
            "var x=S[(d+(+p.dataset.off||0))%S.length];p.querySelector('b').textContent=x[0];p.querySelector('span').textContent=x[1]+' ('+x[2]+')'})})();</script>")


def items_from(block, D):
    got = {k: v.strip() for k, v in re.findall(r'<b>(Intention|Affirmation|Visualization|Gratitude)</b>(.*?)</div>', block or "", re.S)}
    defaults = dict(zip(ORDER, D["ritual"]))
    return {k: got.get(k) or E(defaults[k]) for k in ORDER}


def set_head(t, landing):
    css = CSS + (LCSS if landing else "")
    blk = HEAD.format(css=css)
    t = re.sub(r'<link id="sla-dev-font"[^>]*><style id="sla-inspire">.*?</style>', lambda m: blk, t, count=1, flags=re.S)
    if 'id="sla-inspire"' not in t:
        if "</head>" in t:
            t = t.replace("</head>", blk + "</head>", 1)
        elif "</style>" in t:  # pages written without a head closing tag
            t = t.replace("</style>", "</style>" + blk, 1)
        else:
            t = re.sub(r"(<html[^>]*>)", lambda m: m.group(1) + blk, t, count=1)
    return t


def set_js(t, D):
    t = re.sub(r'<script id="sla-verse-js">.*?</script>', "", t, flags=re.S)
    i = t.rfind("</body>")
    return t[:i] + js(D) + t[i:] if i >= 0 else t + js(D)


def do_page(t, D, off):
    t = set_head(t, False)
    # top quote
    if "sla-day-quote" in t:
        t = re.sub(r'"” — [^"]*"', '"” — ' + domains.FN + '"', t)
    else:
        q = D["quotes"][off % len(D["quotes"])]
        band = f'<p class="sla-lq">&ldquo;{E(q[0])}&rdquo;<b>&mdash; {E(q[1])}</b></p>'
        if 'class="sla-lq"' in t:
            t = re.sub(r'<p class="sla-lq">.*?</p>', lambda m: band, t, count=1, flags=re.S)
        elif "</h1>" in t:
            t = t.replace("</h1>", "</h1>" + band, 1)
        else:
            t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + band, t, count=1)
    # footer
    ms = list(re.finditer(r"(<footer[^>]*>)(.*?)</footer>", t, re.S))
    if ms:
        m = ms[-1]
        inner = m.group(2)
        sb = re.search(SOFT_RE, inner, re.S)
        items = items_from(sb.group(0) if sb else "", D)
        fm = re.search(r'<p class="sla-fine">(.*?)</p>', inner, re.S)
        if fm:
            fine = fm.group(1)
        else:
            fine = re.sub(SOFT_RE, "", inner, flags=re.S)
            fine = re.sub(r'<p class="sla-verse".*?</p>', "", fine, flags=re.S).strip()
            pm = re.fullmatch(r"<p>(.*)</p>", fine, re.S)
            if pm and "<p" not in pm.group(1):
                fine = pm.group(1)
        new = m.group(1) + verse(D, off) + soft(items) + (f'<p class="sla-fine">{fine}</p>' if fine else "") + "</footer>"
        t = t[:m.start()] + new + t[m.end():]
    else:
        new = '<footer class="sla-ins-foot" style="padding:12px 16px">' + verse(D, off) + soft(items_from("", D)) + "</footer>"
        i = t.rfind("</body>")
        t = t[:i] + new + t[i:] if i >= 0 else t + new
    return set_js(t, D)


COVER = '<style id="sla-cover">.screen{{background:linear-gradient(135deg,{a},{b})}}.screen>.hero,.screen>main{{background:transparent}}.hero .brand,.hero .brand span,.hero .lead,.hero .lead strong,.hero .proof{{color:#0B2A14}}.hero h1{{color:#0B2A14}}.hero h1 em{{color:#0E4D2A}}footer{{background:linear-gradient(90deg,#56C79A,#E8F8FF);color:#0B2A14;border-top:1px solid rgba(14,77,42,.18)}}footer .sla-verse,footer .sla-verse span{{color:#0B2A14}}footer .sla-verse b{{color:#0E4D2A}}footer .sla-soft4{{background:rgba(255,255,255,.75);color:#14361f;box-shadow:0 2px 8px rgba(14,77,42,.08)}}footer .sla-soft4 b{{color:#1F7A55}}footer .credit,footer .credit a{{color:#0B2A14}}.brand{{color:#0B2A14}}.motto{{background:#0E4D2A;color:#fff}}.cta{{background:#0E4D2A;color:#fff;box-shadow:0 6px 16px rgba(14,77,42,.28)}}.cta:hover{{background:#1F7A55}}.lq{{border-left-color:#2E9E78;background:rgba(255,255,255,.85)}}.lq b{{color:#1F7A55}}main a{{border-left-color:#2E9E78;box-shadow:0 3px 10px rgba(14,77,42,.1)}}main small{{color:#1F7A55}}.photos img{{background:#CFEFE3}}:focus-visible{{outline-color:#0E4D2A}}</style>'


def do_landing(t, D):
    t = set_head(t, True)
    if D.get("cover"):
        cv = COVER.format(a=D["cover"][0], b=D["cover"][1])
        t = re.sub(r'<style id="sla-cover">.*?</style>', "", t, flags=re.S)
        t = t.replace("</head>", cv + "</head>", 1)
    q = D["quotes"][0]
    band = f'<p class="lq" id="lq"><span>&ldquo;{E(q[0])}&rdquo;</span><b>&mdash; {E(q[1])}</b></p>'
    if 'id="lq"' in t:
        t = re.sub(r'<p class="lq" id="lq">.*?</p>', lambda m: band, t, count=1, flags=re.S)
    else:
        t = t.replace('<p class="motto">', band + '<p class="motto">', 1)
    # replace the old single-shloka footer part and its script
    t = re.sub(r'<p class="shloka"[^>]*>.*?</p>', "", t, count=1, flags=re.S)
    t = re.sub(r"<script>\(\(\)=>\{const s=\[.*?getElementById\('sk'\).*?</script>", "", t, flags=re.S)
    t = re.sub(r'<p class="sla-verse".*?</p>' + r'|' + SOFT_RE, "", t, flags=re.S)
    t = t.replace("<footer>", "<footer>" + verse(D, 0) + soft(items_from("", D)), 1)
    # rotating landing quote
    qjs = ('<script id="sla-lq-js">(function(){var q=' + json.dumps(D["quotes"], ensure_ascii=False)
           + ";var x=q[Math.floor((Date.now()+19800000)/864e5)%q.length];var p=document.getElementById('lq');"
           "p.querySelector('span').textContent='\\u201c'+x[0]+'\\u201d';p.querySelector('b').textContent='\\u2014 '+x[1]})();</script>")
    t = re.sub(r'<script id="sla-lq-js">.*?</script>', "", t, flags=re.S)
    t = set_js(t, D)
    return t.replace('<script id="sla-verse-js">', qjs + '<script id="sla-verse-js">', 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", required=True, choices=["HR", "CX"])
    ap.add_argument("--landing")
    ap.add_argument("--offset-from", type=int, default=1, help="first page offset (landing is 0)")
    ap.add_argument("pages", nargs="*")
    a = ap.parse_args()
    D = getattr(domains, a.domain)
    n = 0
    if a.landing:
        t = open(a.landing, encoding="utf-8").read()
        open(a.landing, "w", encoding="utf-8").write(do_landing(t, D)); n += 1
    for i, p in enumerate(sorted(a.pages)):
        t = open(p, encoding="utf-8").read()
        if re.search(r'http-equiv="refresh"', t, re.I) or "<html" not in t.lower():
            continue
        new = do_page(t, D, a.offset_from + i)
        if new != t:
            open(p, "w", encoding="utf-8").write(new); n += 1
    print(a.domain, "pages changed", n)


if __name__ == "__main__":
    main()
