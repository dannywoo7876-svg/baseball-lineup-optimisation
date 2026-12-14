# =====================================================================
# Half-inning Markov chain (Model 1) — one average batter
#   State x = (b, o):  b = (b1, b2, b3) runners on 1st/2nd/3rd (1 = occupied)
#                      o = number of outs (0, 1, 2); o = 3 ends the inning
# =====================================================================

from itertools import product   # product((0,1), repeat=3) gives {0,1}^3
import numpy as np               # random numbers and arrays (PART 7, 8)


# ---------------------------------------------------------------------
# PART 1. Outcome probabilities p(e)
#   e in {OUT, BB, 1B, 2B, 3B, HR}; the probabilities must sum to 1.
#   Practice numbers for now; later replaced by TOR 2025 data.
# ---------------------------------------------------------------------
p = {"OUT": 0.680, "BB": 0.090, "1B": 0.150, "2B": 0.045, "3B": 0.004, "HR": 0.031}
print(sum(p.values()))   # expect 1.0 (or 0.9999999999999999, which is fine)


# ---------------------------------------------------------------------
# PART 2. Transition rule phi(b, o, e) = (b', o', runs)
#   Given the current state (b, o) and the outcome e, returns
#   the new bases b', the new outs o', and the runs scored in this PA.
#   This rule is fixed (not random); the randomness is only in e.
#
#   Check rule (conservation): runs = (|b| + 1) - |b'| - (o' - o),
#   where |b| = sum(b) = number of runners.
# ---------------------------------------------------------------------
def phi(b, o, e):
    b1, b2, b3 = b                       # unpack runners on 1st, 2nd, 3rd

    if e == "OUT":                       # runners stay, one more out, no run
        return b, o + 1, 0

    if e == "BB":                        # walk: runners move only if forced
        new_b = (1,                      # batter always goes to 1st
                 max(b1, b2),            # 2nd: was there, OR pushed from 1st
                 max(b1 * b2, b3))       # 3rd: was there, OR pushed from 2nd
                                         #      (needs 1st AND 2nd occupied)
        runs = (sum(b) + 1) - sum(new_b) # conservation: who did not stay, scored
        return new_b, o, runs

    if e == "1B":                        # every runner +1 base, batter to 1st
        return (1, b1, b2), o, b3        # runner on 3rd scores

    if e == "2B":                        # every runner +2 bases, batter to 2nd
        return (0, 1, b1), o, b2 + b3    # runners on 2nd and 3rd score

    if e == "3B":                        # every runner scores, batter to 3rd
        return (0, 0, 1), o, sum(b)

    if e == "HR":                        # everyone scores, including the batter
        return (0, 0, 0), o, sum(b) + 1


# ---------------------------------------------------------------------
# PART 3. Tests for phi (worked by hand)
#   Each line should print the expected tuple.
#   Note (d): o' = 3 means the inning is over (absorbing state).
# ---------------------------------------------------------------------
print(phi((1, 0, 1), 1, "1B"))   # (a) expect ((1, 1, 0), 1, 1)
print(phi((1, 1, 1), 2, "BB"))   # (b) expect ((1, 1, 1), 2, 1)
print(phi((0, 1, 0), 0, "2B"))   # (c) expect ((0, 1, 0), 0, 1)
print(phi((1, 0, 0), 2, "OUT"))  # (d) expect ((1, 0, 0), 3, 0)
print(phi((1, 1, 0), 0, "BB"))   # (e) expect ((1, 1, 1), 0, 0)


# ---------------------------------------------------------------------
# PART 4. State space: the 24 transient states (b, o)
#   b in {0,1}^3 (8 base situations) and o in {0, 1, 2}  ->  8 x 3 = 24.
#   Order: 8 states with 0 outs, then 8 with 1 out, then 8 with 2 outs.
#   The absorbing state (3 outs) is not in this list.
# ---------------------------------------------------------------------
print(list(product((0, 1), repeat=3)))   # the 8 base situations

states = [(b, o) for o in range(3)                   # outer loop: outs 0, 1, 2
                 for b in product((0, 1), repeat=3)] # inner loop: 8 base situations
print(len(states))      # expect 24
print(states[:10])      # first 10: all 8 with 0 outs, then 2 with 1 out

# ---------------------------------------------------------------------
# PART 5. Expected runs in this plate appearance: r_x = sum_e p(e) runs(x, e)
# ---------------------------------------------------------------------
def r(b, o):
    total = 0 
    for e in p:   # e goes over "OUT", "BB", "1B", ...
        runs = phi(b, o, e)[2] # phi returns (b', o', runs); we only need the runs
        total += p[e] * runs
    return total 

print(r((1, 1, 1), 2))   # bases loaded, 2 outs: expect 0.466
print(r((1, 0, 1), 1))   # 1st and 3rd, 1 out:   expect 0.296
print(r((0, 0, 0), 0))   # bases empty: only a HR scores, expect 0.031
print(r((1, 1, 1), 0) == r((1, 1, 1), 2))   # r does not depend on outs: expect True

# ---------------------------------------------------------------------
# PART 6. Expected runs until the end of the inning:
#         v_x = r_x + sum_e p(e) v_{phi(x,e)},   v = 0 at 3 outs
#         Solved by applying the recursion again and again until nothing changes.
# ---------------------------------------------------------------------
v = {x: 0.0 for x in states}            # start: v_x = 0 for all 24 states

for sweep in range(1000):
    new_v = {}
    for (b, o) in states:
        total = r(b, o)                 # this PA: r_x
        for e in p:
            nb, no, _ = phi(b, o, e)    # next state after outcome e (runs already in r)
            if no == 3:
                v_next = 0              # inning over: v = 0 at 3 outs
            else:
                v_next = v[(nb, no)]
            total += p[e] * v_next          # p(e) times v_next
        new_v[(b, o)] = total
    change = max(abs(new_v[x] - v[x]) for x in states)
    v = new_v
    if change < 1e-12:                  # stop when nothing changes
        break

print("converged after", sweep + 1, "sweeps")   # about 31

print(v[((0, 0, 0), 0)])   # expected runs in a half-inning
print(v[((1, 1, 1), 0)])   # bases loaded, 0 outs
print(v[((1, 1, 1), 2)])   # bases loaded, 2 outs

# ---------------------------------------------------------------------
# PART 7. Simulation: play many half-innings and average
# ---------------------------------------------------------------------

rng = np.random.default_rng(seed=1)
outcomes = list(p.keys())        # ["OUT", "BB", "1B", "2B", "3B", "HR"]
probs = list(p.values())         # [0.680, 0.090, ...]

def play_half_inning():
    b, o = (0, 0, 0), 0              # start: bases empty, 0 outs
    total_runs = 0
    pa = 0                       # number of plate appearances
    while o < 3:                   # keep going until 3 outs
        e = rng.choice(outcomes, p=probs)   # one plate appearance
        b, o, runs = phi(b, o, e)                    # update with phi
        total_runs += runs
        pa += 1
    return total_runs, pa

N = 100_000
results = [play_half_inning() for _ in range(N)]
runs_arr = np.array([res[0] for res in results])
pa_arr = np.array([res[1] for res in results])

print("Simulated runs per half-inning:", runs_arr.mean())
se = runs_arr.std(ddof=1) / np.sqrt(N)             # standard error of the average
print("  standard error:", se)
print("Recursion:", v[((0, 0, 0), 0)])
print("z:", (runs_arr.mean() - v[((0, 0, 0), 0)]) / se)   # |z| < 1.96: no evidence of a difference
print("Simulated PA per half-inning:", pa_arr.mean(), "  theory 3/q =", 3 / p["OUT"])

# PART 7 does not compute anything new: it checks the recursion's answer
# v at (bases empty, 0 outs) ~ 0.399 and the inning length 3/q ~ 4.41
# by simulating many half-innings.
#
# Result (seed 1): simulated mean 0.397 (standard error 0.003) vs recursion 0.399,
# z ~ -0.65, so at the 5% level there is no evidence of a difference between the two methods.
# This confirms that the recursion is set up and solved correctly for the model;
# it does not show that the model matches real baseball, which needs a separate
# comparison with real data.

# ---------------------------------------------------------------------
# PART 8. Nine-inning game (one average batter)
#   With one average batter the 9 innings are independent copies of the same
#   half-inning, so E[runs per game] = 9 v and E[PA per game] = 27 / q.
#   Note: PART 8 continues the same random-number stream as PART 7,
#   so changing PART 7 slightly changes the numbers here.
# ---------------------------------------------------------------------
def play_game():
    game_runs = 0
    game_pa = 0
    for inning in range(9):            # how many innings?
        runs, pa = play_half_inning()       # play one half-inning
        game_runs += runs
        game_pa += pa
    return game_runs, game_pa

G = 20_000                               # games (about 9x slower per game)
games = [play_game() for _ in range(G)]
game_runs = np.array([g[0] for g in games])
game_pa = np.array([g[1] for g in games])

print("Simulated runs per game:", game_runs.mean(), "  theory 9 v =", 9 * v[((0, 0, 0), 0)])
se_game = game_runs.std(ddof=1) / np.sqrt(G)
print("  standard error:", se_game)
print("z:", (game_runs.mean() - 9 * v[((0, 0, 0), 0)]) / se_game)
print("Simulated PA per game:", game_pa.mean(), "  theory 27/q =", 27 / p["OUT"])

# distribution of runs per game
for k in range(11):
    print(k, "runs:", np.mean(game_runs == k))
print("more than 10 runs:", np.mean(game_runs > 10))   # about 0.024
