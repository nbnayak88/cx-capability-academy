# The Checkout Worked, the Purchase Did Not

**Revenue Tuesday · Week 4 · 2027-01-26 · CRM04 Origin Story · Digital Commerce Enterprises**

![The Checkout Worked, the Purchase Did Not](week-04-CRM04-origin-story.png)

## 1. The Story
- Elena buys an illustrative energy-efficiency assessment on the OmniVerse Energy storefront.
- The page shows a final price before site and eligibility checks have finished.
- The page times out. She clicks again. Did she buy once, twice, or not at all?

## 2. Who Is in the Room
- Grace Okafor, Chief Customer and Retail Officer at OmniVerse, asks what to trust.
- Michael Reed, Group CFO, asks whether the second click can create a second charge.
- Elena Brooks, the customer, asks: did I purchase a service or only request it?

## 3. The Decision
- Keep cart, eligibility, payment authorisation and accepted order as separate states.
- Give each purchase attempt one reference so a retry finds the first outcome.
- Show a clear pending state the customer can recover from, online or with a person.

## 4. The Smallest Useful Architecture
Discover offer → Check eligibility → Show full terms → Confirm intent → Authorise pay → Acknowledge order

A success page is not proof of payment, acceptance or delivery.

## 5. Keep These Distinct
| Idea | Meaning |
|---|---|
| Cart | What the customer intends to buy |
| Eligibility | Whether this site can have it |
| Payment auth | Funds reserved, not yet settled |
| Accepted order | The seller has committed to it |

## 6. Who Owns What
| Owner | Responsibility |
|---|---|
| Commerce team | Owns catalog and checkout |
| Pricing | Supplies approved prices |
| Payments | Own authorisation and refunds |
| Order mgmt | Accepts or rejects the order |

## Works in Any System. SAP as the Example
| Capability | Any platform | SAP example |
|---|---|---|
| Storefront | Cart and checkout capture intent | SAP Commerce Cloud: cart and checkout |
| Payment | Provider authorises, does not accept | Payment provider connected to Commerce Cloud |
| Order acceptance | Back office confirms the order | Order passed to SAP S/4HANA as a sales order |

## 7. Three Tabletop Tests
| Test | What happens | Expected result |
|---|---|---|
| T01 | Eligibility fails after the cart was created | Explain the restriction before commitment, let her change or exit |
| T02 | Timeout, then the customer clicks again | Reuse the attempt reference, check the outcome before a new charge |
| T03 | Payment authorised but the order is rejected | Show unresolved status, assign reconciliation, release or refund |

## 8. Key Takeaways
| Idea | Why it matters |
|---|---|
| Success page | Is a message, not a fact |
| One reference | Makes retries safe |
| Pending state | Keeps the customer informed |

**Remember:** Intent, payment and accepted order are three facts. Never show one as if it were all three. Ask: If the customer clicks twice, what stops a second charge?

**Interview tip:** If asked, "How do you design a safe checkout?", say you separate cart, eligibility, payment and accepted order, and reuse one attempt reference on every retry.

## LinkedIn post

```
The checkout said success. The purchase was still uncertain.

• Separate intent, payment authorisation and order
• Use one attempt reference so a retry is safe
• Design a pending state the customer can trust

SAP is my worked example here. The pattern works in any platform.

How does your storefront handle a timeout followed by a second click?

Stream hub link in the first comment. Fictional OmniVerse case, not tenant-tested.
```

Scope of the SAP example: SAP Commerce Cloud, payment provider integration, SAP S/4HANA sales order

Fictional OmniVerse Energy case. Illustrative, not tenant-tested. SAP is one example; the pattern is vendor neutral.
