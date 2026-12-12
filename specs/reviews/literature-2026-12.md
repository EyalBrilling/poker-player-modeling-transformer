# Literature review, 2026-12

| | |
|---|---|
| **Status** | draft |
| **Last updated** | 2026-12-12 |
| **Related** | chat |

## Goal

What already exists, so the project builds on it and aims at the open gap. Reviews decide nothing;
the decisions they led to are in [vision](../product/vision.md) and [model](../tech/model.md).

## Findings

**Crowded: learning to exploit synthetic opponents in small games.**
- L2E: Learning to Exploit Your Opponent (2021), [arXiv 2102.09381](https://arxiv.org/abs/2102.09381).
  Meta-learning fast adaptation to unknown opponents; small poker games.
- In-Context Exploiter (2024), [arXiv 2408.05575](https://arxiv.org/abs/2408.05575). One transformer
  adapts in context, without weight updates.
- Adapting Beyond the Depth Limit (2025), [arXiv 2501.10464](https://arxiv.org/abs/2501.10464).
  Exploit a known weak opponent while staying robust.
- StratFormer (2026), [arXiv 2604.25796](https://arxiv.org/abs/2604.25796). Transformer opponent
  modeling then exploitation in Leduc.
- AlphaExploitem (2026), [arXiv 2605.09150](https://arxiv.org/abs/2605.09150). Hierarchical
  transformer over earlier hands in a session; exploits weak opponents without losing to Nash.
- CS-RNR: Agents That Certify Their Own Exploits (2026),
  [arXiv 2607.28520](https://arxiv.org/abs/2607.28520). Exploits only statistically confirmed
  deviations, with a safety certificate.
- Classic: Restricted Nash Response (Johanson et al. 2007), Data-Biased Response (2009), Safe
  Opponent Exploitation (Ganzfried & Sandholm 2015).

All of these use synthetic or scripted opponents, not human data.

**Open: modeling real humans.**
- Maia (chess): predicts human moves by skill level, [arXiv 2006.01855](https://arxiv.org/abs/2006.01855);
  individual players, [arXiv 2008.10086](https://arxiv.org/abs/2008.10086); Maia-2,
  [arXiv 2409.20553](https://arxiv.org/abs/2409.20553). No poker equivalent found.
- Playing the Player (2025 white paper), [arXiv 2512.04714](https://arxiv.org/abs/2512.04714).
  Claims a profitable AI modeling human imperfection; self-reported, no baselines.

**Data and products.**
- PHH format and dataset, [arXiv 2312.11753](https://arxiv.org/abs/2312.11753). See
  [HandHQ spec](../data/handhq.md).
- Training apps sell archetype opponents (Advanced Poker Training, MyPokerCoach.AI, Alien Poker
  Club). They appear scripted; not verified.

## Caveats

Summaries of 2024–2026 papers come from their abstracts only. Read the full papers before
relying on details.
