# CRM/CX single source of truth

`crm-master-spec.json` lists the 12 streams, the proposed SAP product per stream (for approval), sectors, stages and pack counts. Edit it here first; the Notion capability matrix mirrors it. Per-case data lives in each case's `case.spec.json`. Rebuild with `python3 scripts/crm/build_crm_case.py` then `python3 scripts/crm/build_crm_hub.py`. All content is Illustrative and not tenant-tested.
