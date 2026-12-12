# poker-player-modeling-transformer

Learning a model of **human poker players** from hand histories.

A transformer reads a player's history of hands and places them as a point in a learned
**player space**. One model, two uses:
- **Profile and safely exploit** a real opponent, with an honest confidence level.
- **Sample realistic, human-like opponents** to practice against.

Recent research learns to exploit *hand-designed* bot opponents in small games. As far as we found,
nobody has learned a generative model of *real* human poker players. That's the gap this project
aims at. It's a study tool, never a real-time assistant during play.

## Status

Early research. The plan climbs a ladder of games with exact ground truth:

1. **Kuhn poker:** a transformer recovers synthetic players' tendencies and exploits them safely.
2. **Leduc poker:** the same, with a board card.
3. **HandHQ:** 36M real 2009 online hands. Does a learned player space beat hand-made archetypes?

See the [roadmap](specs/product/roadmap.md) for milestones and how each is measured.

## Where things are

| | |
|---|---|
| [specs/](specs/README.md) | Goals and decisions, with history. Start with the [vision](specs/product/vision.md) |
| [docs/concepts/](docs/concepts/) | Plain-language explainers of every concept the code uses (added as code arrives) |
| [CLAUDE.md](CLAUDE.md), [work_instructions.md](work_instructions.md) | How AI agents and humans work here: issues, branches, PRs, approvals |

Built from [LLM-Harness-Template](https://github.com/EyalBrilling/LLM-Harness-Template).
