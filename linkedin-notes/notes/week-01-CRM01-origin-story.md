# The Record That Belonged to Three Customers

**Revenue Tuesday · Week 1 · 2027-01-05 · CRM01 Origin Story · Connected Customer Enterprises**

![The Record That Belonged to Three Customers](week-01-CRM01-origin-story.png)

## 1. The Story
- OmniVerse Energy serves Elena's group: a buying HQ, two delivery sites and a fleet account.
- A matching rule sees similar names and proposes merging all of them into one customer.
- A merge would let a site contact see and approve things meant for the whole group.

## 2. Who Is in the Room
- Grace Okafor, Chief Customer and Retail Officer at OmniVerse, asks for one customer view.
- Dr. Leila Haddad, Head of Data Governance and AI, asks: one view of which relationship?
- Elena Brooks, the customer, says a delivery contact cannot sign for every site.

## 3. The Decision
- Keep organisation, contact, account and service site as separate objects.
- Link them in a reviewable relationship map with source IDs, not an automatic merge.
- Merge only when identity evidence supports it, and keep a correction route.

## 4. The Smallest Useful Architecture
Identify the need → Resolve identity → Validate link → Authorise use → Show scoped view → Correct and log

Reversible links first. Merge only on evidence, with a steward.

## 5. Keep These Distinct
| Idea | Meaning |
|---|---|
| Party | The legal person or organisation |
| Contact | A person acting for a party |
| Account | A commercial or billing relationship |
| Service site | Where energy or service is delivered |

## 6. Who Owns What
| Owner | Responsibility |
|---|---|
| Data steward | Approves party relationships |
| Identity team | Authenticates who logs in |
| CRM owner | Owns account interactions |
| Billing owner | Owns billing accounts |

## Works in Any System. SAP as the Example
| Capability | Any platform | SAP example |
|---|---|---|
| Identity match | Match rules propose, a steward decides | SAP Customer Data Cloud: profile matching |
| Relationships | Party, contact and site, with source IDs | SAP S/4HANA business partner relationships |
| Golden record | Governed change with history | SAP Master Data Governance: business partner |

## 7. Three Tabletop Tests
| Test | What happens | Expected result |
|---|---|---|
| T01 | Same name, different legal entity | Hold the merge, keep both source IDs, route to the steward |
| T02 | Site contact asks to see the whole group | Check relationship scope, disclose only what is authorised |
| T03 | Source correction arrives after linking | Version the link, refresh affected views, keep the history |

## 8. Key Takeaways
| Idea | Why it matters |
|---|---|
| One view | Is not one customer |
| A login | Is not purchasing authority |
| Reversible links | Beat irreversible merges |

**Remember:** A unified profile never grants authority to buy, see more data or overwrite billing. Ask: One view of which relationship, and who confirmed it?

**Interview tip:** If asked, "How do you build Customer 360?", say you separate party, contact, account and site, link them with source IDs, and merge only on evidence.

## LinkedIn post

```
Our matching rule found one customer. The customer said there were three.

• Keep party, contact, account and site as separate objects
• Link with source IDs before you ever merge
• A login proves identity, not authority to buy

SAP is my worked example here. The pattern works in any platform.

Where has an automatic merge caused you trouble in a CRM or MDM project?

Stream hub link in the first comment. Fictional OmniVerse case, not tenant-tested.
```

Scope of the SAP example: SAP Customer Data Cloud, S/4HANA business partner, SAP Master Data Governance

Fictional OmniVerse Energy case. Illustrative, not tenant-tested. SAP is one example; the pattern is vendor neutral.
