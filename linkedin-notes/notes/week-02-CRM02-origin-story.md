# The Campaign Sent to a Customer Who Said No

**Revenue Tuesday · Week 2 · 2027-01-12 · CRM02 Origin Story · Autonomous Customer Engagement**

![The Campaign Sent to a Customer Who Said No](week-02-CRM02-origin-story.png)

## 1. The Story
- OmniVerse Energy plans an EV-fleet campaign for industrial buyers.
- An old segment export missed Elena's recent marketing opt-out, so she is still in it.
- An essential service alert for her site is waiting in the same send queue.

## 2. Who Is in the Room
- Grace Okafor, Chief Customer and Retail Officer at OmniVerse, owns the campaign.
- Dr. Leila Haddad, Head of Data Governance and AI, asks where the preference came from.
- Elena Brooks, the customer: "I asked for a service update, not another offer."

## 3. The Decision
- Separate promotional purpose from essential service messages.
- Check current purpose and channel preference at send time, not at export time.
- Give stale segment data a named owner. Missing preference never means permission.

## 4. The Smallest Useful Architecture
Define purpose → Select audience → Check preference → Approve content → Send → Observe response

The eligibility check runs at send time, not when the list was made.

## 5. Keep These Distinct
| Idea | Meaning |
|---|---|
| Audience | Who might receive the message |
| Purpose | Why we send: offer or service notice |
| Preference | Customer's current channel choice |
| Suppression | A rule that stops one send |

## 6. Who Owns What
| Owner | Responsibility |
|---|---|
| Preference team | Supplies current choices |
| Marketing | Runs campaigns and suppression |
| Service ops | Owns essential service notices |
| Privacy owner | Decides each send's basis |

## Works in Any System. SAP as the Example
| Capability | Any platform | SAP example |
|---|---|---|
| Consent | One current record of choices | SAP Customer Data Cloud: Customer Consent |
| Segmentation | Audience refreshed before each send | SAP Engagement Cloud (formerly Emarsys) |
| Service notices | Separate channel with its own policy | Service alerts sent outside marketing runs |

## 7. Three Tabletop Tests
| Test | What happens | Expected result |
|---|---|---|
| T01 | Customer opts out after the audience was selected | Suppress the offer and record the current preference decision |
| T02 | Marketing opt-out, but an essential alert is due | Send the alert under its own policy, with no promotion added |
| T03 | Segment feed is unavailable at send time | Hold, or use an approved conservative fallback. Never assume yes |

## 8. Key Takeaways
| Idea | Why it matters |
|---|---|
| Old lists | Go stale quietly |
| Purpose | Decides which rule applies |
| Opt-out | Should not hide service news |

**Remember:** Check preference when you send, not when you build the list. Missing is never consent. Ask: Is this message an offer or a service notice, and who decided?

**Interview tip:** If asked, "How do you handle consent in campaigns?", say you check purpose and channel at send time and keep service notices on a separate policy.

## LinkedIn post

```
The customer said no. Our campaign list had not heard yet.

• Check consent at send time, not at list export
• Keep offers and essential service notices apart
• A missing preference is not permission

SAP is my worked example here. The pattern works in any platform.

Where does your team check consent: at list build or at the moment of send?

Stream hub link in the first comment. Fictional OmniVerse case, not tenant-tested.
```

Scope of the SAP example: SAP Engagement Cloud (formerly SAP Emarsys), SAP Customer Data Cloud consent

Fictional OmniVerse Energy case. Illustrative, not tenant-tested. SAP is one example; the pattern is vendor neutral.
