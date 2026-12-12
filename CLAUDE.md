# CLAUDE.md

Guidance for Claude (and any AI agent) working in this repository.

## Project: poker-player-modeling-transformer

A research project, aiming at a product, that learns a **model of human poker players** from hand
histories. A transformer reads a player's history of hands and places the player as a point in a
learned **player space**. The same space serves two uses: **profiling and safely exploiting** a
real opponent (from the user's own hand-history database), and **sampling realistic, human-like
opponents** for practice. It is a study tool for no-limit hold'em players, never a real-time
assistant during play.

The work climbs a ladder of games with exact ground truth (Kuhn poker, then Leduc), and then moves
to real human data (the public HandHQ dataset).

The goals and decisions behind the project live in [specs/](specs/README.md):
- [Vision and product direction](specs/product/vision.md)
- [Research roadmap and milestones](specs/product/roadmap.md)
- [Model design](specs/tech/model.md)
- [Tech stack and layout](specs/tech/stack.md)
- [HandHQ dataset](specs/data/handhq.md)
- [Literature review, 2026-12](specs/reviews/literature-2026-12.md)

## Before you do anything

1. Read [work_instructions.md](work_instructions.md). It defines how work flows through GitHub:
   epics, child issues, branches, PRs, labels, approvals and specs. Following it is mandatory.
2. Find the GitHub issue you are working on. **No issue, no work.** If there is none, stop and
   propose one (see "Creating issues" in work_instructions.md).
3. Read the issue's parent epic so you understand the bigger goal.
4. Read the specs related to the issue (start from the [specs index](specs/README.md)).

## Specs

- Specs in `specs/` are the source of truth for goals and decisions. Act on their
  "Current decisions" section. If code or an issue disagrees with a spec, raise it in the issue.
- If your change affects a decision, update the spec **in the same PR**.
- "Decision history" is append-only: add a dated entry at the top, never edit or delete old ones.
- Changing a decision in a spec with status `agreed` needs human approval.

## Hard rules

- Never push directly to `main`. Changes reach `main` only through an epic PR.
- Merge an epic PR into `main` only after a human approves it.
- Merge anything labeled `needs-human-approval` only after a human approves it.
- Work only inside the scope of your issue. If you find other work, open a new issue for it
  instead of doing it.
- Every change must trace back to an acceptance criterion on an issue.
- Don't commit secrets, API keys, or personal data about real users.
- When unsure, ask in the issue (comment) rather than guessing.

### Project-specific rules

- **Understanding is a deliverable.** The human owner directs the design; agents write the code.
  Every feature PR that introduces a concept (a game, a solver, a metric, a model part) adds or
  updates a plain-language explainer in `docs/concepts/`, and lists it in the PR. Explainers cover
  only what is specific to this project (how the concept appears in our code, how to read its
  output, the choices we made and why) and link out for general theory; they are not textbooks.
  See [roadmap spec](specs/product/roadmap.md), D5.
- **Discuss before, walk through after.** Every issue has a design gate (post a design note and wait
  for the owner's approval before writing code) and a walkthrough gate (demo the result and walk
  through the explainer; the issue closes only when the owner confirms it is clear). See
  [roadmap spec](specs/product/roadmap.md), D7.
- **Every experiment ends in a measurable result.** An experiment PR includes the numbers or plots
  it produced and how to reproduce them with one command.
- **No raw hand-history data in git.** The repo is public. Datasets are downloaded by scripts into
  `data/` (git-ignored). Never commit hand histories, player IDs, or files derived from them
  that identify players. See [HandHQ spec](specs/data/handhq.md).
- **Never build real-time assistance.** No feature may read a live table or advise during play.
  See [vision spec](specs/product/vision.md), D2.

## Repository layout and commands

See [specs/tech/stack.md](specs/tech/stack.md) (D6) for all commands. In short:
`python -m uv sync` to install, `python -m uv run pytest` to test, `python -m uv run ruff check .`
and `python -m uv run ruff format .` to lint and format. Run all three before opening a PR; CI runs
them too. The owner works on Windows: always give commands in this `python -m uv` form, which works
in PowerShell without `uv` on PATH.
