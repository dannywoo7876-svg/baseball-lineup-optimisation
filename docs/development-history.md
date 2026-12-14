# TOR 2025 Markov trial — 1 October 2026

Assistant-written and executed prototype. The student previously ran guided SQL queries; this Python code is not yet independently implemented or reviewed by the student.

## Input and scope
Reads ../TOR_2025_regular_batting.csv, the earlier assistant-generated Python aggregate. Its selected nine players' counts match the SQL results pasted by the student. Does not read the user's saved SQL export, whose path has not been supplied.

Fixed nine starters from SEA202505100, TOR, 10 May 2025. Full-season TOR regular-season statistics are used retrospectively, not as an as-of-May forecast. Nine complete offensive innings, no substitutions, opponents, walk-offs or extras. No comparison with actual final scores.

## Provisional six-event model
Denominator D = AB + BB. P(OUT)=(AB-H)/D; P(BB)=BB/D; singles, doubles, triples and HR counts divided by D. This conditions on a reduced event universe: excludes HBP, SF, SH and interference. AB non-hits, including reaching on error, are treated as one out. No double plays, steals or advancement on outs. Intentional walks remain included as recorded in BB. These assumptions require supervisor discussion and sensitivity analysis.

Single advances each runner exactly one base; double two; triple three; home run clears bases and scores batter. Walk advances only forced runners. Outs leave runners in place until third out clears bases. Next batter carries over between innings. Each player's probabilities are fixed across situations and lineup positions; plate-appearance events are sampled independently conditional on player in the conceptual model.

## Calculation
Markov reward process with state (cumulative outs 0..26, occupied-base mask 0..7, next batter 0..8), absorption at 27 outs. Expected runs sum probability-weighted transition rewards. Deterministic probability propagation, not Monte Carlo. All paths at PA index t share next batter t modulo 9, permitting compressed storage. Negligible tail truncated with rigorous conservative future-run bound: surviving probability * 27/minimum out probability * 4. This bounds numerical truncation only, not parameter or model uncertainty.

Search: baseline + 36 single pair swaps + 100 unique random permutations (seed 20261001), total 137 of 362880. Best tested is not a global optimum. No local-convergence or exhaustive-search claim.

## Results
Baseline: 4.279879614 expected runs. Best tested: 4.306658331. Difference: 0.026778716 runs per nine offensive innings. Best tested swaps Springer and Varsho into positions 3 and 4 respectively. This modest difference is model-dependent; no statistical significance or actual MLB improvement claimed.

## Verification
Probability rows sum to one; mass including absorbed states conserved; all-out team finishes after exactly 27 PA with zero runs; walk forcing and grand slam transitions checked; identical HR/out hitters are order invariant and match analytic expectation 27*q/p. Tail bound < 4.71e-11 runs, 90 PA propagation steps. No independent Monte Carlo validation or empirical calibration performed.

## Reproduce
Requires Python and NumPy. Keep script in this directory with parent input file intact. Run `python trial.py`. Outputs comparison.csv and results.json are regenerated.

Conceptual reading: Sokol, An Intuitive Markov Chain Lesson From Baseball (2004), author materials https://www2.isye.gatech.edu/~jsokol/markovball/ . This is a new illustrative implementation, not a verified reproduction of the author's transition rules.

Next: student reviews one-PA transition function; discusses HBP and other assumptions; validates with independent simulation; tests alternative advancement rules before interpreting order differences. Do not claim independent Python implementation on CV until the student can explain and reproduce it.


## Prototype README (archived December 2026)

The text below was the repository README for the October prototype.

### Initial results

| Measure | Result |
|---|---:|
| Orders evaluated | 137 |
| Historical baseline expected runs | 4.27988 |
| Best tested expected runs | 4.30666 |
| Modelled increase | 0.02678 runs (0.626%) |

The best tested order swaps George Springer into third and Daulton Varsho into fourth. Other positions remain unchanged. This is **not a global optimum**: only 137 of 362,880 permutations were evaluated. The difference is model-dependent, not a measured increase in actual game scoring. No significance claim is made.

### Data and SQL workflow

Source: [Retrosheet team CSV downloads](https://www.retrosheet.org/downloads/csvteams.html), team-season `2025TOR`.

1. Start with 5,426 rows in batting.csv (including opponents and postseason).
2. Filter TOR, regular season, stattype=value, dates 20250327–20250928: 2,481 player-game records across 162 games. Records include zero-PA players.
3. Group by player, sum season statistics, and check player-ID uniqueness before joining names from allplayers.csv.
4. Select 10 candidates with at least 250 PA (an exploratory eligibility threshold, not a precision guarantee).
5. Choose the earliest qualifying actual starting lineup: SEA202505100, 10 May 2025. All nine starters meet the threshold.

Season totals use full-season information: this is a retrospective comparison, not a forecast made on 10 May. The raw game metadata was checked separately and all 162 games used a DH.

The included `data/TOR_2025_baseline_lineup.csv` is the user's SQLite export and is the model's direct input. It was independently reconciled against the final SQL query on the source data. Original raw files are not bundled.

### Run

Requires Python with NumPy. From the repository root:

```bash
python -m pip install -r requirements.txt
python src/trial.py
```

Alternatively, open src/trial.py in Spyder and run the file. File paths resolve relative to the repository, regardless of working directory. The script prints a summary and regenerates results/comparison.csv and results/results.json.

To reproduce the SQL export, download and extract 2025TOR from Retrosheet, import batting.csv and allplayers.csv into SQLite as tables batting and allplayers (first row contains column names), run sql/baseline_lineup.sql, and export the result with headers to data/TOR_2025_baseline_lineup.csv. sql/exploration.sql preserves the guided exploratory queries. Confirm player IDs are unique in allplayers before joining.

### Model

State: cumulative outs (0–26), occupied bases, and next batter. Absorb at 27 outs. Clear bases after every third out and carry the batting order across innings. Nine full offensive innings; no substitutions, extra innings or walk-offs.

Events are OUT, BB, single, double, triple and HR. Probabilities use denominator AB+BB; OUT=(AB-H)/(AB+BB). HBP, sacrifices and interference are excluded. Reaching on error is treated as an out. Intentional walks remain included in BB. No steals or double plays. Each player has fixed probabilities across lineup positions and situations.

On singles/doubles/triples, every runner advances exactly one/two/three bases. Walks advance forced runners only. Outs cause no advancement. Home runs score all runners plus the batter.

The algorithm propagates state probabilities and sums expected transition rewards; it is not Monte Carlo simulation. The search includes the baseline, all 36 single pair swaps and 100 unique random permutations with seed 20261001.

Checks cover probability mass conservation, forced walks, grand slams, an all-out team, and an identical HR/out team with known analytic expectation. The remaining numerical tail contributes less than 1e-10 expected runs. This numerical bound does not measure model or parameter uncertainty. No empirical calibration or independent Monte Carlo check has yet been performed.

### Planned work

- Estimate runner-advancement probabilities using league-wide play-by-play data.
- Test sensitivity to simplified event rules, including HBP and double plays.
- Repeat on additional player sets and teams.
- Broaden the order search and quantify parameter uncertainty.
- Independently validate expectations using simulation.

These are planned extensions, not completed results.

### Development and references

Defined the research scope, ran guided SQLite queries and exported the data, and executed the initial Python model in Spyder, reproducing the results. AI assistance was used for SQL guidance, Python implementation and documentation. Independent code review and further development are ongoing.

Conceptual reading: [Joel Sokol, An Intuitive Markov Chain Lesson From Baseball (2004), author materials](https://www2.isye.gatech.edu/~jsokol/markovball/). This implementation is an illustrative model, not a verified reproduction of the author's transition rules. [Retrosheet field definitions](https://www.retrosheet.org/downloads/csvcontents.html).

---

# Foundations — December 2026

The modelling was restarted from first principles, testing the mathematics on simple examples before applying it to baseball. Files are in `foundations/`.

## What was done
- Markov chain basics: transition matrix, evolution of the distribution, stationary distribution, absorbing chains and the fundamental matrix N = (I − Q)^(-1).
- Coin game (gambler's ruin, £10 each), written two ways. Model 1: the chain is the coin only; simulated, and solved exactly by first-step recursion (t_x = x(ℓ − x), h_x = x/ℓ). Model 2: money in the state, 40-state absorbing chain solved with N. The recursion is the rows of (I − Q)t = 1, so both give the same answers (100 and 0.5).
- Half-inning model with one average batter: state (bases, outs), 24 transient states, explicit transition rule, expected runs by recursion (0.399 per half-inning), run expectancy matrix, checked by simulating 100,000 half-innings (z ≈ −0.65) and 20,000 nine-inning games.

## Development
The student worked through the mathematics by hand and wrote the Model 1 simulation and the half-inning code step by step with AI assistance. Parts written by AI from his mathematics (Model 1 recursion and checks, Model 2 beyond the state space, and some checks in the baseball code) are listed in `foundations/README.md`; he reviewed and ran them.

## Limits
Outcome probabilities are practice values; advancement rules are simplified; one average batter makes innings independent. Agreement between recursion and simulation checks the code against the model, not the model against real baseball.

## Next
Nine-batter model with state (bases, outs, lineup slot), outcome probabilities estimated from 2025 TOR data, and a re-derivation of the October prototype.
