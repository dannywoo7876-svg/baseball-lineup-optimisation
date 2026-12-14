import numpy as np 

# Model 1: State space = {H, T}
# p_init(H) = p_init(T) = 0.5   (A's starting money A_0 = 10 is set outside the state)
# Size of W: 2 x 2 
# W_xy = 0.5 for all x, y
# A_n = A_0 + sum_{m=1}^{n} (delta_{X_m,H} - delta_{X_m,T})    (computed from the path)
# T_A = min{n >= 0 : A_n not in {1, ..., 19}}                  (computed from the path)
# P(x_0, ...x_m) = p_init(x_0) * W_{x_0, x_1} * ... * W_{x_{m-1}, x_m} = (0.5)^{m+1}

# P(A wins) = P(A_T_A = 20) = sum of path probabilities over all paths that reach 20 first.
#   There are infinitely many such paths, so we
#   (1) estimate E[T_A] and P(A wins) by simulation, and
#   (2) find the exact values by recursion (first-step analysis).


# ---------------------------------------------------------------------
# (1) Simulation
# ---------------------------------------------------------------------
rng = np.random.default_rng(seed = 1) # random number generator

def play_one_game():
    A_money = 10
    n=0
    while 1 <= A_money <= 19:
        X ="H" if rng.random() < 0.5 else "T" # one toss, W_xy is 0.5 for all x, y
        A_money += (X == "H") - (X == "T") # A's money increases by 1 if heads, decreases by 1 if tails
        n += 1
    return n, A_money == 20 # return number of tosses and whether A wins


games = 100_000
results = [play_one_game() for _ in range(games)]
lengths = np.array([r[0] for r in results])
wins = np.array([r[1] for r in results])

ET_se = lengths.std(ddof=1) / np.sqrt(games)   # standard error of the average
PA_se = wins.std(ddof=1) / np.sqrt(games)

print("Model 1: E[T_A]    ~", round(lengths.mean(), 2), "  standard error", round(ET_se, 2))
print("Model 1: P(A wins) ~", round(wins.mean(), 4), "  standard error", round(PA_se, 4))


# ---------------------------------------------------------------------
# (2) Recursion (first-step analysis)
#   Condition on the first toss: A then has x+1 or x-1, and the rest of the game
#   is a new game from that amount (the tosses are independent and identical).
#     t_x = 1 + 1/2 t_{x-1} + 1/2 t_{x+1},   t_0 = t_20 = 0     (expected number of tosses)
#     h_x =     1/2 h_{x-1} + 1/2 h_{x+1},   h_0 = 0, h_20 = 1  (probability that A wins)
#   Solved by applying the recursion again and again (like PART 6 of the baseball code).
# ---------------------------------------------------------------------
t = np.zeros(21)       # t[0], ..., t[20]; t[0] = t[20] = 0 stay fixed
h = np.zeros(21)       # h[0] = 0 stays fixed
h[20] = 1              # A already has all the money

for sweep in range(5000):                      # about 2,300 sweeps are needed
    new_t, new_h = t.copy(), h.copy()
    for x in range(1, 20):                     # money 1, ..., 19
        new_t[x] = 1 + 0.5 * t[x - 1] + 0.5 * t[x + 1]
        new_h[x] = 0.5 * h[x - 1] + 0.5 * h[x + 1]
    t, h = new_t, new_h

print("Recursion: E[T_A]    =", round(t[10], 4))   # expect 100
print("Recursion: P(A wins) =", round(h[10], 4))   # expect 0.5


# ---------------------------------------------------------------------
# (3) Checks
#   Recursion vs the closed form t_x = x(20 - x), h_x = x / 20, for every x.
#   Simulation vs exact value: z = (simulation - exact) / standard error;
#   |z| < 1.96 means no evidence of a difference at the 5% level.
# ---------------------------------------------------------------------
x = np.arange(21)
print("Recursion = formula for every x:", np.allclose(t, x * (20 - x)), np.allclose(h, x / 20))
print("z for E[T_A]:   ", round((lengths.mean() - t[10]) / ET_se, 2))
print("z for P(A wins):", round((wins.mean() - h[10]) / PA_se, 2))
