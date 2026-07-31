# ClickPost AI Engineer Intern — Take-Home Submission

Intent Capture & Outbound Activation for ClickPost's US ICP.

## Repo Structure

```
.
├── signals.csv              # Layer 2: captured intent signals for all 25 accounts
├── score_intent.py          # Layer 3: scoring script (grade + time-box logic)
├── scored_accounts.csv      # Layer 3: output — ranked accounts by intent score
├── outbound_sequences.md    # Layer 4: LinkedIn + email sequences for top 5 accounts
├── memo.md                  # Taxonomy, methodology, tradeoffs, next steps
└── README.md                # This file
```

## Requirements

- Python 3.10+ (uses the `|` union type syntax in type hints)
- No external packages — uses only Python's standard library (`csv`, `re`, `datetime`, `collections`)

## How to Run

1. Make sure `signals.csv` is in the same directory as `score_intent.py`.
2. Run the scoring script:

   ```bash
   python3 score_intent.py
   ```

3. This prints a ranked summary to the console and writes `scored_accounts.csv` with the
   full ranked output (rank, brand, intent score, signals counted/total, top reason).

## Notes on Approach

- Signal capture (Layer 2) was done via guided manual web search rather than automated
  scraping, to stay within each source's terms of service given the project's time-box.
- Scoring (Layer 3) follows a grade + time-box model (full weight ≤90 days, half weight
  91-180 days, excluded beyond 180 days) — see `memo.md` for the full reasoning and
  tradeoffs behind every design decision.
- Full context on methodology, limitations, and what I'd build next with more time is in
  `memo.md`.
