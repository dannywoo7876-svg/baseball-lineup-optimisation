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
