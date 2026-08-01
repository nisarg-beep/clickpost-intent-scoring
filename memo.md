# Memo: Intent Capture & Outbound Activation for ClickPost's ICP

**Author:** Nisarg · **Role:** AI Engineer Intern (Take-Home) · **Scope:** ClickPost's US D2C ICP ($5M–$100M GMV)

---

## 1. Signal Taxonomy

Buying intent for ClickPost's ICP (CX Head / CTO / Founder at a $5-100M GMV US D2C brand) isn't
abstract growth — it's evidence that a brand's **current post-purchase experience is actively
breaking**, since that's the exact pain ClickPost is built to solve. I defined five signal
categories, graded by how directly each predicts near-term buying intent:

| Grade | Signal Type | Why it matters |
|---|---|---|
| 1 | **Pain** — public complaints (Trustpilot, BBB, PissedConsumer) about shipping delays, refund friction, unresponsive support | Most direct evidence: customers are already telling the world something is broken |
| 2 | **Stack** — confirmed use of a named competitor (Loop, AfterShip, Redo, Onward) | Tells us exactly who to displace, not just that a generic need exists |
| 3 | **Org** — new CX/Ops/CTO hire | New leaders typically audit vendor stacks in their first 90 days |
| 4 | **Hiring** — open Returns/Logistics/CX Platform roles | Signals the pain has become a funded, budgeted problem |
| 5 | **Growth** — funding, expansion, new product lines | Weak alone; only meaningful as a multiplier alongside another signal |

I deliberately down-weighted growth signals on their own, since a funding round says
nothing about post-purchase experience specifically — a trap the brief itself flags.

---

## 2. Methodology

1. **Capture (Layer 2):** Searched 2-3 public sources per brand (Trustpilot, BBB, PissedConsumer,
   company returns pages, brand-partner case studies) across all 25 accounts, logging every finding
   with a direct source URL and approximate date in `signals.csv`.
2. **Score (Layer 3):** Built `score_intent.py`, which applies HR's suggested grading approach —
   each signal type earns a fixed point value, decayed by a **time-box**: full weight ≤90 days,
   half weight 91-180 days, excluded beyond that. Brand score = sum of all weighted signals.
   Output: `scored_accounts.csv`, fully re-runnable and auditable.
3. **Activate (Layer 4):** For the top 5 scored brands, wrote a LinkedIn message + follow-up email
   per brand, each referencing the *specific* captured signal — not generic personalization. 
   When i did this i found out that Solo Stove and Chubbies have the same CEO under the same parent company yet i have drafted
   the message for both. 

---

## 3. Tradeoffs — What I included, what I didn't, and why

| Decision | Reason (one line) |
|---|---|
| Manual/guided web search over automated scraping | Avoids ToS violations on review/BBB sites within the project's time-box |
| Score = raw sum, not normalized per signal count | Keeps the CSV to one unambiguous score column for a non-technical reader |
| 90/180-day time-box with hard cutoff beyond 180 days | Prioritizes *current* intent over historical complaint volume |
| Logged "no signal found" rows instead of skipping brands silently | Makes coverage gaps visible and honest rather than hidden |
| Included brands with policy-driven no-returns (Feastables, Graza) | Shows deliberate exclusion logic, not a missed search |
| Top 5 chosen by score, not manually reordered for messaging strength | Keeps selection defensible and reproducible over "best story" bias |
| Rule-based scoring over LLM-as-judge | Fully explainable to a sales leader; no black-box reasoning to defend |
| One pain-heavy scoring pass rather than deep multi-source dig on all 25 | Time-boxed to ~15-20 hrs; depth prioritized on top candidates instead |
| Kept stale signals (e.g. Feb 2025) in the CSV but zeroed their score | Preserves audit trail without letting old data inflate a score |

**Known limitation:** because score is a raw sum, brands with more publicly searchable
complaints can outrank brands with stronger but sparser signals (e.g. Liquid Death and
Parade's clean, competitor-displacement stack signals scored lower than pain-heavy
brands, despite arguably being stronger *outreach angles*). I chose not to manually override
the ranking to keep the scoring logic honest and reproducible — but flagging this tradeoff
explicitly here, since a sales leader might reasonably weight "who's already unhappy with a
named competitor" higher than raw pain-signal volume.

---

## 4. What I'd build next with more time or data

- **Stack & org signal coverage at scale:** most of my signal mix ended up pain-heavy because
  it's the easiest to search; with more time I'd systematically check LinkedIn Jobs + company
  career pages for every brand, not just a subset.
- **Weighted, not summed, scoring:** an average-per-signal or diminishing-returns score would
  reduce the "more reviews found = higher score" bias noted above.
- **Paid enrichment (Clearbit/Crunchbase) for growth signals:** funding/expansion data was the
  hardest category to verify for free — a paid API would close this gap fast.
- **LLM-as-judge cross-check:** run the rule-based score against an LLM's independent read of
  the same evidence, and treat large disagreements as a flag for manual review — not to replace
  the explainable score, but to sanity-check it.
