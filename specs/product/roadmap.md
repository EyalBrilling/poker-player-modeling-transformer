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
  in `docs/concepts/`. Each explainer covers only what is specific to this project (how the
  concept appears in our code, how to read its output, the choices we made and why) and links to
  outside sources for the general theory. Why: the owner directs the design and must understand
  every concept; agents write the code. Explainers are not textbooks: the general theory already
  exists, while our choices exist nowhere else.
- **D6**: Milestones and their success measures:

  | # | Milestone | Done when |
  |---|---|---|
  | M1 | Kuhn: player modeling | A transformer, given a session's history, recovers the bot's true parameters, and its counter-strategy captures a stated share of the oracle best response's gain, with bounded loss against GTO. Plots: gain vs. hands, estimate error vs. hands, loss vs. GTO bot, held-out types. |
  | M2 | Leduc: board cards | Same measures in Leduc, where ranges shift with the board. |
  | M3 | HandHQ: first human test | Player space learned on HandHQ predicts held-out players' actions better (log-likelihood) than a population baseline and than hand-made archetypes. |
  | M4 | Safe exploitation on humans | Counter-strategies against modeled human players, with a confidence report. |
  | M5 | Product prototype | Import a hand-history file, get an opponent profile with confidence, and play against a bot sampled near that profile. |

- **D7**: **Every stage is discussed, before and after.** Each issue has two gates. *Design gate:*
  before any code, the agent posts a design note on the issue (what we build, the choices, a
  recommendation, and what the owner will be able to see when it's done) and waits for the owner's
  approval. *Walkthrough gate:* before the issue closes, the agent demos the result and walks
  through the explainer, and the owner confirms it is clear. Why: the owner must understand every
  stage, and reading an explainer after the fact is not enough.
- **D8**: **The transformer design is its own discussion**, held after the Kuhn engine (#3) and
  before the player generator (#4) is built (issue #8). Why: by then the owner knows what the
  network reads, and its decisions shape what #4 and #5 must produce.

## Open questions

- The exact share of oracle gain and loss bound for M1 are set in the M1 epic once the baseline
  numbers exist.
- Do we also compare against a simple counting baseline (Bayesian action counts plus restricted
  response) in M1? Recommended: yes, the network must beat it to matter.

## Decision history

### 2026-12-12: Explainers cover only project-specific content
- **Decision:** D5 now says explainers cover only what is specific to this project and link out
  for general theory.
- **Why:** The owner pointed out that general theory is already known and documented elsewhere;
  what needs writing down is how it appears in our code and why we chose it.
- **Replaces:** D5 "Each milestone ships with plain-language explainers in `docs/concepts/`"
  (no scope given).
- **Decided by:** Eyal, in chat (recorded in #3)

### 2026-12-12: Discussion gates and a dedicated transformer discussion
- **Decision:** Added D7 (design and walkthrough gates on every issue) and D8 (transformer design
  discussion as its own issue, #8, between #3 and #4).
- **Why:** The owner wants to discuss and understand every stage, not just read explainers.
- **Replaces:** nothing (new). D5 still holds; D7 strengthens it.
- **Decided by:** Eyal, in chat

### 2026-12-12: Initial roadmap
- **Decision:** D1–D6 as above.
- **Why:** Agreed in chat: start small but with a network, keep the owner's understanding central,
  and make every step measurable to avoid abandoning the project.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat
