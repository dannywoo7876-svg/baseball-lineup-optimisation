# Markov Chain Models of Baseball Scoring

**Towards batting-order optimisation — BSc Third Year Project, King's College London (in progress).**

How does the batting order of a fixed set of nine players affect expected runs? The approach is to model a half-inning as an absorbing Markov chain, compute expected runs exactly by first-step recursion, and check the results by simulation. The mathematics is tested on simple examples first and then applied to baseball step by step.

## Progress

| Stage | Status |
|---|---|
| 1. Foundations: Markov chains, coin game, half-inning model with one average batter | Done — [`foundations/`](foundations/) |
| 2. Nine-batter model: state (bases, outs, lineup slot), innings linked through the next leadoff batter | Next |
| 3. Data: choose the team and players, estimate each player's outcome probabilities from Retrosheet | Next |
| 4. Real-data results: nine-inning expected runs for a given batting order, checked by simulation | Planned |
| 5. Batting-order comparison and uncertainty | Planned |

## What has been shown so far

- **Two ways to model the same game.** A coin game (gambler's ruin) was written with the coin alone as the chain (Model 1) and with the money in the state as an absorbing chain (Model 2). Model 1 is solved exactly by first-step recursion, $t_x = 1 + \tfrac12 t_{x-1} + \tfrac12 t_{x+1}$, giving $t_x = x(\ell - x)$; Model 2 is solved by the fundamental matrix $N = (I - Q)^{-1}$. Collecting the recursion over all states gives $(I - Q)\,t = \mathbf{1}$, so the two are the same calculation, and the quantity conditioned on in the recursion is the Markov state.
- **Recursion applied to baseball.** With state (bases, outs), expected runs satisfy $v_x = r_x + \sum_e p(e)\, v_{\phi(x,e)}$. With one average batter (practice probabilities):

| Quantity | Exact (recursion) | Simulation |
|---|---:|---:|
| Expected runs per half-inning | 0.399 | 0.397 (s.e. 0.003) |
| Expected runs per nine innings | 3.592 | 3.604 (s.e. 0.020) |
| Plate appearances per half-inning | 4.412 | 4.411 |

The agreement checks the code against the model, not the model against real baseball. Full results, the run expectancy matrix and notes are in [`foundations/`](foundations/).

## Repository

| Path | Content |
|---|---|
| `foundations/` | Current work: code, results and notes for stage 1 |
| `sql/`, `data/` | SQLite queries on Retrosheet 2025 TOR data and the exported lineup file (to be revisited in stage 3) |
| `src/trial.py`, `results/` | Earlier exploratory prototype (October 2026), kept for record only |
| `docs/development-history.md` | Development log |

**Earlier prototype (October 2026).** An exploratory, AI-written script compared 137 batting orders for one 2025 Toronto lineup. It is not part of the current results and is kept only as a record; details are in `docs/development-history.md`.

## Retrosheet attribution

The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at 20 Sunset Rd., Newark, DE 19711.

[Retrosheet data-use notice](https://www.retrosheet.org/downloads/csvumpires.html). Retrosheet data may be corrected over time; results correspond to the dataset used for this prototype on 1 October 2026.
