# Vision and product direction

| | |
|---|---|
| **Status** | draft |
| **Last updated** | 2026-12-12 |
| **Related** | chat |

## Goal

Give serious no-limit hold'em players an edge no current tool gives them: a model of how *real*
humans play, learned from data, not hand-designed. The same model profiles a specific opponent
(with honest confidence) and generates realistic opponents to practice against.

## Current decisions

- **D1**: The core asset is a **learned player space**: a model that maps any player's hand history
  to a point (embedding), learned from human data. Sampling from the space gives human-like
  opponents; placing a real opponent in it gives a profile and a safe exploit. Why: academic work
  exploits *hand-made* bot populations; as of 2026-12 we found no work that learns a generative
  model of human poker players (see [literature review](../reviews/literature-2026-12.md)).
- **D2**: It is a **study and analysis tool, never real-time assistance**. Why: real-time
  assistance during play is banned on all major poker sites.
- **D3**: **No own playing platform.** Research data comes from public datasets (HandHQ, see
  [spec](../data/handhq.md)); product data comes from the user's own hand-tracker database
  (Hand2Note, HoldemManager, PokerTracker), processed on their machine. Why: a new platform would
  attract no players; serious players already own large databases of hands against their regulars.
- **D4**: Exploitation must be **safe**: the tool only recommends deviating from GTO as far as the
  evidence supports, and reports its confidence. Why: humans give few, noisy samples; overreacting
  to noise or tilt loses money.

## Open questions

- Which product comes first: opponent profiling from a user's database, or human-like sparring bots?
- Heads-up or 6-max as the product's target format?
- Terms of service: which sites allow analyzing one's own hand histories this way? Needs a check
  before any product work.
- Is the market big enough? Needs a check of what existing trainers (e.g. Advanced Poker Training)
  actually do under the hood.

## Decision history

### 2026-12-12: Initial direction
- **Decision:** D1–D4 as above.
- **Why:** Literature search (2026-12) showed bot-vs-bot "learning to exploit" is crowded, while
  modeling real humans is open. A check of HandHQ showed usable human data exists.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat
