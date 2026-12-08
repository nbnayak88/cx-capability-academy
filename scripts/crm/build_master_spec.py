#!/usr/bin/env python3
"""Write the CRM single-source-of-truth spec. Usage: python3 scripts/crm/build_master_spec.py CRM01 CRM02 (built streams)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from crm_content import *
built = set(sys.argv[1:])
top = "02-CRM-Customer-Experience-Capability-Academy-Revenue-Tuesday"
os.makedirs(top + "/_source-of-truth", exist_ok=True)
spec = dict(version="0.2", status="Products confirmed by owner (Notion capability list, 2026-12-07); naming to be re-verified before build", reviewed="2026-12-07",
            principle="This file is the single source of truth for the CRM/CX series. Notion mirrors it; edit here first.",
            persona_source="Case-study personas are shared with the HR series (same enterprises); stream roles and AI roles are synthetic.",
            streams=[dict(code=s[0], folder=s[1], short=s[2], name=s[3], product=s[4], note=s[5], status="Built (11 sectors)" if s[0] in built else "Not started") for s in STREAMS],
            sectors={k.replace("CRM02", "CRMxx"): dict(code=v["code"], short=v["short"], sector=v["sector"], lime=v["lime"]) for k, v in SECTORS.items()},
            pack_counts=dict(personas=34, requirements=500, stories=500, tests=506, usecases=12, prompts=60, skills=16),
            id_patterns=dict(req="<CODE>-CR<NN>-NNN", story="US-<CODE>-NNN", test="TC-<CODE>-NNN", usecase="AIU-<CODE>-NN", prompt="PR-<CODE>-NNN"),
            sources_crm02=[dict(name=n, url=u) for n, u in SOURCES])
json.dump(spec, open(top + "/_source-of-truth/crm-master-spec.json", "w"), indent=1, ensure_ascii=False)
print("spec written")
