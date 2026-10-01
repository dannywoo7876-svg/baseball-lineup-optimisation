# Baseball Lineup Optimisation

**BSc research project — early prototype, in progress.**

How does the batting order of a fixed set of nine players affect expected runs over nine offensive innings? This project combines SQLite data preparation with a simplified Python Markov reward model. It compares expected runs, not win probabilities.

## Initial results

| Measure | Result |
|---|---:|
| Orders evaluated | 137 |
| Historical baseline expected runs | 4.27988 |
| Best tested expected runs | 4.30666 |
| Modelled increase | 0.02678 runs (0.626%) |

The best tested order swaps George Springer into third and Daulton Varsho into fourth. Other positions remain unchanged. This is **not a global optimum**: only 137 of 362,880 permutations were evaluated. The difference is model-dependent, not a measured increase in actual game scoring. No significance claim is made.

## Data and SQL workflow

Source: [Retrosheet team CSV downloads](https://www.retrosheet.org/downloads/csvteams.html), team-season `2025TOR`.

1. Start with 5,426 rows in batting.csv (including opponents and postseason).
2. Filter TOR, regular season, stattype=value, dates 20250327–20250928: 2,481 player-game records across 162 games. Records include zero-PA players.
3. Group by player, sum season statistics, and check player-ID uniqueness before joining names from allplayers.csv.
4. Select 10 candidates with at least 250 PA (an exploratory eligibility threshold, not a precision guarantee).
5. Choose the earliest qualifying actual starting lineup: SEA202505100, 10 May 2025. All nine starters meet the threshold.

Season totals use full-season information: this is a retrospective comparison, not a forecast made on 10 May. The raw game metadata was checked separately and all 162 games used a DH.

The included `data/TOR_2025_baseline_lineup.csv` is the user's SQLite export and is the model's direct input. It was independently reconciled against the final SQL query on the source data. Original raw files are not bundled.

## Run

Requires Python with NumPy. From the repository root:

```bash
python -m pip install -r requirements.txt
python src/trial.py
```

Alternatively, open src/trial.py in Spyder and run the file. File paths resolve relative to the repository, regardless of working directory. The script prints a summary and regenerates results/comparison.csv and results/results.json.

To reproduce the SQL export, download and extract 2025TOR from Retrosheet, import batting.csv and allplayers.csv into SQLite as tables batting and allplayers (first row contains column names), run sql/baseline_lineup.sql, and export the result with headers to data/TOR_2025_baseline_lineup.csv. sql/exploration.sql preserves the guided exploratory queries. Confirm player IDs are unique in allplayers before joining.

## Model

State: cumulative outs (0–26), occupied bases, and next batter. Absorb at 27 outs. Clear bases after every third out and carry the batting order across innings. Nine full offensive innings; no substitutions, extra innings or walk-offs.

Events are OUT, BB, single, double, triple and HR. Probabilities use denominator AB+BB; OUT=(AB-H)/(AB+BB). HBP, sacrifices and interference are excluded. Reaching on error is treated as an out. Intentional walks remain included in BB. No steals or double plays. Each player has fixed probabilities across lineup positions and situations.

On singles/doubles/triples, every runner advances exactly one/two/three bases. Walks advance forced runners only. Outs cause no advancement. Home runs score all runners plus the batter.

The algorithm propagates state probabilities and sums expected transition rewards; it is not Monte Carlo simulation. The search includes the baseline, all 36 single pair swaps and 100 unique random permutations with seed 20261001.

Checks cover probability mass conservation, forced walks, grand slams, an all-out team, and an identical HR/out team with known analytic expectation. The remaining numerical tail contributes less than 1e-10 expected runs. This numerical bound does not measure model or parameter uncertainty. No empirical calibration or independent Monte Carlo check has yet been performed.

## Planned work

- Estimate runner-advancement probabilities using league-wide play-by-play data.
- Test sensitivity to simplified event rules, including HBP and double plays.
- Repeat on additional player sets and teams.
- Broaden the order search and quantify parameter uncertainty.
- Independently validate expectations using simulation.

These are planned extensions, not completed results.

## Development and references

Seongbin Woo defined the research scope, ran guided SQLite queries and exported the data, and executed the initial Python model in Spyder, reproducing the results. AI assistance was used for SQL guidance, Python implementation and documentation. Independent code review and further development are ongoing.

Conceptual reading: [Joel Sokol, An Intuitive Markov Chain Lesson From Baseball (2004), author materials](https://www2.isye.gatech.edu/~jsokol/markovball/). This implementation is an illustrative model, not a verified reproduction of the author's transition rules. [Retrosheet field definitions](https://www.retrosheet.org/downloads/csvcontents.html).

## Retrosheet attribution

The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at 20 Sunset Rd., Newark, DE 19711.

[Retrosheet data-use notice](https://www.retrosheet.org/downloads/csvumpires.html). Retrosheet data may be corrected over time; results correspond to the dataset used for this prototype on 1 October 2026.
