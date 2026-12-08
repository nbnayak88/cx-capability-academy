"""CRM01 stream content: Architecting Connected Customer Enterprises (SAP Customer Data Cloud).

Stream-specific overrides for the generator. Sector vocabulary stays in crm_content.SECTORS.
Illustrative baseline from SAP standard behaviour and sector equivalents; not tenant-tested.
"""
from crm_content import ROLES as _R2, AI_ROLES as _A2

CODE = "CRM01"
CR = "CR01"
RG = "Customer data role"
SLUG = "customer-data-cloud"

STAGES = ["Identity and registration", "Consent and preference capture", "Profile and data model", "Source integration and unification", "Data quality and stewardship",
          "Access, authentication and security", "Preference centre and self-service", "Data sharing and activation", "Governance, privacy and AI", "Measures and improvement"]
VERIFY = ["Walkthrough", "Test", "Inspection", "Test", "Analysis", "Test", "Demonstration", "Walkthrough", "Inspection", "Analysis"]

TEMPLATES = {
 0: ["Let {seg} register and sign in through the channels they already use, with {chan} and the main customer app sharing one identity.",
     "Offer {seg2} a low-friction sign-up at {event}, collecting only the fields the first use needs.",
     "Link the anonymous visit of {seg3} to a known identity after sign-in, without losing the earlier consent record.",
     "Define how a customer identity is created, merged and retired for {seg}, with one named owner for the decision."],
 1: ["Capture channel-level opt-in and opt-out for {seg} at the point of collection, with timestamp, source and wording version under {rule}.",
     "Record the purpose of each consent for {seg2} so a use can be checked against what the customer agreed to.",
     "Keep a full consent history for {seg3}, including withdrawals, so any past decision can be explained.",
     "Show the consent position of {seg} to the people who need it, before any use of their data."],
 2: ["Define the customer profile for {seg}: core identity, contact, relationship and preference fields, each with an owner and a reason to exist.",
     "Separate profile data from consent and from {sys} transaction records for {seg2}, so each answers a different question.",
     "Mark each profile field for {seg3} as required, optional or restricted, with a retention period.",
     "Document how a profile for {seg} extends for {offer} without copying fields that already live in a source system."],
 3: ["Bring identity and profile data for {seg} from {sys} into one governed customer record, with a field-level source and a rule for conflicts.",
     "Match records for {seg2} across systems using agreed keys, and send uncertain matches to a person.",
     "Pass a change in {event} from a source system to the customer record within an agreed time.",
     "Write approved changes made by {seg3} back to the owning source system, and log each one."],
 4: ["Measure completeness, accuracy and duplication of profile data for {seg} each week, and show the trend to a named steward.",
     "Route a suspected duplicate or wrong value for {seg2} to a steward queue with an agreed response time.",
     "Stop a record for {seg3} from being used for {offer} while a quality issue on it is open.",
     "Agree the quality threshold below which {seg} data must not feed a campaign or an AI use."],
 5: ["Protect sign-in for {seg} with risk-based checks and a second factor where the risk or the data justifies it.",
     "Let a customer service agent view only the profile fields needed to help {seg2}, and log each view.",
     "Detect and respond to suspicious sign-in patterns for {seg3} around {event}, with an owner for each alert.",
     "Review who can reach customer data for {seg} every quarter and remove access that is no longer needed."],
 6: ["Give {seg} one place to see and change what is held about them, who it is shared with and what they have agreed to, under {rule}.",
     "Let {seg2} update contact details and communication choices without calling support.",
     "Let {seg3} download or request deletion of their data, with the request tracked to completion.",
     "Make the preference centre usable on {chan} and for customers who need assistive technology."],
 7: ["Share profile data for {seg} with a downstream system only for a recorded purpose and only where consent allows it.",
     "Provide {seg2} segments to engagement and analytics tools without copying restricted fields.",
     "Record each data-sharing agreement with a partner for {offer}: what is shared, why, for how long and who owns it.",
     "Stop sharing a field for {seg3} within the agreed time once consent for that purpose is withdrawn."],
 8: ["Name an owner for every personal-data category held for {seg}, and review each category against {rule} at least yearly.",
     "Keep a register of AI uses that read or write customer data for {seg2}, with an owner and a human check.",
     "Handle a data-subject request from {seg3} inside the legal time, with each step logged.",
     "Record every incident involving customer data for {seg} with its cause, owner and follow-up."],
 9: ["Report sign-up completion, consent rate, profile completeness and match rate for {seg}, each labelled as scenario or measured.",
     "Compare the cost of poor data against the cost of fixing it for {offer}, stating what is assumed.",
     "Review each quarter which profile fields for {seg2} are used and retire those that are not.",
     "Decide from evidence whether to widen identity and consent capture to {seg3}, and record the decision."],
}
VIEWS = ["the identities created, merged and retired for {seg}", "the consent position and its history for {seg}", "the profile fields in use for {seg2} and their owners",
         "the source systems feeding customer records for {seg} and their freshness", "the data quality trend and open issues for {seg2}",
         "the sign-in risks and access exceptions affecting {seg}", "the preference-centre usage and change requests from {seg2}",
         "the data-sharing agreements and downstream uses for {offer}", "the privacy, AI and incident register covering {seg}", "the measures and decisions for {offer}, labelled as scenario or measured"]
STAGE_ACTION = ["create or retire an identity", "check consent before any use", "approve a profile field", "approve a source mapping", "work a data quality issue",
                "review access and sign-in risk", "support a preference change", "approve a data share", "review a privacy or AI exception", "read and act on results"]

_r = lambda i: _R2[i][1]
ROLES = [
 ("Customer Identity Product Owner", "Business Architect", ["keeping sign-up simple and safe", "balancing friction against data needs", "agreeing priorities with marketing and service"]),
 ("Identity and Access Lead", "Security Architect", ["designing sign-in and step-up checks", "reviewing risk signals", "keeping access rules current"]),
 ("Customer Data Model Owner", "Data Architect", ["owning profile fields and their purpose", "controlling change to the model", "retiring unused fields"]),
 ("Customer Data Steward", "Data Architect", ["working quality queues", "approving merges", "reporting recurring causes of bad data"]),
 ("Data Quality Analyst", "Data Architect", ["measuring completeness and duplication", "tracing causes to a source", "proposing fixes with evidence"]),
 ("Consent and Privacy Officer", "Security Architect", ["keeping consent rules current by country", "reviewing data-subject requests", "approving new purposes"]),
 ("Integration Lead for Customer Data", "Integration Architect", ["owning source mappings", "monitoring interface health", "agreeing change windows"]),
 ("Preference Centre Product Owner", "UI-UX Architect", ["improving self-service journeys", "testing accessibility", "tracking support calls avoided"]),
 ("Data Sharing and Partnerships Lead", "Domain Architect", ["agreeing what is shared and why", "reviewing partner terms", "ending shares on time"]),
 ("Security Operations Analyst", "Security Architect", ["triaging sign-in alerts", "recording incidents", "reporting patterns to the identity lead"]),
 ("Marketing Operations and MarTech Owner", "Application Architect", ["connecting engagement tools to the customer record", "checking what they may read", "reporting breaks"]),
 ("Customer Service Liaison", "Domain Architect", ["handling identity and access cases", "limiting what agents can see", "feeding common causes back"]),
]
AI_ROLES = [
 ("AI Identity Agent Owner", "AI Architect", ["owning the agent's scope and limits", "approving what it may suggest", "reviewing its logs each week"]),
 ("AI Data Quality Steward", "AI Architect", ["approving match and fix suggestions", "checking error rates", "retiring rules that drift"]),
 ("AI Consent Assistant Owner", "AI Architect", ["approving what the assistant may flag", "checking for missed cases", "reviewing wording"]),
 ("Responsible AI and Fairness Auditor", "Security Architect", ["testing for uneven treatment", "reporting findings to the owner", "tracking fixes to closure"]),
 ("AI Model Risk Lead", "AI Architect", ["keeping the AI use register", "checking human oversight", "pausing a use that breaks its limits"]),
 ("AI Governance, Prompt and Skill Lead", "AI Architect", ["keeping approved prompts and skills", "versioning changes", "retiring unused ones"]),
]
USECASES = [
 ("Duplicate Match Assistant", "Recommend", 3, "Customer Data Steward", "Proposes likely duplicate customer records with the reason for each match for a steward to accept or reject.", "Merge or delete a record", "Reads matching fields only; every merge is approved by the steward."),
 ("Consent Gap Finder", "Recommend", 1, "Consent and Privacy Officer", "Flags customer records whose consent is missing, expired or unclear for a stated purpose.", "Change a consent status", "Reads consent records only; every flag is reviewed by the privacy officer."),
 ("Profile Completeness Monitor", "Monitor", 4, "Data Quality Analyst", "Tracks completeness and duplication by field and source and reports drift.", "Edit profile data", "Read-only access; alerts go to the steward queue."),
 ("Sign-In Risk Summariser", "Draft", 5, "Security Operations Analyst", "Drafts a plain summary of suspicious sign-in patterns for an analyst to review.", "Block or unblock an account", "Uses masked identifiers; the analyst decides."),
 ("Data-Subject Request Triage Assistant", "Recommend", 8, "Consent and Privacy Officer", "Classifies an incoming request and lists the systems to check, with the deadline.", "Close a request or delete data", "Works on request text only; a person completes each step."),
 ("Source Mapping Drafter", "Draft", 3, "Integration Lead for Customer Data", "Drafts field mappings between a source system and the customer record for review.", "Deploy a mapping", "Uses schema and sample structure only, never live customer values."),
 ("Preference Centre Copy Assistant", "Draft", 6, "Preference Centre Product Owner", "Drafts clear wording for choices and confirmations in the customer's language.", "Publish text", "Locked legal wording stays unchanged; a reviewer approves."),
 ("Data-Sharing Register Assistant", "Recommend", 7, "Data Sharing and Partnerships Lead", "Checks a proposed share against recorded purposes and consent and lists the gaps.", "Approve or start a share", "Reads the register and consent summary only."),
 ("Merge Risk Reviewer", "Monitor", 4, "AI Data Quality Steward", "Watches merges for patterns that suggest wrong matches and raises them.", "Reverse a merge", "Alerts only; a steward decides."),
 ("Access Review Preparer", "Draft", 5, "Identity and Access Lead", "Prepares the quarterly list of who can reach customer data and flags unusual access.", "Remove or grant access", "Uses role and group data only; the access owner decides."),
 ("Measures Narrator", "Draft", 9, "Customer Identity Product Owner", "Drafts a short reading of sign-up, consent and quality measures, labelling scenario and measured figures.", "Publish figures without review", "Uses supplied figures only; a person checks before use."),
 ("Fairness and Exclusion Auditor", "Monitor", 8, "Responsible AI and Fairness Auditor", "Checks whether identity or consent rules treat customer groups unevenly and reports findings.", "Change a rule", "Reports to the owner; never edits rules."),
]
BENEFIT = ["each customer is recognised once and correctly", "consent is captured with its purpose and history", "the profile holds only what has a reason to be there",
           "source systems and the customer record stay in step", "decisions rest on data that is good enough for the use", "only the right people and systems can reach customer data",
           "customers can see and change their own choices", "data leaves only for a recorded purpose", "privacy and AI risks stay visible and owned", "decisions rest on evidence and not on assumption"]
FIT = [
 ("Registration and login", "Customer registration, login and social sign-in are described as core capabilities", "doc", "Documented by SAP", "Choose sign-in methods per audience; test each on the main channels.", "Sign-up completes on every planned channel."),
 ("Consent management", "Consent and preference management with a recorded history is described", "doc", "Documented by SAP", "Design purposes, wording versions and history; confirm structure in the tenant.", "A withdrawal is visible to every connected system."),
 ("Preference centre", "A customer-facing place to manage choices is described", "cond", "Conditional", "Confirm what is configurable and what needs custom front-end work.", "A customer changes a choice without help."),
 ("Customer profile store", "A central customer profile is described; field limits and structure need confirming", "cond", "Conditional", "Confirm limits and data residency options for each region.", "All required fields fit and sit in the right region."),
 ("Source-system link", "Connection to SAP and other business systems is described; the exact connector depends on the landscape", "cond", "Conditional", "Select connectors per source and agree field mapping and ownership.", "Mapped fields arrive with no manual re-keying."),
 ("Matching and merge", "Duplicate handling needs a stated approach, since match quality depends on the data", "cond", "Conditional", "Agree keys, thresholds and a human queue for uncertain matches.", "Wrong merges are rare and reversible."),
 ("Risk-based access", "Risk-based authentication and a second factor are described", "cond", "Conditional", "Confirm options and licences; set step-up rules by data sensitivity.", "Risky sign-ins are challenged and logged."),
 ("Data-subject requests", "Access and deletion requests need a tracked process across systems", "gate", "Governance gate", "Define the end-to-end process with an owner for each system.", "Every request closes inside the legal time."),
 ("Data residency", "Where data is stored depends on the tenant and region chosen", "limit", "Limit noted", "Confirm hosting region against each country's rules before build.", "Storage matches the legal requirement."),
 ("Downstream sharing", "Passing data to engagement and analytics tools needs purpose checks", "gate", "Governance gate", "Share only fields with a recorded purpose and valid consent.", "A withdrawn purpose stops the share."),
 ("AI use on customer data", "AI suggestions that read profiles need an owner and a human check", "gate", "Governance gate", "Record each AI use in the register with its limits.", "No AI use runs without an owner."),
 ("Product naming", "SAP Customer Data Cloud is the name used in this pack; confirm the current name against the customer's contract", "limit", "Limit noted", "Use the current name in new material; keep the contract name where it differs.", "Names match the customer's contract."),
]
SOURCES = [("SAP — SAP Customer Data Cloud, product overview", "https://www.sap.com/products/crm/customer-data-cloud.html"),
           ("SAP — SAP Customer Data Cloud solution overview", "https://www.sap.com/products/crm/customer-data-management.html"),
           ("SAP Help Portal — SAP Customer Data Cloud", "https://help.sap.com/docs/SAP_CUSTOMER_DATA_CLOUD"),
           ("SAP Community — Customer Data Cloud topic page", "https://pages.community.sap.com/topics/customer-data-cloud")]

# Narrative templates. Keys: {tension} {seg0} {seg1} {offer0} {event0} {rule} {prod} {scope}
NARR = dict(
 topic="customer identity, consent and profile",
 phases=[("1 Discover", "Scope statement, business case, solution vision", "Discover gate"), ("2 Prepare", "Charter, plan, stakeholder map, source-system inventory", "Prepare gate"), ("3 Explore", "Fit-gap, profile model, consent model, matching rules, test strategy", "Explore gate"), ("4 Realize", "Configuration, integrations, preference centre, test scripts run", "Realize gate"), ("5 Deploy", "Cutover, training, hypercare handover, go-live readiness", "Go-live gate"), ("6 Run", "Support plan, data-quality review, AI-use review, benefit tracking", "Run review")],
 studio="Customer Data Studio",
 meta="customer identity, consent and profile architecture on",
 hero_p="From collecting data to earning trust: a {prod} architecture that recognises {seg0} and {seg1} once, keeps their consent with them and shares data only for a reason, for the same fictional enterprise as the HR series.",
 card1=("Know the customer, keep their trust", "{tension}"),
 card2=("Identity to measure, one decision per owner", "Identity, consent, profile, sources, quality, access and sharing kept as separate decisions."),
 story_title="Know Them Once, Keep Their Trust",
 story_choose="Merge every matching record and share the result with all tools now, hold the merge until a steward checks uncertain matches, or merge but share only what consent allows?",
 story_reveal="When {event0} occurs, the same customer appears in more than one system. A merge that looks safe can combine two people or carry a consent that does not apply. Under {rule}, uncertain matches wait for a steward and each shared field keeps its purpose.",
 story_counter="Sign-ups and match rates can rise while consent history is lost in merges, wrong people are combined and data flows on after a withdrawal.",
 ids=[("Segment", "{seg0}"), ("Segment", "{seg1}"), ("Business event", "{event0}"), ("Offer", "{offer0}")],
 arch_lead="{prod} carries identity, consent and profile; the source systems carry orders, billing and service facts; the accountable owner carries purpose, quality and sharing. A fact answers one question only.",
 flow=[("Identity", "Sign-up, sign-in, merge"), ("Consent", "Purpose, history, withdrawal"), ("Profile", "Fields with owner and reason"), ("Sources", "Mappings and conflict rules"), ("Quality", "Checks, stewards, thresholds"), ("Share", "Purpose-checked downstream use"), ("Learn", "Measures and review")],
 owners=[("Identity and sign-in", "Identity and access lead", "Risky sign-ins are challenged; access is reviewed quarterly"),
         ("Consent and purpose", "Consent and privacy officer", "A withdrawal beats any other rule"),
         ("Profile model", "Customer data model owner", "Every field has an owner, a reason and a retention period"),
         ("Source mappings and merges", "Integration lead and data steward", "Uncertain matches go to a person"),
         ("Data sharing", "Data sharing and partnerships lead", "Share only with a recorded purpose and valid consent"),
         ("AI assistance", "AI governance lead", "Assistants suggest or draft; a named human decides")],
 arch_note="A source-system record, a customer profile and a customer's consent answer different questions. Give customers a private, accessible way to see and change their choices.",
 levels=["Master the core principles, APQC-aligned baseline processes and data contracts for customer identity, consent and profile.",
         "Implement a consent-aware customer record with clear ownership, matching rules and measures, using AI assistance only where it adds clear value.",
         "Orchestrate identity, consent and sharing controls across systems, including where agents and automation should and should not act.",
         "Deliver a capstone customer-data blueprint with identity, consent rules and measures, with a simulation or digital-twin view of the design where useful."],
 next=[("Pre-Foundation", "Map identity, consent, profile and source identifiers; define the minimum data a use needs."),
       ("Foundation", "Model the identity and consent workflow and data contract with owners and acceptance criteria."),
       ("Essentials", "Build a bounded prototype of sign-up, consent and merge and collect actual test evidence."),
       ("Advanced", "Investigate exceptions, privacy, residency and competing design choices."),
       ("Ultimate (this page)", "Value realisation, costs, ROI assumptions, troubleshooting and lessons learned. No ROI is achieved merely by completing a lesson.")],
 plan=[("1 Discover", "Scope statement and phasing roadmap", "Discover gate"), ("1 Discover", "Business case and benefit register v0", "Discover gate"), ("2 Prepare", "Project charter and governance", "Prepare gate"),
       ("2 Prepare", "Source-system inventory and consent audit", "Prepare gate"), ("3 Explore", "Fit-gap and decisions log", "Explore gate"), ("3 Explore", "Profile data model and matching rules", "Explore gate"),
       ("3 Explore", "Consent model, purposes and wording versions", "Explore gate"), ("4 Realize", "Configuration of identity, consent and preference centre", "Realize gate"), ("4 Realize", "Integration build and test", "Realize gate"),
       ("5 Deploy", "Cutover plan and go-live readiness", "Go-live gate"), ("5 Deploy", "Training and hypercare handover", "Go-live gate"), ("6 Run", "Data quality and AI-use review cadence", "Run review")],
 raid=[("Risk", "Merges combine two people or lose consent history under {rule}", "High", "Human queue for uncertain matches; keep history on merge"),
       ("Risk", "Data keeps flowing to a downstream tool after a withdrawal", "High", "Purpose check before every share"),
       ("Risk", "Customer data is stored outside the required region", "High", "Confirm region before build"),
       ("Assumption", "Source data from {sys} can be mapped to profile fields", "Medium", "Confirm in Explore"),
       ("Assumption", "Required sign-in methods are licensed and available in each country", "Medium", "Confirm in Prepare"),
       ("Issue", "Consent history may be incomplete in legacy records", "High", "Audit and remediate before migration"),
       ("Dependency", "Customer data steward named for every source system", "Medium", "Agree owners in Prepare"),
       ("Dependency", "Legal review of consent wording by country", "High", "Schedule in Explore"),
       ("Risk", "A data-subject request after {event0} is not completed in time", "High", "Tracked end-to-end process"),
       ("Risk", "Quality results reported without a stated baseline", "Medium", "Require baseline and method"),
       ("Assumption", "Product naming and edition match the customer contract", "Low", "Check before build"),
       ("Dependency", "Service and security owners agree response times", "Medium", "Agree in Explore")],
 quote_t=["Know them once.", "Fewer, better records.", "Consent travels with the customer.", "Share only for a reason.", "A good identity helps the customer first."],
 utility=[("consent-gap-check", "Check a planned use for missing or withdrawn consent before data is shared."),
          ("label-scenario-vs-measured", "Label every figure in a data-quality summary as scenario or measured."),
          ("register-ai-use", "Add an AI use that reads customer data to the AI use register with owner and human check."),
          ("explain-match", "Explain in plain words why two records were proposed as the same customer.")],
)
