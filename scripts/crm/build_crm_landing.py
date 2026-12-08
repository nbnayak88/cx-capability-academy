"""Builds the CRM/CX root landing page (index.html) as a single no-scroll screen,
matching the HR hub. Styling and shlokas are read from scripts/build_hr_landing.py.
Run from repo root: python3 scripts/crm/build_crm_landing.py"""
import ast, glob, html, json, os, re

ROOT = glob.glob("02-CRM-*")[0]
LOGO = re.search(r'<img src="(data:[^"]+)"', open(glob.glob(ROOT + "/CRM04-*/sectoral-case-studies/index.html")[0]).read()).group(1)
HR = {n.targets[0].id: n.value for n in ast.parse(open("scripts/build_hr_landing.py", encoding="utf-8").read()).body
      if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
CSS, SHLOKAS, WEBINAR = (ast.literal_eval(HR[k]) for k in ("CSS", "SHLOKAS", "WEBINAR"))
# stream code (folder only, never shown), plain-language title, what it means, SAP product
S = [
("CRM01","Customer Profiles","One trusted identity","Customer Data Cloud"),
("CRM02","Marketing","Reach people in time","Engagement Cloud"),
("CRM03","Sales","Win more deals","Sales Cloud"),
("CRM04","Online Shopping","Make buying easy","Commerce Cloud"),
("CRM05","Customer Service","Solve problems fast","Service Cloud"),
("CRM06","Customer Feedback","Listen, then act","Qualtrics CX"),
("CRM07","Subscriptions","Bill right, on time","BRIM"),
("CRM08","Orders & Delivery","Keep every promise","SD & Order Management"),
("CRM09","Customer Insights","Decide with data","Analytics Cloud & Databricks"),
("CRM10","Portals & Apps","Easy self-service","SAP Build & Work Zone"),
("CRM11","AI for CX","Put Joule to work","Business AI & Joule"),
("CRM12","Connected Systems","Make CX data flow","Integration Suite"),
]
# free Unsplash photos: id, alt text
PHOTOS = [
("photo-1626863905121-3b0c0ed7b94c","Two women wearing headsets in a bright office"),
("photo-1763272594094-946e5be3ccbe","Two baristas smiling behind a counter"),
("photo-1521790797524-b2497295b8a0","Two people shaking hands"),
]
e = html.escape
tiles = []
for code, title, benefit, product in S:
    found = glob.glob(f"{ROOT}/{code}-*/sectoral-case-studies/index.html")
    assert len(found) == 1, f"{code}: expected one case hub, found {found}"
    folder = os.path.basename(os.path.dirname(os.path.dirname(found[0])))
    tiles.append(f'<a href="{e(folder)}/sectoral-case-studies/"><b>{e(title)}</b><span>{e(benefit)}</span><small>{e(product)}</small></a>')
img = "".join(f'<img src="https://images.unsplash.com/{i}?auto=format&amp;fit=crop&amp;crop=faces&amp;w=800&amp;q=75" alt="{e(alt)}">' for i, alt in PHOTOS)
JS = "(()=>{const s=" + json.dumps(SHLOKAS, ensure_ascii=False) + ";const x=s[Math.floor((Date.now()+19800000)/864e5)%s.length];document.getElementById('sk').textContent=x[0];document.getElementById('en').textContent=x[2]+' ('+x[1]+')'})();"
first = SHLOKAS[0]
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Customer Experience Capability Academy · Skilled In India. Skilled For The World. | SuccessLabs Academy</title><meta name="description" content="Build Experiences Customers Love: practise CRM and customer experience transformation with SAP across 12 challenges and 11 industry sectors."><meta property="og:title" content="Build Experiences Customers Love."><meta property="og:description" content="Bringing Nalanda To The Heart Of Your Enterprise."><meta property="og:image" content="https://images.unsplash.com/{PHOTOS[0][0]}?auto=format&amp;fit=crop&amp;w=1200&amp;h=630&amp;q=75"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preconnect" href="https://images.unsplash.com"><link href="https://fonts.googleapis.com/css2?family=Comfortaa:wght@400;700&family=Noto+Sans+Devanagari:wght@600&display=swap" rel="stylesheet"><style>{CSS}</style></head><body><div class="screen"><header class="hero"><div class="brand"><img src="{LOGO}" alt="SuccessLabs Academy logo"><span>SuccessLabs Academy<br>Customer Experience Capability Academy · Revenue Tuesday</span></div><p class="motto">Skilled In India. Skilled For The World.</p><h1>Build Experiences <em>Customers Love.</em></h1><p class="lead"><strong>Bringing Nalanda To The Heart Of Your Enterprise.</strong> <span>Pick a challenge and practise solving it with SAP.</span></p><div class="act"><a class="cta" href="{e(WEBINAR)}" target="_blank" rel="noopener">Join the Global Talent Pool →</a><span class="proof">12 challenges · 11 industry sectors</span></div><div class="photos">{img}</div></header><main aria-label="Choose a challenge">{"".join(tiles)}</main><footer><p class="shloka" aria-label="Shloka of the day"><b id="sk" lang="sa">{first[0]}</b><span id="en">{first[2]} ({first[1]})</span></p><p class="credit">Photos: Charanjeet Dhiman, Vincent Leyva, Cytonn Photography / <a href="https://unsplash.com/" target="_blank" rel="noopener">Unsplash</a><br>All enterprises are fictional. © SuccessLabs Academy</p></footer></div><script>{JS}</script></body></html>"""
open(f"{ROOT}/index.html", "w", encoding="utf-8").write(page)
print(len(page), "tiles", len(tiles))
