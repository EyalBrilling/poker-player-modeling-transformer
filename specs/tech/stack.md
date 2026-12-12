# Tech stack and layout

| | |
|---|---|
| **Status** | draft |
| **Last updated** | 2026-12-12 |
| **Related** | chat |

## Goal

Pick tools that make experiments fast to write and fast to run, at the scale of Kuhn, Leduc and a
few million human hands.

## Current decisions

- **D1**: **Python** with **NumPy** for games and solvers and **PyTorch** for models. Why: fastest to
  develop; small games are vectorized and run in seconds. Revisit compiled code (Rust or C++) only
  if a real bottleneck appears (likely hand evaluation at HandHQ scale).
- **D2**: Datasets live in `data/`, which is git-ignored, and are fetched by scripts. Why: the repo
  is public and the data is large (see [HandHQ spec](../data/handhq.md)).
- **D3**: Planned layout (created as the code arrives):

  ```
  src/pokermodel/
    games/       Kuhn, Leduc, later hold'em: rules, states, exact EV
    solver/      GTO (CFR), best response, exploitability, restricted response
    opponents/   parametric opponent distribution, noise, tilt, held-out types
    model/       transformer encoder, heads
    train/       training loops
    eval/        metrics and plots
  apps/          Streamlit apps (session replay)
  scripts/       data download, experiment entry points
  docs/concepts/ plain-language explainers
  tests/
  ```

- **D4**: **Visualization tools.** TensorBoard for training curves and the Embedding Projector
  (the learned player space, as interactive PCA, t-SNE or UMAP views). A local Streamlit app for
  session replay: step through a session hand by hand and watch the model's estimate converge
  (issue #9). Weights & Biases is optional and only for synthetic data, since it sends data to an
  external service. Why: the owner wants to see the model working, not only read numbers;
  TensorBoard and Streamlit run locally and are standard with PyTorch.
- **D5**: **Tooling.** uv manages the environment and pins Python 3.12 (`.python-version`); pytest
  runs the tests; ruff lints and formats; GitHub Actions runs lint, format check and tests on
  Ubuntu and Windows for every push to `main` or an epic/child branch and for every PR. Why: one
  command sets up any machine, 3.12 is safe for PyTorch and scientific libraries, and CI gives
  "checks pass" in the merge rules a real meaning.
- **D6**: **Commands**, run from the repo root in PowerShell (or any shell). They are written as
  `python -m uv ...` so they work even when the `uv` command is not on PATH, which is the case
  after `pip install --user uv` on Windows. If `uv` is on your PATH, `uv ...` works the same.

  | What | Command |
  |---|---|
  | Get uv (once per machine) | `python -m pip install --user uv` |
  | Install (creates `.venv`, installs Python 3.12 if missing) | `python -m uv sync` |
  | Run tests | `python -m uv run pytest` |
  | Lint | `python -m uv run ruff check .` |
  | Format | `python -m uv run ruff format .` |
  | Kuhn Explorer (interactive app, opens in the browser) | `python -m uv run streamlit run apps/kuhn_explorer.py` |
  | Kuhn demo (text version, plot in `outputs/kuhn/`) | `python -m uv run python scripts/kuhn_demo.py` |

## Open questions

- None right now. PyTorch is added as a dependency by the issue that first uses it (#6).

## Decision history

### 2026-12-12: Commands written for Windows; Streamlit, pandas and Altair added
- **Decision:** D6 commands are written as `python -m uv ...`, and the Kuhn Explorer command is
  added. Streamlit, pandas and Altair are dependencies (for `apps/`).
- **Why:** On the owner's Windows machine `uv` is not on PATH after `pip install --user uv`, so
  `uv ...` failed; `python -m uv` always works. The owner asked for an interactive visualizer for
  the #3 walkthrough.
- **Replaces:** D6 commands written as `uv ...`, with a footnote about `python -m uv`.
- **Decided by:** Eyal, in chat (recorded in #3)

### 2026-12-12: First runtime dependencies and the Kuhn demo
- **Decision:** NumPy and matplotlib are now dependencies; the Kuhn demo command is added to D6.
  Experiment outputs go to `outputs/` (git-ignored).
- **Why:** #3 needs arrays for the solver and a plot for the convergence curve.
- **Replaces:** the open question "NumPy and PyTorch are added by the issues that first use them"
  (NumPy is now added; PyTorch still waits for #6).
- **Decided by:** agent, implementing the approved design note on #3

### 2026-12-12: Tooling and commands
- **Decision:** Added D5 (uv, Python 3.12, pytest, ruff, GitHub Actions on Ubuntu and Windows) and
  D6 (commands).
- **Why:** Approved by the owner in chat as the design note for #2.
- **Replaces:** the open questions on package manager, test runner and commands.
- **Decided by:** Eyal, in chat (recorded in #2)

### 2026-12-12: Visualization tools
- **Decision:** Added D4 (TensorBoard with the Embedding Projector, a Streamlit session replay app,
  W&B optional for synthetic data only) and `apps/` to the layout in D3.
- **Why:** The owner asked to see the model's abilities while it works.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat

### 2026-12-12: Initial stack
- **Decision:** D1–D3 as above.
- **Why:** Discussed in chat: prototype speed over raw performance at this stage.
- **Replaces:** nothing (new)
- **Decided by:** Eyal, in chat
