# Model design

| | |
|---|---|
| **Status** | draft |
| **Last updated** | 2026-12-12 |
| **Related** | chat |

## Goal

Define what the network sees, what it outputs, and how its outputs turn into play. This spec will
change the most; it records the reasoning so later changes are informed.

## Current decisions

- **D1**: A **transformer encoder** reads a player's history (a sequence of hands, each a sequence
  of actions) and outputs the player's **embedding**: their point in the player space. Why: the
  same shape is used by recent work (AlphaExploitem, Maia-2) and it scales from Kuhn to real data.
- **D2**: The model reasons in **ranges, not specific hands**. The player's hidden cards are a
  probability distribution; each action updates it. A range may shrink to a few combos or one hand.
  Why: in HandHQ a regular's cards are revealed in only about 4% of their hands (see
  [HandHQ spec](../data/handhq.md)), while actions are seen in 100%.
- **D3**: **Showdowns calibrate, actions teach.** Learning comes mainly from action likelihoods
  (averaged over the range); revealed cards check calibration. Why: showdowns are a biased sample
  (only hands that went all the way).
- **D4**: **Separate the opponent model from our counter-strategy.** The network predicts how the
  opponent plays; a separate step computes a safe counter-strategy against that prediction, with a
  knob for how far to trust it. Why: mixing them into one output gives no clean training signal and
  no safety measure.

## Open questions

- The owner's original architecture (2026-12-11) is the starting hypothesis for later stages and
  is kept here for reference:
  - Input as a 20×12 joint hand-bucket × board-bucket tensor (outer product of a range histogram by
    in-range equity percentile and perceptual board categories).
  - Frozen GTO backbone (W_slow) plus a per-session fast adapter (W_fast) with a learned gate g_t,
    decay λ and a confidence weight β, meta-trained across many players.
  - Which parts survive? Candidates: the board categories (as features), the slow/fast split
    (vs. the transformer reading the history in context), the gate (vs. statistical confidence
    tests). To be tested by ablation, not decided up front.
- How the safe counter-strategy is computed (restricted response with a trust parameter,
  confidence-gated deviations, or learned). Compare in M1.
- Embedding size and whether the space is explicitly generative (e.g. a variational model) so we
  can sample new players from it.

## Decision history

### 2026-12-12: Initial model direction
- **Decision:** D1–D4 as above; original architecture kept as an open hypothesis.
- **Why:** Literature review and HandHQ check in chat. Range-based modeling was the owner's call.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat
