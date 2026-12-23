# The Quote That Promised Unconfirmed Energy

**Revenue Tuesday · Week 3 · 2027-01-19 · CRM03 Origin Story · Intelligent Revenue Organizations**

![The Quote That Promised Unconfirmed Energy](week-03-CRM03-origin-story.png)

## 1. The Story
- Elena asks OmniVerse Energy for a renewable supply proposal for a new industrial site.
- A salesperson wants to commit a date, a discount and a green claim before evidence.
- A probability-weighted opportunity is being spoken about as if it were a signed contract.

## 2. Who Is in the Room
- Grace Okafor, Chief Customer and Retail Officer at OmniVerse, sees the risk first.
- Farah Al-Hassan, Chief Operating Officer, asks which owner confirmed the capacity.
- Elena Brooks, the customer, asks a simple question: what is actually guaranteed?

## 3. The Decision
- Record quote assumptions, price validity, approval limits and claim evidence.
- Unconfirmed supply becomes an explicit condition on the quote, not a hidden promise.
- Any change after approval needs a new quote version and fresh approval.

## 4. The Smallest Useful Architecture
Qualify need → Assess deal → Validate inputs → Approve quote → State conditions → Hand off terms

A quote is an offer with conditions, not a delivery confirmation.

## 5. Keep These Distinct
| Idea | Meaning |
|---|---|
| Opportunity | A possible deal with a probability |
| Quote version | One approved offer at one point |
| Supply assumption | Capacity not yet confirmed by ops |
| Accepted terms | What the customer actually agreed |

## 6. Who Owns What
| Owner | Responsibility |
|---|---|
| Sales | Owns opportunity and quote |
| Pricing | Owns commercial rules |
| Operations | Confirms supply and dates |
| Contracts | Own accepted commitments |

## Works in Any System. SAP as the Example
| Capability | Any platform | SAP example |
|---|---|---|
| Opportunity | Stage and probability, not a promise | SAP Sales Cloud: opportunity management |
| Quote approval | Versioned quote with approval limits | SAP Sales Cloud quotes or SAP CPQ approvals |
| Order handoff | Only accepted terms move to fulfilment | Accepted quote becomes an S/4HANA sales order |

## 7. Three Tabletop Tests
| Test | What happens | Expected result |
|---|---|---|
| T01 | Price changes after the quote was approved | Keep the offered version, apply validity and reapproval rules |
| T02 | Supply date has no operations confirmation | Show it as conditional. Do not claim guaranteed delivery |
| T03 | AI drafts an unsupported green-energy claim | Hold it, ask for verifiable evidence and accountable approval |

## 8. Key Takeaways
| Idea | Why it matters |
|---|---|
| Probability | Is not commitment |
| Conditions | Protect the customer and you |
| Green claims | Need evidence before print |

**Remember:** A quote is not dispatch confirmation, a delivery guarantee or proof of renewable origin. Ask: Who confirmed this supply date, and is it written on the quote?

**Interview tip:** If asked, "How do you stop sales overpromising?", say every quote version carries its assumptions, validity and approvals, and unconfirmed supply is a condition.

## LinkedIn post

```
The quote looked great. Nobody had confirmed the energy behind it.

• Treat unconfirmed supply as a stated condition
• Version every quote and keep its approvals
• Ask for evidence before any green claim goes out

SAP is my worked example here. The pattern works in any platform.

What is the riskiest promise you have seen made in a quote before ops agreed?

Stream hub link in the first comment. Fictional OmniVerse case, not tenant-tested.
```

Scope of the SAP example: SAP Sales Cloud opportunities and quotes, SAP CPQ, SAP S/4HANA sales order

Fictional OmniVerse Energy case. Illustrative, not tenant-tested. SAP is one example; the pattern is vendor neutral.
