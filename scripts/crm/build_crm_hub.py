#!/usr/bin/env python3
"""Build the CRM02 sectoral-case-studies hub from the HR02 hub shell."""
import glob, html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from crm_content import *
import build_crm_case as B
e = html.escape
t = open(glob.glob(os.path.join(B.HR_ROOT, "sectoral-case-studies", "index.html"))[0], encoding="utf-8").read()
pre = t[: t.index('<main id="main">')]
post = t[t.index("<footer>"):]
prod = B.ST[4]; CODE = B.CODE
pre = re.sub(r"<title>.*?</title>", f"<title>All sectoral case studies | {e(prod)} | SuccessLabs Academy</title>", pre, 1, flags=re.S)
pre = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="Hub of 11 World of Work sector case studies for {CODE}, {e(B.ST[3])}, on {e(prod)}.">', pre, 1)
pre = re.sub(r'<div class="ev">HR02 · [^<]*</div>', f'<div class="ev">{CODE} · {B.ST[3]} · Ultimate Bootcamp</div>', pre, 1)
lvblock = t[t.index("<!--sla-levels-->"): t.index("<!--/sla-levels-->") + len("<!--/sla-levels-->")]
lvblock = lvblock.replace("the basic words of hiring and integration", "the basic words of customer experience and integration")
cards = ""
for n, (key, S) in enumerate(SECTORS.items(), 1):
    key = B.skey(key)
    d = glob.glob(os.path.join(B.CRM_ROOT, key, "05-Ultimate", "bootcamp", "*", "index.html"))[0]
    folder = os.path.dirname(d)
    rel = "../" + os.path.relpath(folder, B.CRM_ROOT).replace(os.sep, "/") + "/"
    pre_ = S["prefix"]
    co = re.search(r"<h1>(.*?)<br>", open(d, encoding="utf-8").read()).group(1)
    wb = f"{rel}{pre_}-delivery-workbook.xlsx"
    res = (f'<a class="lime" href="https://nbnayak88.github.io/learning-township/lime12/#{S["lime"]}" rel="noopener">LIME 12 sector</a>'
           f'<a href="{rel}#requirements">Requirements</a><a href="{rel}business-requirements.csv" download>Requirements CSV</a>'
           f'<a href="{rel}ai-codex/{pre_}-ai-prompt-library.md">AI prompts</a><a href="{rel}ai-skills/{pre_}-ai-skill-library.zip" download>AI skills</a>')
    cards += (f'<div class="card"><span class="k">{n:02d} · GICS{n:02d}</span><b>{co}</b><small>{e(S["sector"])}</small><div class="cardacts"><div class="acts">'
              f'<a class="btn b2" href="{rel}">Open case →</a> <a class="btn b1" href="{wb}" download>Workbook</a></div>'
              f'<details class="res"><summary>More resources</summary><div class="rl">{res}</div></details></div></div>')
hero = (f'<main id="main"><section class="hero"><h1>All sectoral case studies<br><em>{e(prod)}</em></h1>'
        '<div class="ctas"><a class="btn b2" href="https://nbnayak88.github.io/learning-township/lime12/" rel="noopener">Open the LIME 12 dashboard</a><a class="btn b1" href="https://nbnayak88.github.io/learning-township/lime12/#cx" rel="noopener">Agentic CX domain</a><a class="btn b1" href="https://nbnayak88.github.io/learning-township/lime12/#application" rel="noopener">Application Architecture stream</a></div>'
        f'<details class="fold about"><summary>About this case pack</summary><p>Eleven World of Work sectors and eleven fictional enterprise cases, the same enterprises as the HR series. Every case carries the same standard pack: 34 personas (including stream-specific and AI-driven roles), 500 business requirements, 500 user stories, 506 test scripts, 12 AI agentic use cases, 60 AI prompts, an AI skill library and a delivery workbook with an SAP Activate plan. The deck, solution document and talent architecture are planned and not yet published. Requirements are generated from SAP standard behaviour and sector equivalents and are Illustrative.</p>'
        '<div class="tags"><span>11 sectors</span><span>11 cases</span><span>Stream-specific and AI-driven personas</span><span>Mapped to LIME 12</span><span>Proposed, not tenant-tested</span></div></details></section>'
        + lvblock + f'<div class="grid">{cards}</div></main>')
lv = ""
foot = re.sub(r"<footer>.*?</div></footer>", '<footer>All enterprises are fictional. Illustrative learning architecture, not a live SAP product. © SuccessLabs Academy.<div class="sla-soft"><div><b>Affirmation</b>I earn attention by respecting choice.</div><div><b>Visualization</b>I see every customer informed and in control.</div><div><b>Gratitude</b>I am grateful for those who trust us with their time.</div><div><b>Intention</b>Today I will make one message kinder and clearer.</div></div></footer>', post, 1, flags=re.S)
foot = re.sub(r'"l": "[^"]*"', '"l": "Customer engagement · Case studies"', foot, 1)
out = os.path.join(B.CRM_ROOT, "sectoral-case-studies")
os.makedirs(out, exist_ok=True)
page = pre + hero + lv + foot
low = page.lower()
for bad in ["smartrecruiters", "hiring", "candidate", "hr02", "talent acquisition"]:
    assert bad not in low, bad
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
print("hub built", len(page))
