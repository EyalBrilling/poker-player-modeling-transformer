# HandHQ dataset

| | |
|---|---|
| **Status** | draft |
| **Last updated** | 2026-12-12 |
| **Related** | chat |

## Goal

Record what we know about our main source of human data, what was verified, and how it may be used.

## Current decisions

- **D1**: HandHQ (inside the University of Toronto PHH dataset) is the **research dataset** for human
  play. About 36 million real-money online no-limit hold'em hands, July 2009, 25NL to 1000NL, six
  sites, in the PHH text format. Sources: [GitHub](https://github.com/uoftcprg/phh-dataset),
  [Zenodo v2 zip, 1.8 GB](https://zenodo.org/records/13997158),
  [Zenodo latest, data.7z, 13.3 GB](https://doi.org/10.5281/zenodo.10796885).
- **D2**: **Player IDs are consistent across hands** (verified 2026-12-12). In a 60-file sample of
  PokerStars 200NL (59,991 hands, about 5% of that site and stake): 3,247 players, 704 with 100+
  hands, 119 with 500+, 39 with 1,000+. The heaviest player had 2,806 hands across 52 tables, 2 days
  and 28 files. Per-player modeling is possible.
- **D3**: **Hidden cards are the norm.** In the same sample, 20.9% of hands reach the river, 15.5%
  show any cards, and the heaviest player's cards were revealed in 4.3% of their hands. See
  [model spec](../tech/model.md), D2–D3.
- **D4**: The zip can be read **remotely with HTTP range requests**, so single files can be fetched
  without downloading the whole archive.
- **D5**: **No raw data or player IDs in git.** Data is fetched into `data/` by scripts.

## Open questions

- License and terms of use of the HandHQ portion. Must be checked before any product use or
  before publishing derived models.
- Does the latest Zenodo version still contain the full 36M HandHQ hands, and in what layout?
- The data is from 2009, before solvers. How much does a model learned there transfer to today's
  players? (Fine for proving the method; matters for the product.)

## Decision history

### 2026-12-12: Dataset chosen and player IDs verified
- **Decision:** D1–D5 as above.
- **Why:** Sample check in chat confirmed consistent IDs and enough hands per player.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat
