#!/usr/bin/env python3
"""Build the CRM02 (Architecting Autonomous Customer Engagement) case packs for the 11 sectors.

Usage: python3 scripts/crm/build_crm_case.py [--only 01-CRM02-ENE-energy]
Reads: HR02 case pages (company context, 16 case-study personas, page shell) and crm_content.py.
Writes per sector: index.html, business-requirements.csv, delivery workbook (.xlsx), AI prompt library (.md/.csv),
AI skill library (.zip), case.spec.json. Nothing is tenant-tested; all content is a proposed baseline.
"""
import argparse, csv, glob, html, io, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(__file__))
from crm_content import *

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HR_ROOT = os.path.join(REPO, "01-HR-Human-Capital-Capability-Academy-Workforce-Monday", "HR02-ATA2-Architecting-Autonomous-Talent-Acquisition")
CRM_TOP = "02-CRM-Customer-Experience-Capability-Academy-Revenue-Tuesday"
CODE = os.environ.get("CRM_STREAM", "CRM02")
ST = next(x for x in STREAMS if x[0] == CODE)
CRM_STREAM = ST[1]
X = None
CR, SLUG = "CR02", "engagement-cloud"
RG = "Engagement role"
if CODE != "CRM02":
    import importlib
    X = importlib.import_module(CODE.lower() + "_content")
    for _k in ("STAGES", "VERIFY", "TEMPLATES", "VIEWS", "STAGE_ACTION", "ROLES", "AI_ROLES", "USECASES", "BENEFIT", "SOURCES"):
        globals()[_k] = getattr(X, _k)
    CR, SLUG = X.CR, X.SLUG
    RG = X.RG
skey = lambda k: k.replace("CRM02", CODE)
CRM_ROOT = os.path.join(REPO, CRM_TOP, CRM_STREAM)
PAGES = "https://nbnayak88.github.io/learning-township/"
CX = "https://nbnayak88.github.io/cx-capability-academy/"
GH = "https://github.com/nbnayak88/cx-capability-academy/tree/main/" + CRM_STREAM + "/"
LIME = PAGES + "lime12/"
e = html.escape
STREAM_ANCHOR = {"Enterprise Architect": "enterprise", "Business Architect": "business", "Data Architect": "data", "Application Architect": "application",
                 "Technology Architect": "technology", "AI Architect": "ai", "Security Architect": "security", "UI-UX Architect": "uiux",
                 "Infrastructure Architect": "infrastructure", "Integration Architect": "integration", "Domain Architect": "domain", "Industry Architect": "industry"}
BENEFIT = ["customers are recognised once and correctly", "contacts only hear from us in ways they have agreed to", "each message reaches the people it is meant for",
           "journeys help the customer as well as the business", "approved content reaches customers in a working channel", "no send goes out without a check",
           "personalisation stays relevant, eligible and explainable", "customers get a timely, owned response", "privacy and AI risks stay visible and owned",
           "decisions rest on evidence and not on assumption"]


def load_hr(sector_key):
    hr_dir = sector_key.replace("CRM02", "HR02")
    pages = [p for p in glob.glob(os.path.join(HR_ROOT, hr_dir, "05-Ultimate", "bootcamp", "*-smartrecruiters", "index.html")) if "esports" not in p]
    assert len(pages) == 1, (sector_key, pages)
    page = pages[0]
    folder = os.path.dirname(page)
    t = open(page, encoding="utf-8").read()
    reqs = list(csv.DictReader(open(os.path.join(folder, "business-requirements.csv"), encoding="utf-8-sig")))
    pers = {}
    for r in reqs:
        if r["Persona group"] == "Case-study persona":
            pers[r["Persona ID"]] = dict(id=r["Persona ID"], name=r["Persona name"], des=r["Designation"], lime=r["LIME 12 stream"], group="Case-study persona", origin="Persona card")
    ctx = re.search(r'<section class="article" id="context">(.*?)</section>', t, re.S).group(1)
    lead = re.search(r'<p class="lead">(.*?)</p>', ctx).group(1)
    rows = [(a, b) for a, b in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", ctx) if a in ("Scale", "Mix", "Assets", "Network", "Landscape", "Scope", "Founding")]
    lead = re.sub(r"hiring architecture", "customer-engagement architecture", lead)
    lead = re.sub(r"\brecruiting\b", "customer engagement", lead, flags=re.I)
    lead = re.sub(r"\bhiring\b", "customer engagement", lead, flags=re.I)
    rows = [(a, re.sub(r"HR02\w*", "the HR series", re.sub(r"\b(recruiting|hiring)\b", "customer engagement", b, flags=re.I))) for a, b in rows]
    h1 = re.search(r"<h1>(.*?)<br>", t).group(1)
    case_readme = re.search(r"successlabs-case-studies/blob/main/([^\"]+README\.md)", t).group(1)
    return dict(html=t, personas=list(pers.values()), lead=lead, rows=rows, company=h1, case_readme=case_readme)


def build_personas(S, hr):
    P = [dict(p) for p in hr["personas"]]
    assert len(P) == 16
    for i, (role, lime, _) in enumerate(ROLES, 1):
        P.append(dict(id=f"{S['code']}-R{i:02d}", name=role, des=f"{role}, {S['short']}", lime=lime, group=RG, origin="Synthetic role"))
    for i, (role, lime, _) in enumerate(AI_ROLES, 1):
        P.append(dict(id=f"{S['code']}-A{i:02d}", name=role, des=f"{role}, {S['short']}", lime=lime, group="AI-driven role", origin="Synthetic role"))
    return P


def ctxvars(S, pi, si):
    g = lambda lst, k: lst[k % len(lst)]
    return dict(seg=g(S["segs"], pi + si), seg2=g(S["segs"], pi + si + 1), seg3=g(S["segs"], pi + si + 2), offer=g(S["offers"], pi + si),
                event=g(S["events"], pi * 2 + si), chan=g(S["chans"], pi + si), rule=S["rule"], sys=S["sys"])


def gen_reqs(S, P):
    rows, n = [], 0
    focus = {r[0]: r[2] for r in ROLES + AI_ROLES}
    for pi, p in enumerate(P):
        for si, stage in enumerate(STAGES):
            v = ctxvars(S, pi, si)
            items = []
            if p["group"] == "Case-study persona":
                items.append((TEMPLATES[si][pi % 4].format(**v), VERIFY[si], "Must" if si in (1, 5, 8) else "Should"))
                items.append((f"Give the {p['des']} a clear, role-appropriate view of {VIEWS[si].format(**v)}.", "Inspection", "Should" if si != 9 or pi % 4 else "Could"))
            else:
                if si % 2 == 0:
                    txt = TEMPLATES[si][(pi + si) % 4].format(**v)
                else:
                    txt = f"Let the {p['name']} {STAGE_ACTION[si]} for {v['seg']}, {focus[p['name']][si % 3]}."
                pr = "Must" if si in (1, 5, 8) else ("Could" if (si == 9 and pi % 3 == 0) else "Should")
                items.append((txt, VERIFY[si], pr))
            for txt, ver, pr in items:
                n += 1
                rows.append(dict(id=f"{S['code']}-{CR}-{n:03d}", persona=p["id"], pname=p["name"], des=p["des"], group=p["group"], lime=p["lime"],
                                 stage=stage, text=txt, priority=pr, verify=ver, label="Illustrative"))
    return rows


def gen_stories(S, R):
    out = []
    for i, r in enumerate(R, 1):
        si = STAGES.index(r["stage"])
        body = r["text"].rstrip(".")
        out.append(dict(id=f"US-{S['code']}-{i:03d}", req=r["id"], persona=r["persona"], epic=r["stage"],
                        text=f"As the {r['des']}, I need the following in place: {body[0].lower() + body[1:]}, so that {BENEFIT[si]}.",
                        accept=f"{r['verify']} evidence is available to a named reviewer, and the result is recorded against {r['id']}."))
    return out


def gen_tests(S, R, US):
    T = []
    for i, (r, u) in enumerate(zip(R, US), 1):
        T.append(dict(id=f"TC-{S['code']}-{i:03d}", req=r["id"], story=u["id"], title=f"Verify {r['stage'].lower()}: {r['text'][:80].rstrip(' .,')}",
                      method=r["verify"], steps=f"1. Open the evidence for {r['id']}. 2. Check it against the requirement wording. 3. Record who checked and when.",
                      expected="Requirement is met in the proposed design, or the gap is logged as a defect.", status="Not run"))
    cross = [(f"Cross-cutting: {ev}", f"Walk through what happens to {S['segs'][i % 3]} when {ev} occurs, from event to message, consent check, approval and measure.") for i, ev in enumerate(S["events"])]
    cross += [("Cross-cutting: consent withdrawn mid-journey", "A contact withdraws consent while a journey is running. Confirm sends stop and the record shows when."),
              ("Cross-cutting: duplicate contact merged", "Two contact records are merged. Confirm consent history and suppression survive the merge."),
              ("Cross-cutting: AI-drafted content contains an unapproved claim", "A drafted message contains a claim that is not approved. Confirm the reviewer blocks it and the incident is logged.")]
    for j, (title, steps) in enumerate(cross, 1):
        T.append(dict(id=f"TC-{S['code']}-X{j:02d}", req="Cross-cutting", story="", title=title, method="Walkthrough", steps=steps,
                      expected="The design stops or escalates before a customer is affected.", status="Not run"))
    return T


def persona_for_role(P, role):
    return next(p for p in P if p["name"] == role)


def gen_usecases(S, P, R):
    U = []
    for i, (name, level, si, owner, does, never, guard) in enumerate(USECASES, 1):
        op = persona_for_role(P, owner)
        reqs = [r["id"] for r in R if r["persona"] == op["id"] and r["stage"] == STAGES[si]][:2] or [r["id"] for r in R if r["persona"] == op["id"]][:2]
        U.append(dict(id=f"AIU-{S['code']}-{i:02d}", name=name, level=level, stage=STAGES[si], owner=op["id"], owner_name=op["name"], does=does, never=never,
                      guard=guard, reqs=reqs))
    return U


def gen_prompts(S, U):
    out, n = [], 0
    for u in U:
        for kind, tpl in PROMPT_KINDS:
            n += 1
            body = (f"Role: you assist the {u['owner_name']} at {S['short']}. Use case: {u['name']} ({u['id']}). "
                    + tpl.format(seg=S["segs"][n % 3], offer=S["offers"][n % 3], rule=S["rule"]))
            out.append(dict(id=f"PR-{S['code']}-{n:03d}", usecase=u["id"], kind=kind, stage=u["stage"], persona=u["owner"], prompt=body,
                            guard=f"Never: {u['never'].lower()}. {u['guard']}", human=f"{u['owner_name']} reviews the output before any use."))
    return out


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def gen_skills(S, U):
    files = {}
    for u in U:
        nm = f"{S['prefix']}-{slug(u['name'])}"
        files[f"{nm}/SKILL.md"] = (f"---\nname: {nm}\ndescription: {u['does']} For {S['short']} ({S['sector']}); bounded assistant, human approval required. Use when the {u['owner_name']} asks for this task.\n---\n\n"
                                   f"# {u['name']} ({u['id']})\n\nAutonomy level: {u['level']}. Stage: {u['stage']}. Accountable human: {u['owner_name']}.\n\n"
                                   f"## What it does\n{u['does']}\n\n## What it must never do\n{u['never']}\n\n## Guardrails\n{u['guard']}\n\n"
                                   f"## Steps\n1. Confirm the approved inputs are supplied; ask for any that are missing.\n2. Produce the output and label what is scenario, measured or unsure.\n"
                                   f"3. Hand over to the {u['owner_name']} for review. Do not act on the result.\n\n"
                                   f"## Limits\nWorks only on {S['segs'][0]}, {S['segs'][1]} and {S['segs'][2]} data the user supplies. Follows {S['rule']}. Illustrative; not tenant-tested.\n")
    for nm, desc in (X.NARR["utility"] if X else [("consent-check-before-send", "Check a planned audience for missing or withdrawn consent before a send is approved."), ("label-scenario-vs-measured", "Label every figure in a campaign summary as scenario or measured."), ("register-ai-use", "Add an automated or AI-assisted campaign decision to the AI use register with owner and human check."), ("explain-exclusion", "Explain in plain words why a contact was excluded from an audience.")]):
        files[f"{S['prefix']}-{nm}/SKILL.md"] = (f"---\nname: {S['prefix']}-{nm}\ndescription: {desc} Utility skill for {S['short']} customer engagement.\n---\n\n# {nm.replace('-', ' ').title()}\n\n{desc}\n\n"
                                                  f"## Steps\n1. Ask for the inputs listed by the requester.\n2. Apply {S['rule']}.\n3. Return findings; never change a record or release a send.\n")
    files["INDEX.md"] = "# AI skill library\n\n" + "\n".join(f"- {k.split('/')[0]}" for k in files if k.endswith("SKILL.md")) + "\n\nIllustrative baseline. Not tenant-tested.\n"
    return files


FIT = [
 ("Segmentation", "Combine contact data, email behaviour and location in one segment", "doc", "Documented by SAP", "Build reusable segments with an owner and purpose; add holdout testing.", "Segment count visible before approval."),
 ("Journeys and automation", "Automation programs start from contact or business events", "doc", "Documented by SAP", "Design entry, exit, wait and fallback rules before build.", "Journey matches its written design."),
 ("Channels beyond email", "SMS, web push, web channel and CRM ads are described as part of the omnichannel option", "cond", "Conditional", "Confirm the licensed options and country availability for each channel.", "Each planned channel is licensed and tested."),
 ("Conversational messaging", "Two-way messaging on WhatsApp and LINE is announced as generally available", "cond", "Conditional", "Confirm provider setup, templates and country rules before relying on it.", "A reply reaches its owner within the agreed time."),
 ("Loyalty", "A loyalty module with tiers, points and status-based programs is described", "cond", "Conditional", "Decide whether loyalty runs here or in an existing system.", "One source of truth for points and tier."),
 ("AI send time", "AI email send-time optimisation is described in the functional specification", "doc", "Documented by SAP", "Use only on consented channels; compare with a fixed-time control.", "Uplift reported against a control."),
 ("AI-assisted content", "AI-assisted features such as campaign translation are described", "cond", "Conditional", "Require human review and record who approved the content.", "No AI-assisted content is sent unreviewed."),
 ("Source-system link", "Integration with SAP business systems is described; the exact connector depends on the landscape", "cond", "Conditional", "Select connectors per source system and agree the field mapping.", "Mapped fields arrive with no manual re-keying."),
 ("Consent and preferences", "Opt-in status is held on the contact; the exact structure needs confirming", "cond", "Conditional", "Design consent fields, wording version and history; confirm in the tenant.", "A withdrawal stops sends across all programs."),
 ("Shared frequency cap", "A single cap across all programs may need a governed suppression approach", "cond", "Conditional", "Confirm native behaviour; if absent, enforce through a governed suppression segment.", "Overlapping journeys cannot exceed the cap."),
 ("Service and regulated notices", "Mandatory notices follow a separate legal path from marketing", "gate", "Governance gate", "Keep notices out of marketing programs; record the legal basis.", "A marketing opt-out never blocks a mandatory notice."),
 ("Product naming", "SAP now presents Emarsys capabilities as SAP Engagement Cloud", "limit", "Limit noted", "Use the current name in new material; keep the old name where a contract uses it.", "Names match the customer's contract."),
]


if X:
    FIT = X.FIT


def th(cells):
    return "<tr>" + "".join(f'<th scope="col">{e(c)}</th>' for c in cells) + "</tr>"


def table(head, rows, raw=False):
    body = "".join("<tr>" + "".join(f"<td>{c if raw else e(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table><thead>{th(head)}</thead><tbody>{body}</tbody></table></div>'


def level_section(S, sector_key):
    base = GH + sector_key + "/"
    lo = X.NARR["levels"] if X else None
    rows = [("Foundation", "Developer level · ■□□□ 1 of 4", "02-Foundation", (lo[0] if lo else "Master the core principles, APQC-aligned baseline processes and data contracts for customer engagement and campaign journeys."), "Core process, data contracts, configuration, simple integrations and tests"),
            ("Essentials", "Consulting level · ■■□□ 2 of 4", "03-Essentials", (lo[1] if lo else "Implement a segmented, consent-aware engagement journey with clear ownership and measures, using automation or AI assistance only where it adds clear value."), "Workshops, requirements, fit-gap, user stories, test scripts, Activate plan"),
            ("Advanced", "Architect level · ■■■□ 3 of 4", "04-Advanced", (lo[2] if lo else "Orchestrate engagement governance, frequency and preference controls across channels, including where agents and automation should and should not act."), "Architecture views, integration decisions, agent boundaries, consent controls"),
            ("Ultimate", "CXO level · ■■■■ 4 of 4", "05-Ultimate", (lo[3] if lo else "Deliver a capstone customer-engagement blueprint with journeys, consent rules and measures, with a simulation or digital-twin view of the design where useful."), "Business case, measures, roadmap, risk appetite, go or no-go decisions")]
    lv = "".join(f'<tr><th scope="row">{n}<br><small>{sm}</small></th><td>{e(obj)}</td><td>{e(prep)}</td><td>{"This case study<br>" if n == "Ultimate" else ""}<a href="{base}{folder}/bootcamp" rel="noopener">Level folder</a></td></tr>' for n, sm, folder, obj, prep in rows)
    marks = [("context", "Enterprise context", "Aware Practise Practise Lead"), ("story", "Story", "Practise Practise Practise Lead"), ("architecture", "Architecture", "Aware Practise Lead Practise"),
             ("fitgap", "Fit-gap and decisions", "Aware Lead Lead Practise"), ("requirements", "Business requirements", "Practise Lead Practise Aware"), ("lime12", "LIME 12 mapping", "Aware Aware Lead Practise"),
             ("delivery-pack", "Delivery pack: stories, tests, AI use cases, Activate", "Lead Lead Practise Aware"), ("resources", "Online resources and libraries", "Lead Practise Practise Aware"),
             ("business-case", "Business case", "Aware Practise Practise Lead"), ("next", "Where this continues", "Aware Aware Practise Practise")]
    cls = {"Aware": "m1", "Practise": "m2", "Lead": "m3"}
    mk = "".join(f'<tr><th scope="row"><a href="#{a}">{e(t)}</a></th>' + "".join(f'<td class="m {cls[w]}">{w}</td>' for w in m.split()) + "</tr>" for a, t, m in marks)
    return ('<section class="article" id="levels"><h2>BootCamp levels: Foundation to Ultimate</h2><p class="sla-lvnote"><b>BootCamp is not available for the Origin Story or Pre-Foundation (BaseCamp).</b> It starts at Foundation and gets harder through Essentials, Advanced and Ultimate.</p>'
            '<div class="sla-lvwrap"><table class="sla-lv" style="min-width:640px"><thead><tr><th scope="col">Level</th><th scope="col">Learning objective</th><th scope="col">What you can prepare</th><th scope="col">Open</th></tr></thead><tbody>' + lv + '</tbody></table></div>'
            '<h3>Which sections matter at your level</h3><div class="sla-lvwrap"><table class="sla-lv" style="min-width:520px"><thead><tr><th scope="col">BootCamp section</th><th scope="col">Foundation<small>Developer level</small></th><th scope="col">Essentials<small>Consulting level</small></th><th scope="col">Advanced<small>Architect level</small></th><th scope="col">Ultimate<small>CXO level</small></th></tr></thead><tbody>' + mk + '</tbody></table></div>'
            '<p class="sla-lvnote">Lead: produce and defend it · Practise: apply it · Aware: read it. A suggested study guide; every section stays open to every level.</p>'
            f'<p class="sla-lvnote"><a href="{CX}{CRM_STREAM}/sectoral-case-studies/#levels">Compare all six levels</a></p></section><!--/sla-levels-->')


def build_page(S, key, hr, P, R, US, T, U, PR, skills, prefix_dir):
    t = hr["html"]
    pre = t[: t.index('<main id="main">')]
    post = t[t.index("<footer>"):]
    prod = ST[4]
    title = f"BootCamp | {CODE} | {ST[3]} | {prod} | {S['short']} {X.NARR['studio'] if X else 'Engagement Studio'}"
    pre = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", pre, 1, re.S)
    pre = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(hr["company"])} (fictional): {X.NARR["meta"] if X else "customer-engagement architecture on"} {e(prod)} and {len(R)} business requirements for the {CODE} {S["sector"]} Ultimate Bootcamp.">', pre, 1)
    pre = pre.replace("SuccessLabs HR02", "SuccessLabs " + CODE)
    pre = re.sub(r'<div class="ev">HR02 · [^<]*</div>', f'<div class="ev">{CODE} · {e(S["sector"])} · Ultimate Bootcamp</div>', pre, 1)
    pre = re.sub(r'<p class="sla-hq">.*?</p>', f'<p class="sla-hq">“{e(S["quotes"][0])}”</p>', pre, 1, re.S)
    co = hr["company"]
    n_r, n_p = len(R), len(P)
    grp = {g: sum(1 for p in P if p["group"] == g) for g in ("Case-study persona", RG, "AI-driven role")}
    hero = (f'<section class="hero"><h1>{co}<br><em>BootCamp | {CODE} | {ST[3]} | {e(prod)}</em></h1>'
            f'<p>From sending messages to earning customer permission: a {e(prod)} engagement architecture that reaches {e(S["segs"][0])} and {e(S["segs"][1])} at the right moment without dropping consent or evidence, for the same fictional enterprise as the HR series.</p>'
            '<div class="ctas"><a class="btn b1 sla-lvbtn" href="#levels">BootCamp levels</a><a class="btn b1" href="#story">The story</a><a class="btn b1" href="#architecture">Engagement architecture</a><a class="btn b2" href="#fitgap">Fit-gap and decisions</a>'
            f'<a class="btn b4" href="#requirements">{n_r} business requirements</a><a class="btn b4" href="#lime12">LIME 12 map</a><a class="btn b4" href="#delivery-pack">Delivery pack</a><a class="btn b4" href="#resources">Online resources</a><a class="btn b3" href="#business-case">Read the business case</a></div>'
            f'<div class="tags"><span>{e(S["sector"])} (fictional enterprise)</span><span>{e(prod)}</span><span>{n_r} business requirements</span><span>{n_p} personas incl. engagement and AI-driven roles</span><span>{len(U)} AI agentic use cases</span></div></section>'
            '<div class="grid">'
            '<a class="card" href="#story"><span class="k">STORY</span><b>Reach customers without losing their trust</b><small>' + e(S["tension"]) + '</small><span class="go">Explore →</span></a>'
            '<a class="card" href="#architecture"><span class="k">ARCHITECTURE</span><b>Data to measure, one decision per owner</b><small>Contact data, consent, audience, journey, content, send and learning kept as separate decisions.</small><span class="go">Explore →</span></a>'
            f'<a class="card" href="#fitgap"><span class="k">FIT-GAP</span><b>Decisions and limits</b><small>Where {e(prod)} fits and what must be confirmed in a tenant.</small><span class="go">Explore →</span></a>'
            f'<a class="card" href="#requirements"><span class="k">REQUIREMENTS</span><b>{n_r} business requirements</b><small>Sector-specific, covering all {n_p} personas across ten stages.</small><span class="go">Explore →</span></a>'
            f'<a class="card" href="#delivery-pack"><span class="k">DELIVERY PACK</span><b>Stories, tests, AI use cases, Activate plan</b><small>{len(US)} user stories, {len(T)} test scripts, {len(U)} AI agentic use cases and a workbook.</small><span class="go">Explore →</span></a>'
            '<a class="card" href="#resources"><span class="k">ONLINE RESOURCES</span><b>Workbook, prompts and skills</b><small>Downloads for the workbook, requirements, AI prompt library and AI skill library.</small><span class="go">Open →</span></a></div>')
    ctx_rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in hr["rows"])
    ctx = (f'<section class="article" id="context"><h2>Enterprise context</h2><p class="lead">{hr["lead"]}</p><div class="scroll"><table><thead><tr><th scope="col">Attribute</th><th scope="col">Source baseline</th></tr></thead><tbody>{ctx_rows}'
           f'<tr><td>Customer engagement scope</td><td>{e(S["scope"])}</td></tr></tbody></table></div><p class="note">Fictional baselines or targets taken from the HR series of this case; no achieved outcome is asserted. Source: <a href="https://github.com/nbnayak88/successlabs-case-studies/blob/main/{hr["case_readme"]}" rel="noopener">enterprise case study</a> and its customer-experience derived stream.</p></section>')
    ev0, ev1, ev2 = S["events"]
    story = (f'<section class="article" id="story"><h2>Reach Without Losing Trust</h2><p class="lead">{e(S["tension"])} The CX scope for this enterprise is: {e(S["scope"].rstrip("."))}.</p>'
             f'<p><b>Choose first:</b> Send the message to everyone now, hold it until consent and eligibility are checked, or split it into a service notice and a separate marketing offer?</p>'
             f'<p><b>Evidence reveal:</b> When {e(ev0)} occurs, the notice that the customer needs goes out on its own path. An offer such as {e(S["offers"][0])} waits for a consent and eligibility check under {e(S["rule"])}. Contacts without a recorded permission are excluded, and the exclusion count is visible before anyone approves the send.</p>'
             f'<p><b>Counterexample:</b> Open rates and conversion can rise while consent gaps, frequency overload and unreviewed AI-drafted wording are quietly ignored.</p>'
             '<h3>Synthetic identifiers</h3>' + table(["Item", "Object", "Role in the story"], [
                 [f"SEG-{S['code']}-01", "Segment", S["segs"][0].capitalize()], [f"SEG-{S['code']}-02", "Segment", S["segs"][1].capitalize()],
                 [f"EVT-{S['code']}-01", "Business event", ev0.capitalize()], [f"OFR-{S['code']}-01", "Offer", S["offers"][0].capitalize()]])
             + '<p class="note">Identifiers are synthetic teaching records, illustrative to this page; none refers to a real person or tenant. The story is Illustrative and written for this pack.</p></section>')
    arch = ('<section class="article" id="architecture"><h2>Engagement architecture</h2>'
            f'<p class="lead">{e(prod)} carries engagement decisions; the source systems carry customer, order and service facts; the accountable owner carries consent, eligibility and approval. A fact answers one question only.</p>'
            '<ol class="flow"><li><b>Data</b>Contact and event data from source systems</li><li><b>Consent</b>Opt-in, preferences, suppression</li><li><b>Audience</b>Segments with purpose and owner</li><li><b>Journey</b>Entry, exit, wait, fallback</li><li><b>Content and channel</b>Approved blocks, tested channels</li><li><b>Send and govern</b>Approval, cap, pause</li><li class=held><b>Learn</b>Response, hand-off and measures</li></ol>'
            '<h3>Who owns each decision</h3>' + table(["Application responsibility", "Accountable owner", "Data and human boundary"], [
                ["Contact data and identity", "Customer data steward", f"Source of truth stays in {S['sys'].split(',')[0]}; the platform holds a governed copy"],
                ["Consent and preferences", "Consent and privacy officer", "A withdrawal beats any campaign rule"],
                ["Audience selection", "Audience and segmentation analyst", "Every segment has a purpose, owner and review date"],
                ["Journeys and content", "CRM and content leads", "Approved blocks only; required wording is locked"],
                ["Send approval", "Campaign manager with approver", "No send without audience, content, consent and time check"],
                ["AI assistance", "AI governance lead", "Assistants suggest or draft; a named human decides"]])
            + '<p class="note">A source-system record, a platform record and a human permission answer different questions. Give customers a private, accessible way to change their choices.</p></section>')
    fit = ('<section class="article" id="fitgap"><h2>Fit-gap and decisions</h2><p class="lead">Fit labels describe the proposed design, not a tested tenant.</p>'
           '<div class="scroll"><table><thead>' + th(["Area", "Position taken", "Fit", "Decision / action", "Acceptance signal"]) + '</thead><tbody>'
           + "".join(f'<tr><td>{e(a)}</td><td>{e(b)}</td><td><span class="fit f-{c}">{d}</span></td><td>{e(f)}</td><td>{e(g)}</td></tr>' for a, b, c, d, f, g in FIT)
           + '</tbody></table></div><p class="note">Sector rule applied in every row: ' + e(S["rule"]) + '.</p></section>')
    # requirements
    cov = "".join(f'<tr><td>{p["id"]}</td><td>{e(p["name"])}</td><td>{e(p["des"])}</td><td>{p["group"]}</td><td>{p["origin"]}</td><td>{p["lime"]}</td><td>{sum(1 for r in R if r["persona"] == p["id"])}</td></tr>' for p in P)
    opts = ""
    for g in ("Case-study persona", RG, "AI-driven role"):
        opts += f'<optgroup label="{g}">' + "".join(f'<option value="{p["id"]}">{p["id"]} · {e(p["name"])}</option>' for p in P if p["group"] == g) + "</optgroup>"
    rr = "".join(f'<tr data-p="{r["persona"]}" data-g="{r["group"]}" data-s="{e(r["stage"])}" data-r="{r["priority"]}"><td>{r["id"]}</td><td>{r["persona"]}<br><span class="note">{e(r["pname"])} · {r["lime"]}</span></td><td>{e(r["stage"])}</td><td>{e(r["text"])}</td><td><span class="prio p-{r["priority"]}">{r["priority"]}</span></td><td>{r["verify"]}</td></tr>' for r in R)
    reqs = (f'<section class="article" id="requirements"><h2>Business requirements baseline</h2><p class="lead">{n_r} proposed business requirements for {X.NARR['topic'] if X else 'customer engagement'} in {e(S["sector"].lower())}, covering all {n_p} personas ({grp["Case-study persona"]} case-study personas, {grp[RG]} {RG.lower()}s, {grp["AI-driven role"]} AI-driven roles) across the ten stages from data to measurement.</p>'
            '<p class="note">How this baseline was built: the 16 case-study personas are the same as in the HR series of this case. The engagement and AI-driven roles are synthetic roles added to this case; AI-driven roles always keep a named human accountable. Requirement wording is generated from SAP standard behaviour and sector equivalents and is labelled Illustrative. It is a starting baseline for validation workshops, not an approved scope, and nothing has been tested in a tenant. Priority is MoSCoW; the Verify column names the proposed acceptance method.</p>'
            f'<p><a class="btn b1" href="business-requirements.csv" download>Download all {n_r} requirements (CSV)</a></p>'
            f'<details class="cov"><summary>Persona coverage ({n_p} personas)</summary><div class="scroll"><table><thead>{th(["Persona ID", "Name", "Designation", "Group", "Origin", "LIME 12 stream", "Requirements"])}</thead><tbody>{cov}</tbody></table></div></details>'
            '<div class="req-tools"><div><label for="f-group">Persona group</label><select id="f-group"><option value="">All groups</option><option>Case-study persona</option><option>' + RG + '</option><option>AI-driven role</option></select></div>'
            f'<div><label for="f-persona">Persona</label><select id="f-persona"><option value="">All personas</option>{opts}</select></div>'
            '<div><label for="f-stage">Stage</label><select id="f-stage"><option value="">All stages</option>' + "".join(f"<option>{s}</option>" for s in STAGES) + '</select></div>'
            '<div><label for="f-prio">Priority</label><select id="f-prio"><option value="">All</option><option>Must</option><option>Should</option><option>Could</option></select></div>'
            '<div><label for="f-q">Search</label><input id="f-q" type="search" placeholder="e.g. consent, segment, journey, agent"></div></div>'
            '<div class="req-count" id="req-count" aria-live="polite"></div><div class="scroll reqbox" tabindex="0" aria-label="Business requirements table, scrollable"><table id="reqtable" class="reqtable"><thead><tr><th scope="col">ID</th><th scope="col">Persona</th><th scope="col">Stage</th><th scope="col">Requirement</th><th scope="col">Priority</th><th scope="col">Verify</th></tr></thead><tbody>'
            + rr + '</tbody></table></div></section>')
    if X:
        N = X.NARR
        fm = dict(tension=S["tension"], seg0=S["segs"][0], seg1=S["segs"][1], offer0=S["offers"][0], event0=S["events"][0], rule=S["rule"], prod=prod, sys=S["sys"], scope=S["scope"], sysfirst=S["sys"].split(",")[0])
        F = lambda t: t.format(**fm)
        story = (f'<section class="article" id="story"><h2>{e(N["story_title"])}</h2><p class="lead">{e(S["tension"])} The CX scope for this enterprise is: {e(S["scope"].rstrip("."))}.</p>'
                 f'<p><b>Choose first:</b> {e(F(N["story_choose"]))}</p><p><b>Evidence reveal:</b> {e(F(N["story_reveal"]))}</p><p><b>Counterexample:</b> {e(F(N["story_counter"]))}</p>'
                 '<h3>Synthetic identifiers</h3>' + table(["Item", "Object", "Role in the story"], [[f"{pf}-{S['code']}-01", o, F(v).capitalize()] for (o, v), pf in zip(N["ids"], ("SEG", "SEG", "EVT", "OFR"))])
                 + '<p class="note">Identifiers are synthetic teaching records, illustrative to this page; none refers to a real person or tenant. The story is Illustrative and written for this pack.</p></section>')
        arch = ('<section class="article" id="architecture"><h2>Architecture</h2>' f'<p class="lead">{e(F(N["arch_lead"]))}</p><ol class="flow">'
                + "".join(f'<li{" class=held" if i == len(N["flow"]) - 1 else ""}><b>{e(a)}</b>{e(b)}</li>' for i, (a, b) in enumerate(N["flow"])) + '</ol><h3>Who owns each decision</h3>'
                + table(["Application responsibility", "Accountable owner", "Data and human boundary"], [[F(c) for c in o] for o in N["owners"]]) + f'<p class="note">{e(N["arch_note"])}</p></section>')
        hero = hero.replace("Engagement architecture</a>", "Architecture</a>")
        hero = re.sub(r"<p>From sending messages.*?</p>", lambda m: "<p>" + e(F(N["hero_p"])) + "</p>", hero, 1, re.S)
        hero = hero.replace("Reach customers without losing their trust", e(N["card1"][0])).replace(e(S["tension"]) + '</small><span class="go">', e(F(N["card1"][1])) + '</small><span class="go">', 1)
        hero = hero.replace("Data to measure, one decision per owner", e(N["card2"][0])).replace("Contact data, consent, audience, journey, content, send and learning kept as separate decisions.", e(N["card2"][1]))
        hero = hero.replace("personas incl. engagement and AI-driven roles", "personas incl. stream and AI-driven roles")
    # lime
    by = {}
    for p in P:
        by.setdefault(p["lime"], []).append(p["id"])
    cnt = {k: sum(1 for r in R if r["lime"] == k) for k in by}
    lm = "".join(f'<tr><td><a href="{LIME}#{STREAM_ANCHOR[k]}" rel="noopener">{k}</a></td><td>{len(v)}</td><td>{cnt[k]}</td><td>{", ".join(v[:3])}{" and %d more" % (len(v) - 3) if len(v) > 3 else ""}</td></tr>' for k, v in sorted(by.items(), key=lambda x: -cnt[x[0]]))
    lime = (f'<section class="article" id="lime12"><h2>Where this sits in LIME 12</h2><p class="lead">This case is one cell of the LIME 12 dashboard: a World of Work sector, the Agentic CX enterprise domain and the Application Architecture stream, with every persona mapped to the architecture stream that owns its decisions.</p>'
            '<div class="scroll"><table><thead><tr><th scope="col">LIME 12 axis</th><th scope="col">This case</th><th scope="col">Open in LIME 12</th></tr></thead><tbody>'
            f'<tr><td>World of Work sector</td><td>{e(S["sector"])}</td><td><a href="{LIME}#{S["lime"]}" rel="noopener">Open in LIME 12</a></td></tr>'
            f'<tr><td>Enterprise domain</td><td>Agentic CX: marketing, sales and service around one customer view</td><td><a href="{LIME}#cx" rel="noopener">Open the CX domain</a></td></tr>'
            f'<tr><td>Architecture stream (primary)</td><td>Application Architect: the {e(prod)} landscape, interfaces and ownership</td><td><a href="{LIME}#application" rel="noopener">Open Application Architecture</a></td></tr>'
            f'<tr><td>Dashboard</td><td>LIME 12: 12 architecture streams, 7 enterprise domains, 20 SuperLabs, 11 sectors</td><td><a href="{LIME}" rel="noopener">Open the LIME 12 dashboard</a></td></tr>'
            '<tr><td>Sector case-study hub</td><td>All 11 sectors in this series</td><td><a href="../../../../sectoral-case-studies/">Open the hub</a></td></tr></tbody></table></div>'
            '<h3>Personas by architecture stream</h3><div class="scroll"><table><thead><tr><th scope="col">Stream</th><th scope="col">Personas</th><th scope="col">Requirements</th><th scope="col">Examples</th></tr></thead><tbody>' + lm + '</tbody></table></div>'
            '<p class="note">The stream mapping is a proposed teaching alignment, not an official role taxonomy.</p></section>')
    # delivery pack
    must = sum(1 for r in R if r["priority"] == "Must")
    counts = [["Personas", n_p], ["Business requirements", n_r], ["User stories", len(US)], ["Test scripts (incl. 6 cross-cutting)", len(T)], ["AI agentic use cases", len(U)], ["AI prompts", len(PR)], ["AI skills (use-case plus utility)", len(skills) - 1]]
    phases = X.NARR['phases'] if X else [("1 Discover", "Scope statement, business case, solution vision", "Discover gate"), ("2 Prepare", "Charter, plan, stakeholder map, data-source inventory", "Prepare gate"),
              ("3 Explore", "Fit-gap, consent and data model, journey designs, test strategy", "Explore gate"), ("4 Realize", "Configuration, integrations, content blocks, test scripts run", "Realize gate"),
              ("5 Deploy", "Cutover, training, hypercare handover, go-live readiness", "Go-live gate"), ("6 Run", "Support plan, list-health review, AI-use review, benefit tracking", "Run review")]
    uc = [[u["id"], u["name"], u["level"], u["owner"], u["does"], u["never"]] for u in U]
    delivery = (f'<section class="article" id="delivery-pack"><h2>Standard delivery pack</h2><p class="lead">The same pack is carried by every engagement case: {n_p} personas, {n_r} business requirements, {len(US)} user stories, {len(T)} test scripts, {len(U)} AI agentic use cases, a prompt library, a skill library and an SAP Activate plan, with the workbook holding the tables.</p>'
                f'<p><a class="btn b1" href="{S["prefix"]}-delivery-workbook.xlsx" download>Download the delivery workbook (.xlsx)</a> <a class="btn b1" href="business-requirements.csv" download>Requirements (CSV)</a></p>'
                '<h3>What is in the pack</h3>' + table(["Item", "Count"], counts) + f'<p class="note">{must} of {n_r} requirements are Must.</p>'
                '<h3>SAP Activate phases and gates</h3>' + table(["Phase", "Example deliverables", "Gate"], phases)
                + '<h3>AI agentic use cases</h3>' + table(["ID", "Use case", "Autonomy level", "Owner", "Does", "Never does"], uc)
                + '<p class="note">Autonomy levels: Monitor and Draft assist; Recommend proposes; Act with approval needs a human sign-off. No agent decides on consent, eligibility or sending; a named human stays accountable. The pack is a proposed baseline for validation workshops. Nothing is tenant-tested, test status is Not run, and all deliverables are Not started.</p></section>')
    res = ('<section class="article" id="resources"><h2>Online resources and libraries</h2><p class="lead">Downloads for this case. Each opens or downloads directly, so nothing needs to be installed to read the prompts.</p><div class="grid">'
           f'<a class="card" href="{S["prefix"]}-delivery-workbook.xlsx" download><span class="k">EXCEL</span><b>Delivery workbook</b><small>Personas, requirements, stories, tests, AI use cases, prompts, fit-gap, Activate plan and RAID.</small><span class="go">Download →</span></a>'
           f'<a class="card" href="business-requirements.csv" download><span class="k">CSV</span><b>Business requirements</b><small>All {n_r} requirements with persona, stage, priority and verification.</small><span class="go">Download →</span></a>'
           f'<a class="card" href="ai-codex/{S["prefix"]}-ai-prompt-library.md"><span class="k">AI CODEX</span><b>AI prompt library ({len(PR)} prompts)</b><small>Copy-ready prompts by use case, with guardrails and a human check. Also as CSV.</small><span class="go">Open →</span></a>'
           f'<a class="card" href="ai-skills/{S["prefix"]}-ai-skill-library.zip" download><span class="k">AI SKILLS</span><b>AI skill library ({len(skills) - 1} SKILL.md files)</b><small>Skill files per use case plus four utility skills, as one zip.</small><span class="go">Download →</span></a></div>'
           '<p class="note">Case deck, solution blueprint document and talent architecture for this case are planned and not yet published. AI prompts and skills never decide on consent, eligibility or sending, and every output is reviewed by a named human. Nothing here is tenant-tested.</p></section>')
    nxt_rows = [list(r) for r in X.NARR['next']] if X else None
    nxt = ('<section class="article" id="next"><h2>Where this continues</h2><p class="lead">The Origin Story sprint is Level 0. This bootcamp page is the Ultimate level, where learners conclude at architect level.</p>'
           + table(["Level", "Continuation"], nxt_rows or [["Pre-Foundation", "Map contact, consent, segment, journey and message identifiers; define the minimum data a program needs."],
                                                ["Foundation", "Model the engagement workflow and data contract with owners and acceptance criteria."],
                                                ["Essentials", "Build a bounded prototype journey and collect actual test evidence."],
                                                ["Advanced", "Investigate exceptions, privacy, frequency and competing design choices."],
                                                ["Ultimate (this page)", "Value realisation, costs, ROI assumptions, troubleshooting and lessons learned. No ROI is achieved merely by completing a lesson."]])
           + f'<p class="note"><a href="{GH}{key}/0-The-Origin-Story/sprint" rel="noopener">Open the Origin Story sprint folder</a> · <a href="https://github.com/nbnayak88/successlabs-case-studies/blob/main/{hr["case_readme"].replace("README.md", "derived-streams/02-customer-experience.md")}" rel="noopener">Customer-experience derived stream</a> · <a href="https://github.com/nbnayak88/successlabs-case-studies/blob/main/{hr["case_readme"].replace("README.md", "personas/persona-cards.md")}" rel="noopener">Persona cards</a></p></section>')
    biz = (f'<section class="lab" id="business-case"><h2>Business case</h2><p>Read the fictional {e(S["short"])} enterprise case study. You might be interested in all other sectoral case studies: 11 sectors.</p>'
           f'<a class="btn b2" href="https://github.com/nbnayak88/successlabs-case-studies/blob/main/{hr["case_readme"]}" rel="noopener">Read {e(S["short"])} case study ↗</a> <a class="btn b3" href="../../../../sectoral-case-studies/" rel="noopener">All sectoral case studies →</a></section>'
           '<div class="strip"><b>Delivery status:</b> Engagement architecture, business requirements and delivery pack published as a proposed baseline. Configuration is proposed, not tenant-tested, and no operational outcome is claimed.</div>')
    srcs = ('<section class="article" id="sources"><h2>Sources and currency</h2><p class="note">Product statements were reviewed on 2026-12-07 from public SAP pages. Release behaviour and product names change; re-check against your tenant release before relying on any limit or capability. Sector wording and requirements are Illustrative.</p><ul>'
            + "".join(f'<li><a href="{u}" rel="noopener">{e(n)}</a></li>' for n, u in SOURCES)
            + f'<li><a href="https://github.com/nbnayak88/successlabs-case-studies/blob/main/{hr["case_readme"]}" rel="noopener">SuccessLabs case study — {e(S["short"])} (fictional enterprise)</a></li></ul></section></main>')
    s = S["soft"]
    footer = re.sub(r"<footer>.*?<div class=\"sla-soft\">.*?</div></footer>", lambda m: (f'<footer>{e(S["short"])} is fictional. Illustrative learning architecture, not a live SAP product. © SuccessLabs Academy.<div class="sla-soft"><div><b>Affirmation</b>{e(s[0])}</div><div><b>Visualization</b>{e(s[1])}</div><div><b>Gratitude</b>{e(s[2])}</div><div><b>Intention</b>{e(s[3])}</div></div></footer>'), post, 1, re.S)
    D = json.dumps({"l": S["quote_l"], "s": S["quotes"], "t": X.NARR["quote_t"] if X else ["Ask before you send.", "Fewer, better messages.", "Measure trust as well as clicks.", "Consent travels with the contact.", "A good journey helps the customer first."]}, ensure_ascii=False)
    footer = re.sub(r"var D=\{.*?\},el=document", lambda m: "var D=" + D + ",el=document", footer, 1, re.S)
    page = pre + '<main id="main">' + hero + level_section(S, key) + ctx + story + arch + fit + reqs + lime + delivery + res + nxt + biz + srcs + footer
    # leak scan
    low = page.lower()
    for bad in ["smartrecruiters", "hiring", "candidate", "employee central", "hr02"]:
        assert bad not in low, (key, "leak", bad, low[low.index(bad) - 80: low.index(bad) + 80])
    return page


def write_all(S, key, hr, P, R, US, T, U, PR, skills):
    d = os.path.join(CRM_ROOT, key, "05-Ultimate", "bootcamp", f"{S['prefix']}-{SLUG}")
    os.makedirs(os.path.join(d, "ai-codex"), exist_ok=True)
    os.makedirs(os.path.join(d, "ai-skills"), exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(build_page(S, key, hr, P, R, US, T, U, PR, skills, d))
    with open(os.path.join(d, "business-requirements.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Requirement ID", "Persona ID", "Persona name", "Designation", "Persona group", "LIME 12 stream", "Stage", "Requirement", "Priority", "Verification"])
        for r in R:
            w.writerow([r["id"], r["persona"], r["pname"], r["des"], r["group"], r["lime"], r["stage"], r["text"], r["priority"], r["verify"]])
    with open(os.path.join(d, "ai-codex", f"{S['prefix']}-ai-prompt-library.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Prompt ID", "Use case ID", "Kind", "Stage", "Owner persona", "Prompt", "Guardrail", "Human check"])
        for p in PR:
            w.writerow([p["id"], p["usecase"], p["kind"], p["stage"], p["persona"], p["prompt"], p["guard"], p["human"]])
    md = [f"# {S['short']} AI prompt library ({CODE})\n", "Illustrative baseline. Every output is reviewed by a named human. Not tenant-tested.\n"]
    for u in U:
        md.append(f"\n## {u['id']} {u['name']} ({u['level']})\n\nOwner: {u['owner_name']} ({u['owner']}). {u['does']}\n")
        for p in [x for x in PR if x["usecase"] == u["id"]]:
            md.append(f"\n### {p['id']} {p['kind']}\n\n```\n{p['prompt']}\n```\n\nGuardrail: {p['guard']}\n\nHuman check: {p['human']}\n")
    open(os.path.join(d, "ai-codex", f"{S['prefix']}-ai-prompt-library.md"), "w", encoding="utf-8").write("".join(md))
    zp = os.path.join(d, "ai-skills", f"{S['prefix']}-ai-skill-library.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in sorted(skills.items()):
            z.writestr(k, v)
    spec = dict(meta=dict(slug=f"{S['prefix']}-{SLUG}", stream=CODE, product=ST[4], sector=S["sector"], company=re.sub("<[^>]+>", "", hr["company"]).replace("&amp;", "&"),
                          case_code=S["code"], synthetic=True, lime12=dict(sector=S["lime"], domain="cx", stream="application"), id_patterns=dict(req=f"{S['code']}-{CR}-NNN", story=f"US-{S['code']}-NNN", test=f"TC-{S['code']}-NNN", usecase=f"AIU-{S['code']}-NN", prompt=f"PR-{S['code']}-NNN")),
                personas=P, requirements=R, usecases=U, prompts=PR, counts=dict(personas=len(P), requirements=len(R), stories=len(US), tests=len(T), usecases=len(U), prompts=len(PR), skills=len(skills) - 1))
    json.dump(spec, open(os.path.join(d, "case.spec.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    write_workbook(os.path.join(d, f"{S['prefix']}-delivery-workbook.xlsx"), S, P, R, US, T, U, PR)
    return d


def write_workbook(path, S, P, R, US, T, U, PR):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook()
    hdr = PatternFill("solid", fgColor="2E5A12")

    def sheet(name, head, rows, widths=None):
        ws = wb.create_sheet(name)
        ws.append(head)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = hdr
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in rows:
            ws.append(list(r))
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for i, w in enumerate(widths or [], 1):
            ws.column_dimensions[chr(64 + i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        return ws
    ws = wb.active
    ws.title = "Read Me"
    for line in [f"{S['short']} — {CODE} delivery workbook ({ST[4]})", "Fictional enterprise; synthetic data; Illustrative baseline for validation workshops.",
                 "Nothing is tenant-tested. Test status is Not run; deliverables are Not started.", f"Counts: {len(P)} personas, {len(R)} requirements, {len(US)} stories, {len(T)} tests, {len(U)} AI use cases, {len(PR)} prompts."]:
        ws.append([line])
    ws.column_dimensions["A"].width = 110
    ws["A1"].font = Font(bold=True, size=14)
    sheet("Personas", ["ID", "Name", "Designation", "Group", "Origin", "LIME 12 stream"], [(p["id"], p["name"], p["des"], p["group"], p["origin"], p["lime"]) for p in P], [14, 34, 52, 20, 16, 22])
    sheet("Requirements", ["ID", "Persona", "Persona name", "Stage", "Requirement", "Priority", "Verify", "Label"], [(r["id"], r["persona"], r["pname"], r["stage"], r["text"], r["priority"], r["verify"], r["label"]) for r in R], [16, 12, 28, 28, 100, 10, 14, 12])
    sheet("User Stories", ["ID", "Requirement", "Persona", "Epic", "Story", "Acceptance"], [(u["id"], u["req"], u["persona"], u["epic"], u["text"], u["accept"]) for u in US], [16, 16, 12, 28, 110, 60])
    sheet("Test Scripts", ["ID", "Requirement", "Story", "Title", "Method", "Steps", "Expected", "Status"], [(t["id"], t["req"], t["story"], t["title"], t["method"], t["steps"], t["expected"], t["status"]) for t in T], [14, 16, 16, 70, 14, 70, 50, 10])
    sheet("AI Use Cases", ["ID", "Use case", "Autonomy", "Stage", "Owner", "Does", "Never does", "Guardrail", "Requirements"], [(u["id"], u["name"], u["level"], u["stage"], f"{u['owner']} {u['owner_name']}", u["does"], u["never"], u["guard"], ", ".join(u["reqs"])) for u in U], [14, 32, 16, 28, 40, 60, 50, 60, 30])
    sheet("AI Prompts", ["ID", "Use case", "Kind", "Stage", "Owner", "Prompt", "Guardrail", "Human check"], [(p["id"], p["usecase"], p["kind"], p["stage"], p["persona"], p["prompt"], p["guard"], p["human"]) for p in PR], [16, 14, 16, 28, 14, 100, 70, 50])
    sheet("Fit-Gap", ["Area", "Position taken", "Fit", "Decision / action", "Acceptance signal"], [(a, b, d, f, g) for a, b, c, d, f, g in FIT], [28, 70, 18, 70, 50])
    ph = X.NARR['plan'] if X else [("1 Discover", "Scope statement and phasing roadmap", "Discover gate"), ("1 Discover", "Business case and benefit register v0", "Discover gate"), ("2 Prepare", "Project charter and governance", "Prepare gate"),
          ("2 Prepare", "Data-source inventory and consent audit", "Prepare gate"), ("3 Explore", "Fit-gap and decisions log", "Explore gate"), ("3 Explore", "Consent and contact data model", "Explore gate"),
          ("3 Explore", "Journey designs and frequency policy", "Explore gate"), ("4 Realize", "Configuration of segments, programs and channels", "Realize gate"), ("4 Realize", "Integration build and test", "Realize gate"),
          ("5 Deploy", "Cutover plan and go-live readiness", "Go-live gate"), ("5 Deploy", "Training and hypercare handover", "Go-live gate"), ("6 Run", "List-health and AI-use review cadence", "Run review")]
    sheet("Activate Plan", ["Phase", "Deliverable", "Gate", "Status"], [(a, b, c, "Not started") for a, b, c in ph], [14, 60, 16, 14])
    raid = [(t, i.format(rule=S['rule'], sys=S['sys'], event0=S['events'][0]), r, q) for t, i, r, q in X.NARR['raid']] if X else [("Risk", f"Marketing sends reach contacts without a recorded permission under {S['rule']}", "High", "Consent check before every send"),
            ("Risk", "Overlapping journeys stack messages on the same contact", "Medium", "Shared frequency policy and cap"),
            ("Risk", "AI-drafted content carries an unapproved claim", "High", "Human review and locked wording"),
            ("Assumption", f"Source data from {S['sys']} can be mapped to contact fields", "Medium", "Confirm in Explore"),
            ("Assumption", "Required channels are licensed and available in each country", "Medium", "Confirm in Prepare"),
            ("Issue", "Consent history may be incomplete in legacy records", "High", "Audit and remediate before migration"),
            ("Dependency", "Customer data steward named for every source system", "Medium", "Agree owners in Prepare"),
            ("Dependency", "Legal review of consent wording by country", "High", "Schedule in Explore"),
            ("Risk", f"A mandatory notice is blocked by a marketing opt-out ({S['events'][0]})", "High", "Separate notice path"),
            ("Risk", "Results reported as uplift without a holdout", "Medium", "Require holdout comparison"),
            ("Assumption", "Product naming and edition match the customer contract", "Low", "Check before build"),
            ("Dependency", "Service and sales owners agree response times for hand-offs", "Medium", "Agree in Explore")]
    sheet("RAID", ["Type", "Item", "Rating", "Response"], raid, [14, 90, 10, 50])
    sheet("Traceability", ["Requirement", "Story", "Test", "Persona", "Stage"], [(r["id"], u["id"], t["id"], r["persona"], r["stage"]) for r, u, t in zip(R, US, T)], [16, 16, 16, 12, 28])
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    a = ap.parse_args()
    summary = []
    for key, S in SECTORS.items():
        if a.only and skey(key) != a.only:
            continue
        hr = load_hr(key)
        key = skey(key)
        P = build_personas(S, hr)
        R = gen_reqs(S, P)
        assert len(R) == 500, len(R)
        US = gen_stories(S, R)
        T = gen_tests(S, R, US)
        U = gen_usecases(S, P, R)
        PR = gen_prompts(S, U)
        skills = gen_skills(S, U)
        # spec check
        ids = [r["id"] for r in R]
        assert len(ids) == len(set(ids))
        assert all(p["id"] in {r["persona"] for r in R} for p in P), "persona without requirement"
        assert all(u["reqs"] for u in U), "orphan use case"
        d = write_all(S, key, hr, P, R, US, T, U, PR, skills)
        summary.append((key, os.path.relpath(d, REPO), len(R), len(US), len(T), len(U), len(PR)))
        print("built", key, len(R), len(T), len(PR))
    return summary


if __name__ == "__main__":
    main()
