import numpy as np

# =====================================================================
# Coin game, Model 2: state = (last coin, A's money)
#   A and B start with £10 each. Heads: B pays A £1. Tails: A pays B £1.
#   The game ends when one player has all £20.
#
#   Here A's money is part of the state, so the end of the game is
#   absorption, and we can use the absorbing-chain tools:
#       W = [[Q, R], [0, I]],   N = (I - Q)^(-1),   t = N 1,   h = N R
# =====================================================================


# ---------------------------------------------------------------------
# STEP 1. State space: ({H, T} x {1, 2, ..., 19}) U {end0, end20}
#   (c, a): last coin c, A's money a.  end0 = A broke, end20 = B broke.
#   38 transient states + 2 absorbing states = 40 states.
#   Transient states first, absorbing last, so W is already in canonical form.
# ---------------------------------------------------------------------
transient = [(c, a) for a in range(1, 20) for c in ['H', 'T']]
absorbing = ["end0", "end20"]
states = transient + absorbing
index = {s: i for i, s in enumerate(states)} # state -> row / column number

print(len(states))   # expect 40


# ---------------------------------------------------------------------
# STEP 2. Transition matrix W (40 x 40)
#   From (c, a): heads -> (H, a+1), tails -> (T, a-1), each with probability 1/2.
#   If a+1 = 20 the chain goes to end20; if a-1 = 0 it goes to end0.
#   Absorbing states stay where they are with probability 1.
#   W[index[x], index[y]] is W_xy.
# ---------------------------------------------------------------------
W = np.zeros((40, 40))

for (c, a) in transient:
    i = index[(c, a)]                                  # row of the current state
    up   = "end20" if a + 1 == 20 else ("H", a + 1)    # heads: A gains 1
    down = "end0"  if a - 1 == 0  else ("T", a - 1)    # tails: A loses 1
    W[i, index[up]]   = 0.5
    W[i, index[down]] = 0.5

for s in absorbing:
    W[index[s], index[s]] = 1.0                        # game over stays over

print(np.allclose(W.sum(axis=1), 1))                   # every row sums to 1: expect True
print(W[index[("H", 1)], index["end0"]])               # £1, tails -> A broke: expect 0.5
print(W[index[("T", 10)], index[("H", 11)]])           # expect 0.5
print(W[index[("H", 10)], index[("H", 9)]])            # impossible move: expect 0.0


# ---------------------------------------------------------------------
# STEP 3. Path probability: p_init(x0) W_{x0 x1} ... W_{x_{m-1} x_m}
#   Same formula as Model 1, but W now encodes the rules of the game,
#   so a path that breaks the rules has probability 0.
# ---------------------------------------------------------------------
def p_init(x):
    return 0.5 if x in [("H", 10), ("T", 10)] else 0.0

def path_probability(path):
    prob = p_init(path[0])
    for x, y in zip(path[:-1], path[1:]):
        prob *= W[index[x], index[y]]
    return prob

print(path_probability([("H", 10), ("H", 11), ("T", 10)]))   # expect 0.125
print(path_probability([("H", 10), ("H", 9)]))               # expect 0.0


# ---------------------------------------------------------------------
# STEP 4. Canonical form  W = [[Q, R], [0, I]]
#   Q (38 x 38): transient -> transient
#   R (38 x 2):  transient -> absorbing   (column 0: end0, column 1: end20)
# ---------------------------------------------------------------------
k = len(transient)          # 38
Q = W[:k, :k]
R = W[:k, k:]

print(Q.shape, R.shape)     # expect (38, 38) (38, 2)


# ---------------------------------------------------------------------
# STEP 5. Fundamental matrix  N = (I - Q)^(-1)
#   N[i, j] = expected number of visits to transient state j before
#   absorption, starting from transient state i.
# ---------------------------------------------------------------------
N = np.linalg.inv(np.eye(k) - Q)


# ---------------------------------------------------------------------
# STEP 6. Expected length and probability that A wins, from every state
#   t = N 1:          each visit to a transient state is one round
#   h = N R[:, end20]: probability of ending in end20 (B broke, A wins)
# ---------------------------------------------------------------------
t = N @ np.ones(k)
h = N @ R[:, 1]


# ---------------------------------------------------------------------
# STEP 7. Start from p_init: (H, 10) and (T, 10) with probability 1/2 each
# ---------------------------------------------------------------------
start = np.zeros(k)
start[index[("H", 10)]] = 0.5
start[index[("T", 10)]] = 0.5

print("Model 2: E[T_A]    =", round(start @ t, 4))   # expect 100
print("Model 2: P(A wins) =", round(start @ h, 4))   # expect 0.5


# ---------------------------------------------------------------------
# STEP 8. Check against the recursion solutions for every starting amount
#   t_a = a(20 - a),  h_a = a / 20   (the last coin c does not matter)
# ---------------------------------------------------------------------
for c in ["H", "T"]:
    rows = [index[(c, a)] for a in range(1, 20)]
    print(c, np.allclose(t[rows], [a * (20 - a) for a in range(1, 20)]),
             np.allclose(h[rows], [a / 20 for a in range(1, 20)]))   # expect True True
