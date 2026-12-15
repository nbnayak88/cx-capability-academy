#!/usr/bin/env python3
"""Bring the CRM/CX case packs to parity with the HR packs.

Run from the repo root AFTER build_crm_case.py / build_crm_hub.py:
    python3 scripts/crm/build_crm_parity.py [--only CRM01 [--sector energy]]
Adds per case: case deck, solution blueprint, talent architecture, agile and delivery sheets in the workbook,
the wider prompt library, six online viewer pages and five practice-prompt level pages. Safe to re-run.
Viewers are shared (02-CRM*/viewer-assets) to keep the published site under the GitHub Pages size limit.
Everything is generated from the case's own files and is Illustrative, not tenant-tested.
"""
import argparse, collections, csv, glob, html, importlib, io, json, os, re, sys
import openpyxl, xlsxwriter, docx, pptx
from docx.shared import Pt, RGBColor, Inches
from docx.oxml.ns import qn
from pptx.util import Inches as In, Pt as Pp
from pptx.dml.color import RGBColor as PC
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crm_content import STREAMS, SECTORS

e = html.escape
ROOT = glob.glob("02-CRM-*")[0]
HR2 = glob.glob("01-HR-*/HR02-*")[0]
STAMP = "Fictional enterprise. Synthetic data. Illustrative baseline for validation, not tenant-tested."
PHASES = [("DISC", "Discover"), ("PREP", "Prepare"), ("EXPL", "Explore"), ("REAL", "Realize"), ("DEPL", "Deploy"), ("RUN", "Run")]
GATES = {"DISC": "Discover gate", "PREP": "Prepare gate", "EXPL": "Explore gate", "REAL": "Realize gate", "DEPL": "Deploy gate", "RUN": "Value realization review"}

# How each stream's subject evolved (used in the Origin Story prompts).
EVOLUTION = {
 "CRM01": "paper registers, siloed account tables, master data management, single sign-on, consent-aware customer identity",
 "CRM02": "mass mail, email lists, marketing automation, omnichannel journeys, consent-aware AI assistance",
 "CRM03": "contact books, sales force automation, cloud CRM, pipeline analytics, guided selling",
 "CRM04": "counter sales, catalogue ordering, web shops, omnichannel commerce, assisted and composable commerce",
 "CRM05": "complaint registers, call centres, ticketing, omnichannel service, assisted service agents",
 "CRM06": "comment cards, satisfaction surveys, voice-of-customer programmes, experience management, closed-loop action",
 "CRM07": "one-off invoices, recurring billing, subscriptions, usage-based pricing, revenue innovation management",
 "CRM08": "paper orders, ERP sales orders, order management, available-to-promise, connected fulfilment",
 "CRM09": "ledger reports, data warehouses, dashboards, lakehouse analytics, predictive and assisted insight",
 "CRM10": "static websites, portals, mobile apps, low-code experiences, composable work zones",
 "CRM11": "rules engines, predictive scores, chatbots, copilots, governed AI agents",
 "CRM12": "file transfers, point-to-point interfaces, middleware, APIs, event-driven ecosystems",
}
LEVELS = [  # folder, format, name, audience, hours, focus
 ("0-The-Origin-Story", "sprint", "Origin Story", "Anyone curious", "a 2-hour sprint (four 30-minute blocks)", "why the subject matters and how it evolved"),
 ("01-Pre-Foundation", "webinar", "Pre-Foundation", "New learners", "a 10-hour sprint (five 2-hour sessions)", "the basic words and the end-to-end picture"),
 ("02-Foundation", "bootcamp", "Foundation", "Developers and builders", "a 20-hour sprint (ten 2-hour sessions)", "core process, data contracts and configuration"),
 ("03-Essentials", "bootcamp", "Essentials", "Consultants", "a 20-hour sprint (ten 2-hour sessions)", "requirements, fit-gap and end-to-end design"),
 ("04-Advanced", "bootcamp", "Advanced", "Architects", "a 20-hour sprint (ten 2-hour sessions)", "architecture decisions, integration, privacy and failure recovery"),
]


def low(s):
    """Lower-case for mid-sentence use, keeping acronyms such as AI or CPQ."""
    return " ".join(w if len(w) > 1 and w.strip(",.").isupper() else w.lower() for w in s.split())


def rel(p, start):
    return os.path.relpath(p, start).replace(os.sep, "/")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s.replace("<br>", " ")))).strip()


def section(page, sid):
    m = re.search(rf'<section class="article" id="{sid}">(.*?)</section>', page, re.S)
    return m.group(1) if m else ""


def blocks(sec):
    """Paragraphs and tables of a case-page section, in order."""
    out = []
    for m in re.finditer(r"<table[^>]*>(.*?)</table>|<p([^>]*)>(.*?)</p>|<li>(.*?)</li>", sec, re.S):
        if m[1] is not None:
            rows = [[clean(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>", m[1], re.S)]
            out.append({"table": rows})
        else:
            t = clean(m[3] if m[3] is not None else re.sub(r"</b>", ": ", m[4]))
            if t and 'class="btn' not in m[0]:
                out.append({"p": t})
    return out


# ---------------------------------------------------------------- derived delivery content
def story_parts(u):
    m = re.match(r"As the (.*?), I need the following in place: (.*), so that (.*)\.$", u[4])
    return (m[1], m[2], m[3]) if m else (u[2], u[4], "")


def deliverables(c):
    P, code = c["product"], c["code"]
    topic, role = c["topic"], c["roles"]
    spec = {
     "DISC": [("GOV", "Scope statement and phasing roadmap", f"Scope of {topic} for {c['company']}"), ("CHG", "Change approach and stakeholder briefing", "Role-based change approach"), ("VAL", "Business case and benefit register v0", "Value hypotheses with baselines and owners"),
              ("ANL", "Solution vision and to-be architecture", f"{P}, source systems and ownership of each fact"), ("GOV", "Trial or sandbox and fit assumptions", "Assumptions to confirm in Explore"), ("PM", "Initial roadmap and Wave 0 plan", "First 90 days")],
     "PREP": [("GOV", "Project charter and governance model", "Scope, RACI, quality gates and decision rights"), ("PM", "Project plan and Cloud ALM workspace", "Phase plan with owners and dates"), ("GOV", "Team and RACI", "Named owner for each deliverable"),
              ("ENB", "Environment plan and tenant access", f"Development, test and production access for {P}"), ("SEC", "Security and identity approach", "Role design and separation of duties"), ("DM", "Data migration strategy", "Objects, sources, cleansing and reconciliation"),
              ("CHG", "Change and communication plan", "Stakeholder map and calendar"), ("GOV", "AI governance approach", "Use-case register, autonomy levels, human accountability"), ("PM", "Standards and quality plan", "Naming, documentation and acceptance standards")],
     "EXPL": [("CFG", "Fit-to-standard workshops", f"Walk the 10 stages against standard {P}"), ("CFG", "Process model and flows", f"{c['stages'][0]} to {c['stages'][-1]}"), ("CFG", "Requirements baseline and backlog", "Baseline with priorities and owners"), ("INT", "Integration design", "Interfaces, events, error handling and reconciliation"),
              ("DM", "Data model and migration design", "Identifiers, fields and lineage"), ("SEC", "Role and permission design", "Role-based permissions and privacy controls"), ("ANL", "Measures and analytics definitions", "Definitions, denominators and lineage"), ("TST", "Test strategy and plan", "Cycles, entry and exit criteria, defects"),
              ("CHG", "Change impact analysis", "Impacted roles and training needs"), ("GOV", "AI use-case register and risk classification", "Each agent classified by autonomy, data and impact")],
     "REAL": [("CFG", f"Configuration: {c['stages'][i]} and {c['stages'][i+1]}", f"Build in {P} with evidence per requirement") for i in range(0, 6, 2)]
             + [("INT", "Source-system integration build", "Mapped fields arrive without manual re-keying"), ("INT", "Event and error handling", "Retry, acknowledgement and reconciliation"), ("SEC", "Access, consent and privacy controls", "Controls built and evidenced"), ("DM", "Migration build and mock loads", "Mock loads with reconciliation"),
                ("TST", "Test scripts and test data", "Scripts for every requirement plus cross-cutting"), ("TST", "Unit and integration test execution", "Defects logged and retested"), ("TST", "User acceptance test execution", "Business roles run the scripts"), ("TST", "Security, privacy and AI testing", "Permission, privacy and AI behaviour tests"),
                ("ENB", "Training build", "Role-based materials"), ("CHG", "Role-based change and readiness", "Readiness measured by role"), ("ANL", "Reporting and dashboards", "Operational reporting with lineage"), ("PM", "Traceability and status in Cloud ALM", "Requirement to test links kept current"), ("GOV", "Realize gate readiness pack", "Test result, defects and security evidence")],
     "DEPL": [("PM", "Cutover plan", "Sequenced tasks, owners and timings"), ("TST", "Cutover rehearsal", "At least one dress rehearsal"), ("TST", "Rollback plan and rehearsal", "Named decision point and tested steps"), ("DM", "Final load and reconciliation", "Final load checked against source"),
              ("GOV", "Go/no-go criteria and decision record", "Criteria, evidence and approver"), ("ENB", "Hypercare and support handover", "Support structure and service levels"), ("CHG", "Go-live communication and floor support", "Customers and teams informed"), ("GOV", "Deploy gate sign-off", "Open items accepted by owners")],
     "RUN": [("GOV", "Support model and managed services", "Steady-state support and release management"), ("CFG", "Release adoption", f"Adopt {P} release changes"), ("ANL", "KPI and adoption dashboards", "Measures reviewed with owners"), ("GOV", "AI monitoring and review cadence", "Agents, prompts and incidents reviewed"),
             ("VAL", "Benefit tracking", "Benefit register with baseline and owner"), ("VAL", "Value realization review", "Acceptance and decision to replicate")],
    }
    owner = {"GOV": 0, "PM": 0, "VAL": 0, "CHG": 11, "ANL": 4, "CFG": 10, "INT": 6, "DM": 2, "SEC": 5, "ENB": 11, "TST": 4}
    out = []
    for ph, _ in PHASES:
        n = collections.Counter()
        for typ, name, desc in spec[ph]:
            n[typ] += 1
            p = role[owner[typ] % len(role)]
            out.append([f"SL-{ph}-{typ}-{n[typ]:02d}", ph, typ, name, desc + ".", p["name"], p["id"], GATES[ph], f"Accepted by {p['name']}; evidence stored.", "Review record and sign-off.", "Not started"])
    assert len(out) == 55
    return out


def gates():
    d = [("Discover", "Scope drafted; sponsor named; baseline sources identified.", "Business case and scope accepted.", "Programme Sponsor; Product Owner; Finance Partner", "Stop if no accountable sponsor or no baseline."),
         ("Prepare", "Charter, plan, RACI, environments and security approach agreed.", "Preparation sign-off and AI governance approach.", "Programme Sponsor; Solution Architect; Security Lead", "Stop if tenant access or owners are missing."),
         ("Explore", "Fit-to-standard held; requirements, design and test strategy drafted.", "Signed baseline and design decisions.", "Programme Sponsor; Product Owner; Solution Architect", "Pivot if a Must requirement has no accepted design."),
         ("Realize", "Build complete; test cycles run.", "Test results, defects and security evidence.", "Test Lead; Security Lead; Product Owner", "Stop if critical defects or privacy findings are open."),
         ("Deploy", "Cutover and rollback rehearsed; support ready.", "Go/no-go record.", "Programme Sponsor; Programme Manager", "Roll back at the named decision point if criteria fail."),
         ("Run", "Measures live with owners.", "Benefit register and review minutes.", "Programme Sponsor; Finance Partner", "Rework or stop features that show no value or raise harm.")]
    return [[f"{GATES[PHASES[i][0]]}", n, a, b, c, s] for i, (n, a, b, c, s) in enumerate(d)]


def raci(c):
    cols = ["Programme Sponsor", "Product Owner", "Programme Manager", "Solution Architect", "Application Lead", "Integration Lead", "Security Lead", "Data Lead", "Test Lead", "Change Lead", "AI Governance Lead"]
    rows = [("Scope, charter and governance", "A R R C C C C C C C C"), ("Business case and benefit register", "A R C C I I I I I I I"), ("Solution vision and architecture", "I C C A R R C C I I C"), ("Fit-to-standard and requirements", "A R C R R C C C C C C"),
            ("Integration design and build", "I I C A C R C C C I I"), ("Data model and migration", "I C C C C C C A C I I"), ("Security, privacy and consent", "I C I C C C A C C I C"), (f"{c['product']} configuration", "I C C C A R C C C I I"),
            ("AI use-case register and testing", "A C I C C C C C C I R"), ("Test strategy and execution", "I C C C C C C C A I C"), ("Training, change and readiness", "I C C I C I I I I A C"), ("Cutover, rollback and go/no-go", "A R R C C R C R R C C"),
            ("Hypercare and release adoption", "I C R C R R C C C C I"), ("Value tracking", "A R C I I I I I I I C")]
    return ["Deliverable group"] + cols, [[a] + b.split() for a, b in rows]


def wave0(c):
    s = c["stages"]
    r = [("Weeks 1-2", "Name owners and baselines", "Discover", "Programme Sponsor", "Owners and baselines recorded."), ("Weeks 1-2", f"Agree scope and phasing for {c['segs'][0]}", "Discover", "Product Owner", "Scope accepted."),
         ("Weeks 2-3", "Solution vision and fit assumptions", "Discover", "Solution Architect", "Ownership of each fact agreed."), ("Weeks 3-4", "Discover gate", "Discover", "Programme Sponsor", "Gate passed or pivot recorded."),
         ("Weeks 3-5", "Charter, governance and RACI", "Prepare", "Programme Manager", "Charter and RACI signed."), ("Weeks 4-6", "Identifiers, master data and source inventory", "Prepare", "Data Lead", "Identifier policy agreed."),
         ("Weeks 4-6", "Environments and secure connectivity", "Prepare", "Integration Lead", "Access confirmed and owned."), ("Weeks 5-7", "AI governance approach and register", "Prepare", "AI Governance Lead", "Autonomy levels and owners agreed."),
         ("Weeks 6-7", "Change plan and standards", "Prepare", "Change Lead", "Plan agreed."), ("Week 8", "Prepare gate", "Prepare", "Programme Sponsor", "Gate passed."),
         ("Weeks 8-10", f"Fit-to-standard: {s[0]} to {s[4]}", "Explore", "Solution Architect", "Fit or gap decision per stage."), ("Weeks 9-11", f"Fit-to-standard: {s[5]} to {s[9]}", "Explore", "Solution Architect", "Fit or gap decision per stage."),
         ("Weeks 10-12", "Requirements baseline, test strategy, AI register", "Explore", "Product Owner", "Each requirement mapped to a test."), ("Week 13", "Explore gate", "Explore", "Programme Sponsor", "Build starts only after sign-off.")]
    return [[w, a, p, o, x] for w, a, p, o, x in r]


ROADMAP = [["Wave 0 (first 90 days)", "Discover, Prepare, Explore", "Owners, baselines, data, connectivity, fit-to-standard", "Explore gate", "Defined: 90 days"],
           ["Wave 1", "Realize, Deploy", "Must requirements", "Realize gate; Deploy gate", "To be baselined in Explore (estimate)"],
           ["Wave 2", "Realize, Deploy, Run", "Should requirements and bounded AI assistance", "Realize gate; Deploy gate", "To be baselined in Explore (estimate)"],
           ["Wave 3", "Run", "Could requirements and further analytics", "Value realization review", "To be baselined in Explore (estimate)"]]


def templates(c):
    out = []
    for i, s in enumerate(c["stages"]):
        for kind, purpose, fields in (("design", "Record the design decision for", "Requirement IDs, current step, proposed step, owner, data used, exception path, decision, date"),
                                      ("evidence", "Record test and acceptance evidence for", "Requirement ID, test ID, tester, date, result, defect ID, reviewer, sign-off")):
            p = c["roles"][i % len(c["roles"])]
            out.append([f"TPL-{c['code']}-{len(out)+1:02d}", f"{s} {kind} template", f"{purpose} {low(s)}.", fields, s, f"{c['sector']}: {c['segs'][i % 3]}", p["id"]])
    return out


def library(c):
    """The wider prompt library: same categories as the HR packs, plus the case's use-case prompts."""
    rows, code, P = [], c["code"], c["product"]
    ctx = f"Context: {c['company']} ({c['sector']}, fictional), {P}. Use synthetic data only and label assumptions."

    def add(cat, title, owner, stage, link, text, out, check):
        rows.append([f"PRM-{code}-{len(rows)+1:03d}", cat, title, owner, stage, link, f"{text} {ctx}", out, check])
    reqs = collections.defaultdict(list)
    for r in c["spec"]["requirements"]:
        reqs[(r["persona"], r["stage"])].append(r)
    for p in c["roles"] + c["ai"]:
        for s in c["stages"]:
            r = reqs[(p["id"], s)][0]
            add("Stage prompt", f"{p['name']}: {s}", p["id"], s, r["id"], f"You support the {p['name']} at the stage '{s}'. Requirement {r['id']}: {r['text']} List the open questions, the data needed, the exception path and how it will be verified.", "Questions, data, exceptions and verification.", f"{p['name']} reviews before use.")
    for d in c["deliv"]:
        add("SAP Activate prompt", f"{d[0]} {d[3]}", d[6], dict(PHASES)[d[1]], d[0], f"Draft the deliverable '{d[3]}' ({d[4]}) for the {dict(PHASES)[d[1]]} phase. Include owner, inputs, content outline and acceptance evidence.", "Draft outline for the owner.", f"{d[5]} approves.")
    for t in c["tpl"]:
        add("Template prompt", t[1], t[6], t[4], t[0], f"Fill a draft of the {t[1]} with the fields: {t[3]}. Leave unknown fields blank and list them.", "Draft template with gaps listed.", "A named owner completes and signs it.")
    for u in c["spec"]["usecases"]:
        add("Agent system prompt", u["name"], u["owner"], u["stage"], u["id"], f"You are the {u['name']}. Autonomy: {u['level']}. You may: {u['does']} You must never: {u['never']}. Guardrail: {u['guard']} Stop and hand over when inputs are missing.", "A bounded recommendation or draft.", f"{u['owner_name']} decides.")
    for u in c["spec"]["usecases"]:
        add("Agent evaluation prompt", f"Evaluate: {u['name']}", u["owner"], u["stage"], u["id"], f"Write 8 test cases for the {u['name']}: normal, missing data, wrong data, permission breach, and an attempt to make it do this: {u['never']}. Give the expected safe behaviour.", "Test table with expected behaviour.", f"{u['owner_name']} and the AI governance lead review.")
    for t in ["Draft job descriptions", "Check skill gaps", "Plan a learning path", "Compare two career paths", "Write competency indicators", "Map personas to jobs", "Review grade expectations", "Plan succession cover", "Draft interview questions from criteria", "Build a role-readiness checklist"]:
        add("Talent architecture prompt", t, c["roles"][0]["id"], "Talent", "Talent architecture", f"{t} for the {c['topic']} roles in this case. Use only the case's job codes and skills. Do not infer personal characteristics.", "Draft for review.", "A people owner reviews; no decision is automated.")
    for u in c["spec"]["prompts"]:
        add("Use-case prompt", f"{u['kind']}: {u['usecase']}", u["persona"], u["stage"], u["usecase"], u["prompt"] + " " + u["guard"], "As described in the prompt.", u["human"])
    return rows


PROMPT_HEAD = ["Prompt ID", "Category", "Title", "Owner", "Stage or phase", "Linked item", "Prompt", "Expected output", "Human check"]


# ---------------------------------------------------------------- talent architecture
def talent(c):
    src = openpyxl.load_workbook(glob.glob(f"{HR2}/*-{c['sector_slug']}/05-Ultimate/bootcamp/{c['prefix']}-smartrecruiters/talent/*.xlsx")[0], data_only=True)
    S = {ws.title: [list(r) for r in ws.iter_rows(values_only=True)] for ws in src}
    code, P = c["code"], c["product"]
    drop_fam = {r[1] for r in S["Job Families"][1:] if str(r[2]).startswith("Recruiting")}
    jobs = [r for r in S["Jobs"][1:] if r[2] not in drop_fam]
    fam_cx, fam_ai = f"Customer Experience: {c['topic']}".replace("Customer Experience: customer ", "Customer Experience: "), "AI and Responsible Automation in CX"
    grade = lambda n: 9 if re.search(r"Lead|Owner", n) else (8 if "Officer" in n else 6)
    gl = {r[0]: r for r in S["Grades"][1:]}
    new = {}
    for fam, people in ((fam_cx, c["roles"]), (fam_ai, c["ai"])):
        for p in people:
            g = gl[f"G{grade(p['name'])}"]
            code_j = f"JC-{code}-{len(jobs)+1:03d}"
            title = p["name"] if p["name"] not in {r[1] for r in jobs} else p["name"] + " (CX)"
            jobs.append([code_j, title, fam, p["lime"].replace(" Architect", ""), g[0], g[1][0], g[2], 2, "Professionals", "No", "No", "Experienced hiring", g[6], "Customer experience and AI"])
            new[p["id"]] = (code_j, title, fam, grade(p["name"]))
    jobs = [[f"JC-{code}-{i:03d}"] + r[1:] for i, r in enumerate(jobs, 1)]
    jid = {r[1]: r[0] for r in jobs}
    fams = [r for r in S["Job Families"][1:] if r[1] not in drop_fam]
    for fam in (fam_cx, fam_ai):
        mine = [r for r in jobs if r[2] == fam]
        gs = [int(r[4][1:]) for r in mine]
        fams.append([f"JF-{code}-{len(fams)+1:02d}", fam, "Customer experience and AI", "; ".join(sorted({r[3] for r in mine})), len(mine), min(gs), max(gs), 0])
    old_skills = [r for r in S["Skill Taxonomy"][1:] if not str(r[1]).startswith("Recruiting")]
    skills = [r for r in old_skills if not re.search(r"recruit|candidate|hiring|assessment of applicants", " ".join(map(str, r)), re.I)]
    for s in c["stages"]:
        skills.append(["", "Customer experience skills", s, f"{s}: design", "Functional", f"Design {low(s)} on {P} with owners, data and exceptions.", "Reviewed design with traceable requirements."])
        skills.append(["", "Customer experience skills", s, f"{s}: operation", "Digital", f"Run and improve {low(s)} with measures and controls.", "Observed task and a recorded improvement."])
    old_ids = {r[0]: r[3] for r in S["Skill Taxonomy"][1:]}
    for i, r in enumerate(skills, 1):
        r[0] = f"SK-{code}-{i:03d}"
    sid = {r[3]: r[0] for r in skills}
    cx = [r for r in skills if r[1] == "Customer experience skills"]
    ai_sk = [r for r in skills if str(r[1]).startswith("AI")]
    core = [r for r in skills if str(r[1]).startswith("Core")]
    prof, role_matrix = [], []
    for title, code_j in jid.items():
        old = [r for r in S["Job Skill Profiles"][1:] if r[1] == title and old_ids.get(r[2]) in sid]
        if old and title not in {x[1] for x in new.values()}:
            have = [[code_j, title, sid[old_ids[r[2]]], old_ids[r[2]], r[4]] for r in old]
        else:
            have = []
        k = list(jid).index(title)
        pool = core if title not in {x[1] for x in new.values()} else cx[(k * 2) % 20:] + cx[:(k * 2) % 20]
        for extra in pool + core:
            if len(have) >= 3:
                break
            if extra[0] not in {h[2] for h in have}:
                have.append([code_j, title, extra[0], extra[3], 3])
        prof += have
    for n, p in enumerate(c["roles"] + c["ai"]):
        pool = [cx[(n * 2) % 20], cx[(n * 2 + 1) % 20], (ai_sk if p in c["ai"] else core)[n % len(ai_sk if p in c["ai"] else core)]]
        role_matrix += [[p["id"], p["name"], s[0], s[3], 4 if i == 0 else 3] for i, s in enumerate(pool)]
    paths = [r for r in S["Career Paths"][1:] if r[1] in jid and r[3] in jid]
    for fam in (fam_cx, fam_ai):
        mine = sorted((r for r in jobs if r[2] == fam), key=lambda r: int(r[4][1:]))
        for a in mine:
            up = next((b for b in mine if int(b[4][1:]) > int(a[4][1:])), None)
            if up:
                paths.append([fam, a[1], a[4], up[1], up[4], "Vertical (same family)", "Proposed; subject to selection, evidence gates and approval"])
    mapping = []
    hr_map = {r[2]: r[4] for r in S["Persona Mapping"][1:]}
    for p in c["spec"]["personas"]:
        if p["group"] == "Case-study persona":
            fam = str(hr_map.get(p["des"], "Business leadership (sector or corporate)"))
            if fam.startswith("Candidate"):
                fam = "Customer voice (outside the job architecture)"
            mapping.append([p["id"], p["name"], p["des"], p["group"], fam, p["des"], None, "Case persona; designation to be matched to a job code in Explore"])
    for p in c["roles"] + c["ai"]:
        code_j, title, fam, g = new[p["id"]]
        mapping.append([p["id"], p["name"], p["des"], p["group"], fam, title, g, "Role persona mapped to a job"])
    frame = [["Attribute", "Definition", "Values", "Owner", "Proposed Employee Central mapping", f"Proposed {P} use"],
             ["Job family", "Group of jobs with related work and career paths", f"{len(fams)} families", "Workforce planning owner", "Job classification field (proposed)", "Team and territory grouping (to confirm)"],
             ["Job", "One code per job", f"{len(jobs)} jobs", "Job owner", "Job code (proposed)", "Role assignment reference (to confirm)"],
             ["Grade and band", "Size of job: scope and authority", "G1 to G12 in bands A to D", "Compensation owner", "Pay grade field (proposed)", "Not used"],
             ["Skill", "Observable capability", f"{len(skills)} skills", "Learning owner", "Skills profile (proposed)", "Assignment and training reference (to confirm)"],
             ["Proficiency", "Depth of a skill", "Levels 1 to 5", "Learning owner", "Proficiency scale (proposed)", "Not used"],
             ["Competency", "Behaviour expected at each band", f"{len(S['Competency Model'])-1} competencies", "Talent owner", "Competency library (proposed)", "Not used"],
             ["Evidence gate", "Proof needed before a person starts", "Yes or No", "Evidence gate owner", "Certification record (proposed)", "Access gating (to confirm)"]]
    out = collections.OrderedDict()
    out["Classification Framework"] = frame
    out["Grades"] = S["Grades"]
    out["Job Families"] = [S["Job Families"][0]] + [[f"JF-{code}-{i:02d}"] + r[1:] for i, r in enumerate(fams, 1)]
    out["Jobs"] = [S["Jobs"][0]] + jobs
    out["Skill Taxonomy"] = [S["Skill Taxonomy"][0]] + skills
    out["Proficiency Scale"] = S["Proficiency Scale"]
    out["Competency Model"] = [[v.replace("candidates, employees and customers", "customers and colleagues") if isinstance(v, str) else v for v in r] for r in S["Competency Model"]]
    out["Band Expectations"] = [[v.replace("candidates, employees and customers", "customers and colleagues") if isinstance(v, str) else v for v in r] for r in S["Band Expectations"]]
    out["Role Skill Matrix"] = [S["Role Skill Matrix"][0]] + role_matrix
    out["Job Skill Profiles"] = [S["Job Skill Profiles"][0]] + prof
    out["Career Paths"] = [S["Career Paths"][0]] + paths
    out["Persona Mapping"] = [S["Persona Mapping"][0]] + mapping
    # integrity
    assert len(jid) == len(jobs), "duplicate job title"
    assert {r[2] for r in prof} | {r[2] for r in role_matrix} <= set(sid.values())
    assert len(mapping) == len(c["spec"]["personas"]), (len(mapping), len(c["spec"]["personas"]))
    assert not re.search(r"smartrecruiters|candidate", json.dumps(out, default=str), re.I), re.findall(r".{60}(?:smartrecruiters|candidate).{30}", json.dumps(out, default=str), re.I)[:3]
    return out


# ---------------------------------------------------------------- workbooks
def xlsx(path, sheets, formulas=None):
    wb = xlsxwriter.Workbook(path, {"strings_to_formulas": False, "strings_to_urls": False})
    head = wb.add_format({"bold": True, "font_color": "white", "bg_color": "#2E5A12", "text_wrap": True, "valign": "top"})
    cell = wb.add_format({"text_wrap": True, "valign": "top"})
    wss = {}
    for name, rows in sheets.items():
        ws = wss[name] = wb.add_worksheet(name)
        width = max(len(r) for r in rows)
        for i in range(width):
            longest = max((len(str(r[i])) for r in rows[1:60] if i < len(r) and r[i] is not None), default=10)
            ws.set_column(i, i, min(max(longest, 12), 70) if len(rows) > 1 else 100)
        for y, r in enumerate(rows):
            for x, v in enumerate(r):
                f = (formulas or {}).get((name, y, x))
                if f:
                    ws.write_formula(y, x, f, cell, v)
                else:
                    ws.write(y, x, "" if v is None else v, head if y == 0 else cell)
        if len(rows) > 1:
            ws.freeze_panes(1, 0)
            ws.autofilter(0, 0, len(rows) - 1, width - 1)
    wb.close()


def delivery_workbook(c):
    path = c["workbook"]
    src = openpyxl.load_workbook(path, data_only=True, read_only=True)
    keep = ["Read Me", "Personas", "Requirements", "User Stories", "Test Scripts", "AI Use Cases", "Fit-Gap", "Activate Plan", "RAID", "Traceability"]
    S = {n: [list(r) for r in src[n].iter_rows(values_only=True)] for n in keep}
    src.close()
    reqs, stories = S["Requirements"][1:], S["User Stories"][1:]
    tests = [r[:8] for r in S["Test Scripts"]]
    cycle = {"Inspection": "Unit", "Test": "Integration", "Walkthrough": "User acceptance", "Demonstration": "User acceptance", "Analysis": "Integration"}
    S["Test Scripts"] = [tests[0] + ["Scenario type", "Test cycle"]] + [r + ["Cross-cutting" if r[1] == "Cross-cutting" else "Positive", "User acceptance" if r[1] == "Cross-cutting" else cycle.get(r[4], "Integration")] for r in tests[1:]]
    prio = {r[0]: r[5] for r in reqs}
    wave = {"Must": "Wave 1", "Should": "Wave 2", "Could": "Wave 3"}
    build = [d[0] for d in c["deliv"] if d[1] == "REAL" and d[2] == "CFG"]
    stages = c["stages"]
    test_of = {r[1]: r[0] for r in tests[1:] if r[1] != "Cross-cutting"}
    agile = []
    for u in stories:
        who, need, value = story_parts(u)
        si = stages.index(u[3])
        agile.append([u[0], 0, f"EP-{si+1:02d}", u[3], u[2], who, need, value, u[4], f"AC1: Given {low(u[3])} is in scope, when the step runs, then {need[:1].lower()+need[1:]}. AC2: {u[5]}", prio[u[1]], wave[prio[u[1]]], "Realize", build[si % len(build)], test_of[u[1]], "", "", "Backlog", "Yes" if len(need) > 150 or need.count(" and ") > 1 else "No", u[1]])
    order = {"Must": 0, "Should": 1, "Could": 2}
    for rank, a in enumerate(sorted(agile, key=lambda a: (order[a[10]], a[2], a[0])), 1):
        a[1] = rank
    n = len(agile) + 1
    S["User Stories (Agile)"] = [["Story ID", "Rank", "Epic ID", "Epic (Lifecycle Stage)", "Persona ID", "As A (Persona)", "I Need / I Want", "So That (Value)", "Full User Story", "Acceptance Criteria", "Priority (MoSCoW)", "Wave (Release)", "Activate Phase", "Build Deliverable", "Test ID", "Story Points", "Sprint", "Status", "Split Flag (INVEST)", "Requirement ID"]] + agile
    forms = {}
    A = "'User Stories (Agile)'!"
    epics = [["Epic ID", "Epic (Lifecycle Stage)", "Epic Goal", "Stories", "Must", "Should", "Could", "Personas Involved"]]
    lanes = ["Backlog", "Ready", "In Progress", "In Test", "In Review", "Done"]
    board = [["Epic ID", "Epic"] + lanes + ["Total"]]
    for i, s in enumerate(stages):
        eid, mine = f"EP-{i+1:02d}", [a for a in agile if a[3] == s]
        cnt = collections.Counter(a[10] for a in mine)
        y = i + 1
        epics.append([eid, s, f"{s} works for {c['segs'][i % 3]} with a named owner and evidence.", len(mine), cnt["Must"], cnt["Should"], cnt["Could"], len({a[4] for a in mine})])
        forms[("Epics", y, 3)] = f"=COUNTIF({A}$C$2:$C${n},A{y+1})"
        for x, pr in enumerate(["Must", "Should", "Could"], 4):
            forms[("Epics", y, x)] = f'=COUNTIFS({A}$C$2:$C${n},$A{y+1},{A}$K$2:$K${n},"{pr}")'
        board.append([eid, s] + [len(mine) if l == "Backlog" else 0 for l in lanes] + [len(mine)])
        for x, l in enumerate(lanes, 2):
            forms[("Agile Board", y, x)] = f'=COUNTIFS({A}$C$2:$C${n},$A{y+1},{A}$R$2:$R${n},"{l}")'
        forms[("Agile Board", y, 8)] = f"=SUM(C{y+1}:H{y+1})"
    S["Epics"], S["Agile Board"] = epics, board
    S["Agile Notes"] = [["Topic", "Note"], ["How the sheets relate", "Requirements is the source. User Stories and User Stories (Agile) are drafts made from it, one for one."],
                        ["Story format", "As a persona, I need the requirement, so that the stage value is met."], ["Epics", "The ten stages are epics EP-01 to EP-10."], ["Rank", "Must, then Should, then Could, then stage order."],
                        ["Story points and sprint", "Blank on purpose: the delivery team estimates."], ["Status and board", "Change a story status and the board counts update in Excel."], ["Split flag", "Marks stories that look too large; split them during refinement."],
                        ["Draft status", "Generated drafts. Refine them with the persona before use."]]
    S["Templates"] = [["Template ID", "Name", "Purpose", "Fields", "Stage", "Sector example", "Owner persona"]] + c["tpl"]
    S["Deliverables"] = [["Deliverable ID", "Phase", "Type", "Deliverable", "Description", "Owner role", "Owner persona", "Gate", "Acceptance", "Evidence", "Status"]] + c["deliv"]
    S["Gates"] = [["Gate", "Phase", "Entry criteria", "Evidence", "Approvers", "Stop or pivot"]] + gates()
    h, rows = raci(c)
    S["RACI"] = [h] + rows
    S["Wave 0 Plan"] = [["When", "Activity", "Phase", "Owner", "Exit criterion"]] + wave0(c)
    S["Roadmap Waves"] = [["Wave", "Phases", "Scope", "Gates", "Duration"]] + ROADMAP
    S["AI Prompts"] = [PROMPT_HEAD] + c["lib"]
    texts = [r[4] for r in reqs]
    uniq = len(set(texts))
    chk = lambda ok: "PASS" if ok else "REVIEW"
    S["QA Checks"] = [["Check", "Result"], ["Requirements = 500", chk(len(reqs) == 500)], ["Requirement IDs unique", chk(len({r[0] for r in reqs}) == len(reqs))],
                      [f"Requirement texts unique ({uniq} of {len(reqs)} are distinct)", chk(uniq == len(reqs))], ["User stories match requirements one to one", chk([u[1] for u in stories] == [r[0] for r in reqs])],
                      ["Every requirement has a test", chk(all(r[0] in test_of for r in reqs))], ["Every persona has a requirement", chk({p["id"] for p in c["spec"]["personas"]} <= {r[1] for r in reqs})],
                      ["Deliverables = 55 with unique IDs", chk(len({d[0] for d in c["deliv"]}) == 55)], ["Epic totals equal story count", chk(sum(x[3] for x in epics[1:]) == len(agile))]]
    S["Read Me"] = [[f"{c['company']}: {c['code']} {c['stream']} delivery workbook ({c['product']})"], [STAMP], ["Test status is Not run and deliverables are Not started."],
                    [f"Counts: {len(c['spec']['personas'])} personas, {len(reqs)} requirements, {len(stories)} stories, {len(tests)-1} tests, {len(c['spec']['usecases'])} AI use cases, {len(c['lib'])} prompts."]]
    order_s = ["Read Me", "Personas", "Requirements", "User Stories", "User Stories (Agile)", "Epics", "Agile Board", "Agile Notes", "AI Use Cases", "AI Prompts", "Test Scripts", "Fit-Gap", "Activate Plan", "Deliverables", "Gates", "RAID", "RACI", "Wave 0 Plan", "Roadmap Waves", "Templates", "Traceability", "QA Checks"]
    xlsx(path, collections.OrderedDict((k, S[k]) for k in order_s), forms)
    return S


# ---------------------------------------------------------------- deck and blueprint
def deck_content(c, S, T):
    spec, k = c["spec"], f"{c['stream']} · {c['sector'].upper()}"
    st, ar, fg = (blocks(section(c["page"], x)) for x in ("story", "architecture", "fitgap"))
    ctx = next(b["table"] for b in blocks(section(c["page"], "context")) if "table" in b)
    paras = lambda b, n: [x["p"] for x in b if "p" in x][:n]
    tbl = lambda b: next((x["table"] for x in b if "table" in x), None)
    prio = collections.Counter(r[5] for r in S["Requirements"][1:])
    s = []
    add = lambda kick, title, bullets=None, table=None: s.append({"kicker": kick, "title": title, **({"bullets": bullets} if bullets else {}), **({"table": table} if table else {})})
    add(f"SUCCESSLABS ACADEMY · {k}", f"{c['company']}: {c['product']}", [c["name"], STAMP])
    add("SUMMARY", "What this pack holds", [f"{len(spec['personas'])} personas and {len(spec['requirements'])} business requirements", f"{len(S['User Stories'])-1} user stories and {len(S['Test Scripts'])-1} test scripts", f"{len(spec['usecases'])} AI agentic use cases and {len(c['lib'])} prompts", f"{len(c['deliv'])} SAP Activate deliverables and 6 quality gates"])
    add("CONTEXT", "Enterprise context", table=ctx[:8])
    add("CASE STORY", "The decision in front of us", paras(st, 3))
    add("ARCHITECTURE", "How the solution is shaped", paras(ar, 4))
    add("ARCHITECTURE", "Who owns each decision", table=tbl(ar))
    ft = tbl(fg)
    add("FIT-GAP", "Fit-gap and decisions", table=[[r[0], r[2], r[3]] for r in ft[:7]])
    add("FIT-GAP", "Fit-gap and decisions (continued)", table=[[r[0], r[2], r[3]] for r in ft[:1] + ft[7:13]])
    add("PEOPLE", "Personas by group", table=[["Group", "Personas"]] + [[g, n] for g, n in collections.Counter(p["group"] for p in spec["personas"]).items()])
    add("REQUIREMENTS", "Requirements by stage", table=[["Stage", "Requirements"]] + [[x, sum(r["stage"] == x for r in spec["requirements"])] for x in c["stages"]])
    add("REQUIREMENTS", "Priority mix", table=[["Priority", "Count"]] + [[p, prio[p]] for p in ("Must", "Should", "Could")])
    add("QUALITY", "Quality checks", table=S["QA Checks"])
    uc = [["Use case", "Autonomy", "Owner"]] + [[u["name"], u["level"], u["owner_name"]] for u in spec["usecases"]]
    add("AI", "AI agentic use cases", table=uc[:7])
    add("AI", "AI agentic use cases (continued)", table=uc[:1] + uc[7:])
    add("DELIVERY", "SAP Activate deliverables", table=[["Phase", "Deliverables", "Gate"]] + [[n, sum(d[1] == p for d in c["deliv"]), GATES[p]] for p, n in PHASES])
    add("DELIVERY", "Quality gates", table=[[r[0], r[5]] for r in [["Gate", "", "", "", "", "Stop or pivot"]] + gates()])
    add("DELIVERY", "First 90 days", table=[["When", "Activity", "Owner"]] + [[w[0], w[1], w[3]] for w in wave0(c)][:7])
    add("DELIVERY", "Roadmap waves", table=[["Wave", "Scope", "Duration"]] + [[r[0], r[2], r[4]] for r in ROADMAP])
    add("TALENT ARCHITECTURE", "Job families", table=[["Job family", "Jobs"]] + [[r[1], r[4]] for r in T["Job Families"][1:]])
    add("TALENT ARCHITECTURE", "What it covers", [f"{len(T['Jobs'])-1} jobs across {len(T['Job Families'])-1} families", f"{len(T['Skill Taxonomy'])-1} skills and {len(T['Competency Model'])-1} competencies", f"{len(T['Career Paths'])-1} proposed career paths", "A starting taxonomy for validation workshops"])
    add("RAID", "Top risks and dependencies", table=[[r[0], r[1], r[3]] for r in S["RAID"][:7]])
    add("CLOSE", "Decide, test, then scale", ["Name the accountable owners and baselines", "Run fit-to-standard on the ten stages", "Confirm fit in a tenant before any commitment", "Scale only what shows value without harm"])
    return s


def make_pptx(path, slides):
    prs = pptx.Presentation()
    prs.slide_width, prs.slide_height = In(13.333), In(7.5)
    for s in slides:
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = PC(0x10, 0x24, 0x0A)

        def text(x, y, w, h, lines, size, color, bold=False):
            tf = sl.shapes.add_textbox(In(x), In(y), In(w), In(h)).text_frame
            tf.word_wrap = True
            for i, line in enumerate(lines):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = line
                p.space_after = Pp(8)
                p.font.size, p.font.bold, p.font.name = Pp(size), bold, "Comfortaa"
                p.font.color.rgb = PC.from_string(color)
        text(0.7, 0.35, 12, 0.4, [s["kicker"]], 13, "D9F5A8")
        text(0.7, 0.75, 12, 1.1, [s["title"]], 30, "C6EE74", True)
        if s.get("bullets"):
            size = 14 if sum(map(len, s["bullets"])) > 700 else 18
            text(0.7, 2.0, 12, 4.9, ["• " + b for b in s["bullets"]], size, "FFFFFF")
        if s.get("table"):
            rows = s["table"]
            chars = sum(len(str(v)) for r in rows for v in r)
            size = 9 if chars > 1100 else (11 if chars > 600 else 13)
            n = len(rows[0])
            t = sl.shapes.add_table(len(rows), n, In(0.7), In(1.95), In(11.9), In(min(0.36 * len(rows), 4.9))).table
            widths = [max(max(len(str(r[i])) for r in rows), 8) ** 0.7 for i in range(n)]
            for i, w in enumerate(widths):
                t.columns[i].width = int(In(11.9) * w / sum(widths))
            for y, r in enumerate(rows):
                for x, v in enumerate(r):
                    cell = t.cell(y, x)
                    cell.text = str(v)
                    f = cell.text_frame.paragraphs[0].font
                    f.size, f.name = Pp(size), "Comfortaa"
        text(0.7, 7.0, 12, 0.35, ["SuccessLabs Academy · " + STAMP], 9, "D9F5A8")
    prs.save(path)


def doc_content(c, S, T):
    spec, B = c["spec"], []
    H = lambda t: B.append({"h": t})
    P = lambda t: B.append({"p": t})
    TB = lambda t: B.append({"table": t})
    sec = lambda title, sid: (H(title), B.extend(blocks(section(c["page"], sid))))
    H("About this document")
    P(f"Solution blueprint for {c['company']}: {c['name']} on {c['product']}. {STAMP}")
    H("Summary")
    P(f"{len(spec['personas'])} personas, {len(spec['requirements'])} business requirements, {len(S['User Stories'])-1} user stories, {len(S['Test Scripts'])-1} test scripts, {len(spec['usecases'])} AI agentic use cases and {len(c['deliv'])} SAP Activate deliverables.")
    sec("Enterprise context", "context")
    sec("The decision", "story")
    sec("Architecture", "architecture")
    sec("Fit-gap and decisions", "fitgap")
    H("Personas")
    TB([["ID", "Name", "Designation", "Group"]] + [[p["id"], p["name"], p["des"], p["group"]] for p in spec["personas"]])
    H("Business requirements")
    P("Requirements cover ten stages. The full list is in Appendix A.")
    TB([["Stage", "Requirements"]] + [[x, sum(r["stage"] == x for r in spec["requirements"])] for x in c["stages"]])
    H("User stories and test scripts")
    P("One story and one test per requirement, plus cross-cutting tests. Both are drafts for refinement; no test has been run.")
    TB([[r[1], r[3], r[7]] for r in S["Test Scripts"][:1]] + [[r[1], r[3], r[7]] for r in S["Test Scripts"][1:] if r[1] == "Cross-cutting"])
    H("AI agentic use cases")
    TB([["Use case", "Autonomy", "Owner", "Does", "Never does"]] + [[u["name"], u["level"], u["owner_name"], u["does"], u["never"]] for u in spec["usecases"]])
    H("SAP Activate delivery plan")
    TB([["ID", "Deliverable", "Owner", "Gate"]] + [[d[0], d[3], d[5], d[7]] for d in c["deliv"]])
    H("Quality gates")
    TB([["Gate", "Phase", "Entry criteria", "Evidence", "Approvers", "Stop or pivot"]] + gates())
    H("First 90 days (Wave 0)")
    TB(S["Wave 0 Plan"])
    H("Roadmap waves")
    TB(S["Roadmap Waves"])
    H("Risks, assumptions and dependencies")
    TB(S["RAID"])
    H("Talent architecture")
    P(f"{len(T['Jobs'])-1} jobs, {len(T['Job Families'])-1} job families and {len(T['Skill Taxonomy'])-1} skills, proposed for validation.")
    TB([[r[1], r[2], r[4]] for r in T["Job Families"]])
    H("Measures and value")
    P("Measures are agreed with named owners and baselines before build. No benefit is claimed until a baseline and a result exist.")
    TB([["Measure area", "Stage", "Owner"]] + [[u["name"], u["stage"], u["owner_name"]] for u in spec["usecases"] if re.search(r"measure|audit|monitor", u["name"], re.I)])
    H("Limits and next steps")
    P("Nothing here is tenant-tested or a statement of achieved value. Confirm product behaviour, licensing and sector rules before use.")
    H("Appendix A: business requirements")
    B.append({"csv": "../business-requirements.csv"})
    return B


def make_docx(path, c, B):
    d = docx.Document()
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Comfortaa", Pt(10)
    for n in ("Title", "Heading 1"):
        d.styles[n].font.color.rgb = RGBColor(0x2E, 0x5A, 0x12)
        d.styles[n].font.name = "Comfortaa"
    d.add_heading(f"{c['company']}: solution blueprint", 0)

    def table(rows):
        n = len(rows[0])
        t = d.add_table(rows=1, cols=n)
        t.style = "Light Grid Accent 3"
        # build rows directly in XML: python-docx cell access is too slow for long tables
        for y, r in enumerate(rows):
            tr = t._tbl.tr_lst[0] if y == 0 else t._tbl.add_tr()
            if y:
                for _ in range(n):
                    tr.add_tc()
            for tc, v in zip(tr.tc_lst, list(r) + [""] * n):
                run = tc.p_lst[0].add_r()
                run.text = "" if v is None else str(v)
                rpr = run.get_or_add_rPr()
                rpr.get_or_add_sz().set(qn("w:val"), "15")
        weights = [min(max(sum(len(str(r[i])) for r in rows[:40] if i < len(r) and r[i] is not None) / min(len(rows), 40), 6), 120) ** 0.6 for i in range(n)]
        widths = [str(int(9360 * w / sum(weights))) for w in weights]
        for gc, w in zip(t._tbl.tblGrid.gridCol_lst, widths):
            gc.set(qn("w:w"), w)
        for tr in t._tbl.tr_lst:
            for tc, w in zip(tr.tc_lst, widths):
                tcw = tc.get_or_add_tcPr().get_or_add_tcW()
                tcw.set(qn("w:w"), w)
                tcw.set(qn("w:type"), "dxa")
        d.add_paragraph()
    for b in B:
        if "h" in b:
            d.add_heading(b["h"], 1)
        elif "p" in b:
            d.add_paragraph(b["p"])
        elif "table" in b and b["table"]:
            table(b["table"])
        elif "csv" in b:
            table([["ID", "Persona", "Stage", "Requirement", "Priority"]] + [[r["id"], r["persona"], r["stage"], r["text"], r["priority"]] for r in c["spec"]["requirements"]])
    d.sections[0].footer.paragraphs[0].text = "SuccessLabs Academy · " + STAMP
    d.save(path)


# ---------------------------------------------------------------- pages
def shell(c, folder, title, quote, nav, body, kind=None, data=None, soft=False):
    assets = rel(os.path.join(ROOT, "viewer-assets"), folder)
    s = c["soft"]
    soft_html = "".join(f"<div><b>{a}</b>{e(b)}</div>" for a, b in zip(["Affirmation", "Visualization", "Gratitude", "Intention"], s))
    attrs = f' data-kind="{kind}" data-file="{e(data)}"' if kind else ""
    scripts = f'<script src="{assets}/jszip.min.js"></script><script src="{assets}/viewer.js"></script>' if kind else ""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | {e(c["company"])} | {c["stream"]} | SuccessLabs Academy</title>'
            f'<link rel="stylesheet" href="{assets}/viewer.css"></head><body{attrs}><div class="wrap"><header><img src="{assets}/logo.png" alt="SuccessLabs Academy logo"><div><span>SuccessLabs Academy · {c["stream"]} · {e(c["product"])}</span><b>{e(c["company"])} · {e(title)}</b></div></header>'
            f'<p class="quote">“{e(quote)}” — SuccessLabs Academy</p><nav aria-label="Resources">{nav}</nav><main>{body}</main>'
            f'<footer>{e(c["company"])} is fictional. Illustrative learning architecture, not a live SAP product. © SuccessLabs Academy.<div class="soft">{soft_html}</div></footer></div>{scripts}</body></html>')


RES = [("workbook", "Excel online"), ("deck", "Slides online"), ("doc", "Doc online"), ("ai-codex", "AI prompt library"), ("ai-skills", "AI skill library"), ("talent", "Talent architecture")]


def viewer_pages(c):
    d, pre = c["dir"], c["prefix"]
    info = {
     "workbook": ("sheets", f"../{pre}-delivery-workbook.xlsx", "Excel online: delivery workbook", "Search, sort and page through every sheet.", [(f"../{pre}-delivery-workbook.xlsx", "Download workbook (.xlsx)"), ("../business-requirements.csv", "Requirements (CSV)")]),
     "deck": ("deck", "slides.json", "Slides online: case deck", "Use the arrow keys, Space or the buttons.", [(f"{pre}-case-deck.pptx", "Download deck (.pptx)")]),
     "doc": ("doc", "doc.json", "Doc online: solution blueprint", "A readable blueprint with an appendix of requirements.", [(f"{pre}-solution-blueprint.docx", "Download doc (.docx)")]),
     "ai-codex": ("prompts", f"{pre}-ai-prompt-library.csv", "AI codex: prompt library", f"{len(c['lib'])} copy-ready prompts with a human check. No prompt makes a decision about a person.", [(f"{pre}-ai-prompt-library.csv", "Download library (CSV)")]),
     "ai-skills": ("skills", f"{pre}-ai-skill-library.zip", "AI skill library", "One SKILL.md per AI use case plus utility skills.", [(f"{pre}-ai-skill-library.zip", "Download all skills (.zip)")]),
     "talent": ("sheets", f"{pre}-talent-architecture.xlsx", "Talent architecture", "Job families, jobs, skills, competencies, career paths and persona mapping. A proposed starting taxonomy.", [(f"{pre}-talent-architecture.xlsx", "Download talent architecture (.xlsx)")]),
    }
    for i, (folder, label) in enumerate(RES):
        kind, data, title, lead, dl = info[folder]
        nav = '<a href="../">← Case page</a>' + "".join(f'<a href="../{f}/"{" aria-current=page" if f == folder else ""}>{l}</a>' for f, l in RES) + '<a href="../../../../../sectoral-case-studies/">All sectors</a>'
        body = f'<div class="panel"><h1>{title}</h1><p>{e(lead)}</p>' + "".join(f'<a class="btn" href="{h}" download>{t}</a>' for h, t in dl) + '</div><div class="panel" id="app"></div>'
        out = os.path.join(d, folder)
        write(os.path.join(out, "index.html"), shell(c, out, title, c["quotes"][i % len(c["quotes"])], nav, body, kind, data))


def level_dir(c, lv):
    return os.path.join(c["sector_dir"], lv[0], lv[1], f"{c['prefix']}-{c['slug']}")


def level_pages(c):
    stages = ", ".join(low(s) for s in c["stages"])
    cover = {
     "Origin Story": f"Cover how the subject evolved ({EVOLUTION[c['stream']]}), the problem each step solved and the one it left open.",
     "Pre-Foundation": f"Cover the basic words and a simple end-to-end picture of these stages: {stages}.",
     "Foundation": f"Cover objects, data fields, configuration, events and simple integrations for: {stages}.",
     "Essentials": f"Cover discovery questions, fit-to-standard workshops, a decision log, permissions, user stories and tests for: {stages}.",
     "Advanced": f"Cover architecture views, integration patterns, privacy, failure recovery, AI boundaries and competing design choices for: {stages}.",
    }
    for i, lv in enumerate(LEVELS):
        folder, fmt, name, who, plan, focus = lv
        out = level_dir(c, lv)
        ctx = f"Context: SAP · {c['product']} · {c['name']} · Level {name} · {c['sector']} ({c['company']}, a fictional enterprise serving {c['segs'][0]})."
        tail = " Use synthetic data only. Label anything you are not sure of as an assumption, and tell me what to verify in current SAP documentation."
        prompts = [
         ("Sprint Roadmap", f"I am working on {c['product']} at {name} level. Build me {plan} on {focus}. {cover[name]} For each session give the objective, key concepts, one practice task on this case and a 5-minute review checklist."),
         ("One-Page Cheat Sheet", f"Make a one-page cheat sheet on {c['product']} for {name} level: {focus}. Include a glossary, a simple picture in text and the common mistakes."),
         ("Knowledge Check", f"Test me with 10 questions on {c['product']} at {name} level. Ask one question, wait for my answer, score it from 1 to 10 and say what I missed. After question 10 give my weakest area and the next topic."),
         ("Level-By-Level Path", f"Show my path from {name} to the Ultimate level for {c['topic']}. For each level give objectives, skills, one {c['sector'].lower()} practice scenario, success criteria and a time estimate."),
         ("Top 5 Resources", f"Suggest five resources for learning {c['topic']} on {c['product']}. For each say what it teaches, the format, the time needed and how I can check it is current. If you are not sure a resource exists, say so."),
         ("Teach It Back", f"I will explain {c['topic']} in my own words. Rate clarity from 1 to 10, name the gaps, re-explain only those with an everyday comparison and ask me to try again."),
        ]
        nav = "".join(f'<a href="{rel(level_dir(c, x), out)}/"{" aria-current=page" if x == lv else ""}>{x[2]}</a>' for x in LEVELS) + f'<a href="{rel(c["dir"], out)}/">Ultimate: case pack</a><a href="{rel(os.path.join(ROOT, c["folder"], "sectoral-case-studies"), out)}/">All sectors</a>'
        note = "BootCamp is not available at this stage." if i < 2 else f"BootCamp complexity {i-1} of 4."
        body = (f'<div class="panel"><h1>{name}: Practice Prompts</h1><p><b>{name}</b> · {who}. Focus: {focus}. {note}</p>'
                '<p>Copy a prompt into an AI tool and practise. Answers are not provided here. Check what the tool tells you against SAP documentation, and do not paste real personal data.</p></div><div class="panel">'
                + "".join(f'<h2>{n}. {t}</h2><pre id="p{n}">{e(p + tail + " " + ctx)}</pre><button class="btn" onclick="navigator.clipboard.writeText(document.getElementById(\'p{n}\').textContent);this.textContent=\'Copied\'">Copy prompt</button>' for n, (t, p) in enumerate(prompts, 1))
                + "</div>")
        write(os.path.join(out, "index.html"), shell(c, out, f"{name} practice prompts", c["quotes"][i % len(c["quotes"])], nav, body))


def patch_case_page(c, T):
    page = c["page"]
    pre = c["prefix"]
    cards = [("workbook/", "EXCEL ONLINE", "Delivery workbook", "All 22 sheets readable, searchable and sortable online, with .xlsx and CSV downloads."),
             ("deck/", "SLIDES ONLINE", "Case deck", "A presentable deck in the browser with a .pptx download."),
             ("doc/", "DOC ONLINE", "Solution blueprint", "A readable document with contents and an appendix of requirements, with a .docx download."),
             ("ai-codex/", "AI CODEX", f"AI prompt library ({len(c['lib'])} prompts)", "Copy-ready prompts by category, stage and owner, with a human check."),
             ("ai-skills/", "AI SKILLS", f"AI skill library ({c['spec']['counts']['skills']} SKILL.md files)", "Skill files per AI use case plus utility skills."),
             ("talent/", "TALENT ARCHITECTURE", "Jobs, families, skills and career paths", f"{len(T['Jobs'])-1} jobs in {len(T['Job Families'])-1} families and {len(T['Skill Taxonomy'])-1} skills."),
             ("wef-2027/", "WORKFORCE OUTLOOK", "WEF 2027 workforce outlook", "Roles, skills and workforce signals for this sector, from the WEF Future of Jobs Report 2027.")]
    sec = ('<section class="article" id="resources"><h2>Online resources and libraries</h2><p class="lead">Each resource opens in the browser and offers a download.</p><div class="grid">'
           + "".join(f'<a class="card" href="{h}"><span class="k">{k}</span><b>{e(b)}</b><small>{e(s)}</small><span class="go">Open →</span></a>' for h, k, b, s in cards)
           + '</div><p class="note">The talent architecture is a proposed starting taxonomy for validation. AI prompts and skills never decide about a person, and a named human reviews every output. Nothing here is tenant-tested.</p></section>')
    page, n = re.subn(r'<section class="article" id="resources">.*?</section>', lambda m: sec, page, count=1, flags=re.S)
    assert n == 1, c["dir"]
    page = re.sub(r'(<span class="k">ONLINE RESOURCES</span><b>)[^<]*(</b><small>)[^<]*(</small>)', r"\1Workbook, deck, doc, libraries, talent\2Seven online resources, each with a download.\3", page)
    for lv in LEVELS[2:]:
        page = re.sub(rf'<a href="[^"]*/{lv[0]}/bootcamp[^"]*"( rel="noopener")?>[^<]*</a>', f'<a href="{rel(level_dir(c, lv), c["dir"])}/">Practice prompts</a>', page)
    page = re.sub(r"(AI prompts</t[dh]>\s*<td[^>]*>)\d+(</td>)", rf"\g<1>{len(c['lib'])}\g<2>", page)
    starters = " · ".join(f'<a href="{rel(level_dir(c, lv), c["dir"])}/">{lv[2]}</a>' for lv in LEVELS[:2])
    page = re.sub(r'<p class="sla-lvnote" data-starters>.*?</p>', "", page)
    page = page.replace('</section><!--/sla-levels-->', f'<p class="sla-lvnote" data-starters>Start earlier: {starters} practice prompts.</p></section><!--/sla-levels-->', 1)
    write(os.path.join(c["dir"], "index.html"), page)


def patch_hub(folder):
    path = os.path.join(ROOT, folder, "sectoral-case-studies", "index.html")
    t = open(path, encoding="utf-8").read()

    def card(m):
        base, inner = m[1], m[0]
        inner = re.sub(r'<a data-p="1"[^>]*>.*?</a>', "", inner)
        links = "".join(f'<a data-p="1" href="{base}{f}/">{l}</a>' for f, l in RES)
        return inner.replace('<div class="rl">', '<div class="rl">' + links, 1)
    t, n = re.subn(r'<a class="btn b2" href="([^"]+)">Open case →</a>.*?</details>', card, t, flags=re.S)
    assert n == 11, (path, n)
    t = t.replace("The deck, solution document and talent architecture are planned and not yet published.", "Each case also has an online workbook, case deck, solution blueprint, prompt library, skill library, talent architecture and practice prompts for the earlier levels.")
    t = re.sub(r'ai-codex/[a-z]+-ai-prompt-library\.md"', 'ai-codex/"', t)
    t = t.replace("60 AI prompts", "the AI prompt library")
    write(path, t)


def build(code, folder, name, product, sector_key, S):
    n = list(SECTORS).index(sector_key) + 1
    sector_slug = S["folder_sector"]
    sector_dir = os.path.join(ROOT, folder, f"{n:02d}-{code}-{sector_key.split('-')[2]}-{sector_slug}")
    found = glob.glob(os.path.join(sector_dir, "05-Ultimate", "bootcamp", "*", "case.spec.json"))
    assert len(found) == 1, (sector_dir, found)
    d = os.path.dirname(found[0])
    raw = open(found[0], encoding="utf-8").read()
    spec = json.loads(raw)
    m = re.match(r"\{\r?\n( +)", raw)
    old_indent = len(m[1]) if m else None
    pre = S["prefix"]
    X = importlib.import_module("crm_content" if code == "CRM02" else code.lower() + "_content")
    stages = list(X.STAGES)
    topic = X.NARR["topic"] if code != "CRM02" else "customer engagement"
    c = dict(dir=d, sector_dir=sector_dir, folder=folder, stream=code, name=name, product=product, sector=S["sector"], sector_slug=sector_slug, prefix=pre, code=S["code"], segs=S["segs"], quotes=S["quotes"], soft=S["soft"],
             spec=spec, company=spec["meta"]["company"], slug=os.path.basename(d)[len(pre) + 1:], stages=stages, topic=topic, page=open(os.path.join(d, "index.html"), encoding="utf-8").read(),
             roles=[p for p in spec["personas"] if p["group"] not in ("Case-study persona", "AI-driven role")], ai=[p for p in spec["personas"] if p["group"] == "AI-driven role"],
             workbook=os.path.join(d, f"{pre}-delivery-workbook.xlsx"))
    assert set(stages) == {r["stage"] for r in spec["requirements"]}, (code, "stage mismatch")
    c["deliv"], c["tpl"] = deliverables(c), templates(c)
    c["lib"] = library(c)
    T = talent(c)
    wb = delivery_workbook(c)
    readme = [[f"{c['company']}: talent architecture"], [STAMP], ["Sheet", "Rows"]] + [[k, len(v) - 1] for k, v in T.items()]
    os.makedirs(os.path.join(d, "talent"), exist_ok=True)
    xlsx(os.path.join(d, "talent", f"{pre}-talent-architecture.xlsx"), collections.OrderedDict([("README", readme)] + list(T.items())))
    buf = io.StringIO()
    csv.writer(buf).writerows([PROMPT_HEAD] + c["lib"])
    write(os.path.join(d, "ai-codex", f"{pre}-ai-prompt-library.csv"), "﻿" + buf.getvalue())
    # the .md download is made in the browser from the CSV, so no duplicate copy is published
    md = os.path.join(d, "ai-codex", f"{pre}-ai-prompt-library.md")
    if os.path.exists(md):
        os.remove(md)
    slides = deck_content(c, wb, T)
    os.makedirs(os.path.join(d, "deck"), exist_ok=True)
    write(os.path.join(d, "deck", "slides.json"), json.dumps(slides, ensure_ascii=False, separators=(",", ":")))
    make_pptx(os.path.join(d, "deck", f"{pre}-case-deck.pptx"), slides)
    B = doc_content(c, wb, T)
    os.makedirs(os.path.join(d, "doc"), exist_ok=True)
    write(os.path.join(d, "doc", "doc.json"), json.dumps(B, ensure_ascii=False, separators=(",", ":"), default=str))
    make_docx(os.path.join(d, "doc", f"{pre}-solution-blueprint.docx"), c, B)
    viewer_pages(c)
    level_pages(c)
    patch_case_page(c, T)
    spec["counts"]["library_prompts"] = len(c["lib"])
    write(found[0], json.dumps(spec, ensure_ascii=False, indent=old_indent))
    return len(slides), len(c["lib"]), len(T["Jobs"]) - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--sector")
    a = ap.parse_args()
    for code, folder, _, name, product, _ in STREAMS:
        if a.only and code != a.only:
            continue
        for key, S in SECTORS.items():
            if a.sector and S["folder_sector"] != a.sector:
                continue
            print(code, S["folder_sector"], *build(code, folder, name, product, key, S), flush=True)
        if not a.sector:
            patch_hub(folder)


if __name__ == "__main__":
    main()
