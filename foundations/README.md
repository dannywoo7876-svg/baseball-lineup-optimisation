# Foundations: from a coin game to a nine-inning Markov model

**BSc Third Year Project (KCL) — learning stage, in progress.**
The approach is to test the mathematics on simple examples first, then build the baseball model step by step.

This folder restarts the modelling from first principles. It is separate from the earlier prototype in the repository root (`src/trial.py`), which is kept unchanged.

## What was done

1. **Markov chain basics** on a two-state rock–paper–scissors chain: transition matrix, evolution of the distribution $\mu_{n+1} = \mu_n W$ (law of total probability), stationary distribution $\pi = (9/17, 8/17)$, and absorbing chains with the fundamental matrix $N = (I - Q)^{-1}$.
2. **A coin game (gambler's ruin)** written in two ways:
   - *Model 1* — the chain is the coin only, $\{H, T\}$; A's money and the stopping time are functions of the path.
   - *Model 2* — A's money is part of the state, $(\{H,T\} \times \{1,\dots,19\}) \cup \{\varnothing_0, \varnothing_{20}\}$; the end of the game is absorption, and $N = (I-Q)^{-1}$ gives the answers.
3. **Recursion (first-step analysis).** Expectations under Model 1 can be found directly by conditioning on the first step:
   $t_x = 1 + \tfrac12 t_{x-1} + \tfrac12 t_{x+1}$, giving $t_x = x(\ell - x)$ and $P(\text{A wins}) = x/\ell$.
   Collecting these equations over all states gives $(I - Q)\,t = \mathbf{1}$, so the recursion and Model 2's fundamental matrix are the same calculation; the recursion just avoids building the matrix.
   The quantity we condition on (the money; in baseball, the bases and outs) is the Markov state.
4. **Baseball half-inning** with one average batter: state $(b, o)$ with $b \in \{0,1\}^3$, $o \in \{0,1,2\}$ (24 transient states, absorbed at 3 outs). Expected runs solve $v_x = r_x + \sum_e p(e)\, v_{\phi(x,e)}$.
5. **Nine innings.** With one average batter the innings are independent copies of the same half-inning, so expected runs per game are $9\,v_{(\varnothing,0)}$. Checked by simulation.

## Results

Outcome probabilities are **practice values, not estimated from data**:
OUT 0.680, BB 0.090, 1B 0.150, 2B 0.045, 3B 0.004, HR 0.031.

| Quantity | Simulation | Exact (recursion / theory) |
|---|---:|---:|
| Coin game, Model 1: $E[T_A]$ (100,000 games) | 99.89 (s.e. 0.26) | 100 (recursion) |
| Coin game, Model 1: $P(\text{A wins})$ | 0.5013 (s.e. 0.0016) | 0.5 (recursion) |
| Coin game, Model 2 via $N = (I-Q)^{-1}$ | — | $E[T_A] = 100$, $P(\text{A wins}) = 0.5$; equal to $a(20-a)$ and $a/20$ for every starting amount $a$ |
| Runs per half-inning (100,000 half-innings) | 0.39715 (s.e. 0.0030) | 0.39908 |
| Plate appearances per half-inning | 4.411 | $3/q$ = 4.412 |
| Runs per game (20,000 games) | 3.604 | $9v$ = 3.592 |
| Plate appearances per game | 39.73 | $27/q$ = 39.71 |
| P(scoreless game) | 0.1185 | 0.1181 |

All simulated values are within about two standard errors of the exact values. This checks that the recursion is set up and solved correctly **for the model**; it does not validate the model against real baseball. The simplified advancement rules give fewer runs than real MLB teams score.

Run expectancy matrix (expected runs to the end of the half-inning):

| Bases | 0 outs | 1 out | 2 outs |
|---|---:|---:|---:|
| empty | 0.399 | 0.218 | 0.086 |
| 3rd | 0.984 | 0.661 | 0.339 |
| 2nd | 0.792 | 0.485 | 0.219 |
| 2nd & 3rd | 1.393 | 0.939 | 0.477 |
| 1st | 0.700 | 0.407 | 0.170 |
| 1st & 3rd | 1.300 | 0.861 | 0.429 |
| 1st & 2nd | 1.159 | 0.722 | 0.327 |
| loaded | 1.844 | 1.260 | 0.647 |

## Files

| File | Content |
|---|---|
| `src/coin_model1.py` | Coin game, Model 1: simulation of $E[T_A]$ and $P(\text{A wins})$, exact values by recursion, and checks against $x(\ell-x)$, $x/\ell$ |
| `src/coin_model2.py` | Coin game, Model 2: 40-state absorbing chain, $N = (I-Q)^{-1}$, exact $E[T_A]$ and $P(\text{A wins})$, and a check against the recursion solutions |
| `src/simple_baseball_game.py` | Half-inning model: transition rule, recursion for expected runs, half-inning and nine-inning simulation |
| `docs/notes_1_markov_coin_baseball.pdf` | Notes: theory, derivations and results (LaTeX source in the `.tex` file alongside) |

## Run

Requires Python 3 with NumPy.

```bash
python -m pip install -r requirements.txt
python src/coin_model1.py
python src/coin_model2.py
python src/simple_baseball_game.py   # a few seconds
```

Random seeds are fixed (`seed=1`), so the numbers above are reproducible.

## Model assumptions (baseball)

- One "average batter": every plate appearance has the same outcome probabilities, independent of the past and of the base–out state.
- Outcomes: OUT, BB, 1B, 2B, 3B, HR. Singles, doubles and triples advance every runner exactly 1, 2 and 3 bases; walks advance forced runners only; outs cause no advancement; no run scores on the third out.
- Not modelled: double plays, sacrifice flies, errors, stolen bases, hit by pitch.

## Next steps

- Nine different batters: add the lineup slot to the state, $(b, o, k)$, 216 states.
- Estimate outcome probabilities from Retrosheet data (2025 TOR).
- Two-team match simulation using the run distribution.
- Richer advancement rules, sacrifice flies and double plays.

## Development and AI use

I worked through the mathematics by hand (Markov chain basics, the coin game in Models 1 and 2, the recursions and their solutions, and the half-inning model) and wrote the simulation in `coin_model1.py` and the main structure of `simple_baseball_game.py` (PARTS 1–8) step by step, with AI assistance (Claude) for explanations, code templates and debugging hints.
The following were written by AI from the mathematics I set out, and then reviewed and run by me:
- the recursion and check sections of `coin_model1.py` (parts (2) and (3));
- `coin_model2.py` beyond the state space in Step 1;
- in `simple_baseball_game.py`: the convergence stop in PART 6, the extra checks in PART 5, and the standard error and z-statistic lines in PARTS 7 and 8.

AI also helped with code comments, this README and the typesetting of the notes. AI use follows the department's guidance.
