# Research roadmap and milestones

| | |
|---|---|
| **Status** | draft |
| **Last updated** | 2026-12-12 |
| **Related** | chat |

## Goal

A path from zero to "a learned player space beats hand-made archetypes on real human data", in
steps that each end with a measurable result and that the owner fully understands. The steps exist
to keep the project alive: small, visible wins, never weeks without a graph.

## Current decisions

- **D1**: Climb a **ladder of games**: Kuhn poker → Leduc poker → real human data (HandHQ). Why:
  small games have exact ground truth (true strategies, exact exploitability), so every result can
  be checked; every paper in the field validates there first.
- **D2**: **A network from day one**, even in Kuhn. Why: the substance is the model and the tooling
  around it, not hand-coding classic algorithms. If the approach fails in Kuhn, that is a bug or a
  design flaw, found cheaply.
- **D3**: The **game solver is a measuring instrument**, not the project. It provides GTO, best
  responses and exploitability so the network's results can be measured.
- **D4**: Synthetic opponents are a **distribution, not a list**: GTO plus random per-session
  deviations, with noise, tilt episodes, mid-session style switches, and **held-out deviation types**
  used only for testing. Why: four fixed archetypes teach classification, not modeling.
- **D5**: **Understanding is a deliverable.** Each milestone ships with plain-language explainers
  in `docs/concepts/`. Why: the owner directs the design and must understand every concept; agents
  write the code.
- **D6**: Milestones and their success measures:

  | # | Milestone | Done when |
  |---|---|---|
  | M1 | Kuhn: player modeling | A transformer, given a session's history, recovers the bot's true parameters, and its counter-strategy captures a stated share of the oracle best response's gain, with bounded loss against GTO. Plots: gain vs. hands, estimate error vs. hands, loss vs. GTO bot, held-out types. |
  | M2 | Leduc: board cards | Same measures in Leduc, where ranges shift with the board. |
  | M3 | HandHQ: first human test | Player space learned on HandHQ predicts held-out players' actions better (log-likelihood) than a population baseline and than hand-made archetypes. |
  | M4 | Safe exploitation on humans | Counter-strategies against modeled human players, with a confidence report. |
  | M5 | Product prototype | Import a hand-history file, get an opponent profile with confidence, and play against a bot sampled near that profile. |

## Open questions

- The exact share of oracle gain and loss bound for M1 are set in the M1 epic once the baseline
  numbers exist.
- Do we also compare against a simple counting baseline (Bayesian action counts plus restricted
  response) in M1? Recommended: yes, the network must beat it to matter.

## Decision history

### 2026-12-12: Initial roadmap
- **Decision:** D1–D6 as above.
- **Why:** Agreed in chat: start small but with a network, keep the owner's understanding central,
  and make every step measurable to avoid abandoning the project.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat
