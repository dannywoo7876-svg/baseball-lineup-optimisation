"""Illustrative Markov reward model; not a globally optimal or validated MLB model.
Run: python trial.py   (requires numpy). Outputs are written beside this script.
"""
from pathlib import Path
import csv
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
IDS = ['bichb001','guerv002','varsd001','sprig001','kirka001',
       'barga001','cleme002','luken001','stram002']
EVENTS = ['OUT', 'BB', '1B', '2B', '3B', 'HR']

def advance(mask, event):
    """Bases use bits 1,2,4. Return (new bases, runs); outs handled separately."""
    if event == 'OUT':
        return mask, 0
    if event == 'BB':
        new = mask
        for bit in (1, 2, 4):
            if not mask & bit:
                return new | bit, 0
        return 7, 1
    steps = {'1B':1, '2B':2, '3B':3, 'HR':4}[event]
    runs = 0
    new = 0
    for base in range(3):
        if mask & (1 << base):
            dest = base + steps
            if dest >= 3:
                runs += 1
            else:
                new |= 1 << dest
    if steps == 4:
        runs += 1
    else:
        new |= 1 << (steps - 1)
    return new, runs

def evaluate(probs, orders, tolerance=1e-10):
    """Propagate probability mass by PA, not Monte Carlo.
    State is (total outs, bases, next lineup slot); slot = PA index modulo 9.
    Absorb at 27 outs. Clear bases at each third out, preserving batter order.
    Residual expected-run upper bound <= surviving mass * 27/min(P(out)) * 4.
    """
    orders = np.asarray(orders)
    n = len(orders)
    mass = np.zeros((n, 27, 8))
    mass[:, 0, 0] = 1
    expected = np.zeros(n)
    absorbed = np.zeros(n)
    min_out = probs[:, 0].min()
    assert min_out > 0
    for t in range(1000):
        nxt = np.zeros_like(mass)
        p = probs[orders[:, t % 9]]
        for e, event in enumerate(EVENTS):
            for mask in range(8):
                weight = mass[:, :, mask] * p[:, e, None]
                if event == 'OUT':
                    absorbed += weight[:, 26]
                    for outs in range(26):
                        dest = 0 if (outs + 1) % 3 == 0 else mask
                        nxt[:, outs + 1, dest] += weight[:, outs]
                else:
                    dest, reward = advance(mask, event)
                    nxt[:, :, dest] += weight
                    expected += reward * weight.sum(axis=1)
        mass = nxt
        remaining = mass.sum(axis=(1, 2))
        assert np.allclose(remaining + absorbed, 1, atol=1e-10)
        bound = remaining * 108 / min_out
        if bound.max() < tolerance:
            return expected, bound, t + 1
    raise RuntimeError('Did not converge')

def checks():
    assert advance(7, 'HR') == (0, 4)
    assert advance(2, 'BB') == (3, 0)
    assert advance(3, 'BB') == (7, 0)
    assert advance(7, 'BB') == (7, 1)
    assert advance(5, '1B') == (3, 1)
    all_out = np.tile([1.,0,0,0,0,0], (9,1))
    values, _, steps = evaluate(all_out, [range(9)])
    assert values[0] == 0 and steps == 27
    # Identical HR/out hitters: expected HR before 27 outs = 27*q/p.
    identical = np.tile([.7,0,0,0,0,.3], (9,1))
    values, _, _ = evaluate(identical, [range(9), list(reversed(range(9)))])
    assert np.allclose(values, 27*.3/.7, atol=1e-9)

def main():
    checks()
    with (ROOT / 'data/TOR_2025_baseline_lineup.csv').open(encoding='utf-8-sig') as f:
        players = sorted(csv.DictReader(f), key=lambda r: int(r['batting_order']))
    assert [int(r['batting_order']) for r in players] == list(range(1, 10))
    assert [r['id'] for r in players] == IDS
    probabilities = []
    for r in players:
        ab, h, bb = (int(r[k]) for k in ('total_ab','hits','walks'))
        counts = [ab-h, bb] + [int(r[k]) for k in ('singles','doubles','triples','home_runs')]
        probabilities.append(np.array(counts)/(ab+bb))
    probs = np.array(probabilities)
    assert np.all(probs >= 0) and np.allclose(probs.sum(axis=1), 1)
    rng = np.random.default_rng(20261001)
    orders = [tuple(range(9))]
    # Include every single pair swap from baseline, then 100 random alternatives.
    for i in range(9):
        for j in range(i+1, 9):
            order = list(range(9)); order[i], order[j] = order[j], order[i]
            orders.append(tuple(order))
    while len(orders) < 137:
        candidate = tuple(rng.permutation(9).tolist())
        if candidate not in orders:
            orders.append(candidate)
    values, bounds, steps = evaluate(probs, orders)
    ranked = sorted(range(len(orders)), key=lambda i: -values[i])
    with (RESULTS/'comparison.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['rank','candidate','expected_runs','difference_from_baseline','lineup'])
        for rank, i in enumerate(ranked, 1):
            writer.writerow([rank,i,values[i],values[i]-values[0], ' / '.join(players[j]['player_name'] for j in orders[i])])
    result = dict(evaluated=len(orders),baseline=float(values[0]),best_tested=float(values[ranked[0]]),
                  improvement=float(values[ranked[0]]-values[0]),
                  best_order=[players[j]['player_name'] for j in orders[ranked[0]]],
                  max_numerical_tail_bound=float(bounds.max()),pa_steps=steps,
                  checks='passed',global_optimum_claim=False)
    (RESULTS/'results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    main()
