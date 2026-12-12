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
- **D4**: **Visualization tools.** TensorBoard for training curves and the Embedding Projector
  (the learned player space, as interactive PCA, t-SNE or UMAP views). A local Streamlit app for
  session replay: step through a session hand by hand and watch the model's estimate converge
  (issue #9). Weights & Biases is optional and only for synthetic data, since it sends data to an
  external service. Why: the owner wants to see the model working, not only read numbers;
  TensorBoard and Streamlit run locally and are standard with PyTorch.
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

## Open questions

- Package manager (uv vs. pip) and test runner (pytest is the default) are fixed with the first code.
- Commands (install, run, test, lint) are added here with the first code.

## Decision history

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
