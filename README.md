# 0/1 Knapsack Blitz solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/haoyuli0321/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/haoyuli0321/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Our team's exact solver for batches of 0/1 knapsack cases, written for
speed under a strict per-test time cap.

## Interface

`main.py` (Python 3.13, standard library only) runs once per test with
no arguments: it reads the batch from the single file in `/input`
(`<id>.in`) and writes one answer per case to `/output/<id>.out`.
For local testing it also accepts two arguments, an input path and an
output path.

Input: a first line `T`, then per case a line `N W` followed by `N`
lines of `weight value`. Output: `T` lines, each the maximum total
value of a subset of the case's items whose total weight is at most
`W`.

## How it works

The whole input is parsed as integers in one pass. Per case, items
that cannot be taken (heavier than the capacity, or worth nothing) are
dropped; if everything left fits, the answer is the total value.
Otherwise the case is dispatched to whichever exact method is cheapest
for its shape:

- **DP over capacities** when `n × W` is small, with the inner loop as
  a single list comprehension per item and the reachable width tracked
  so early items do less work. When many items share a small capacity,
  only the best `W // w` items of each weight `w` are kept, since no
  feasible subset can take more.
- **DP over values** when `n × total value` is small, tracking the
  minimum weight for each attainable value.
- **Meet in the middle** when the item count is small: enumerate both
  halves, prune dominated pairs, and combine with binary search.
- A **Pareto-frontier DP** as an exact fallback for any other shape.

Every method is exact; the dispatch only chooses the fastest one for
the case at hand.
