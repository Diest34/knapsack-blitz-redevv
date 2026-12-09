# knapsack-blitz-redevv

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Diest34/knapsack-blitz-redevv/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Diest34/knapsack-blitz-redevv/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 standard library, no network. It reads a batch of cases from `/input/<id>.in` and writes one optimal value per case to `/output/<id>.out`, picking the fastest exact method per case: a Pareto-frontier DP (with a work budget and an exact DP / meet-in-the-middle fallback), DP over capacity, DP over value, or meet-in-the-middle, plus an exact per-weight pruning step.

## Run it

```sh
python3 main.py
```

The program reads the single file in `/input` and writes the answers to `/output/<id>.out`. For a local run, point it elsewhere:

```sh
MAKEFUN_INPUT_DIR=./input MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

## Test it

```sh
python3 test_main.py
```

The suite checks the public examples from the bounty kit, hand-made edge cases, brute-force differential tests on small random cases, and differential tests against independent textbook implementations on the hidden-test shapes (20,000 items with tiny capacity, 150 items with capacity 8,000, 500 low-value items, meet-in-the-middle cases, 1,500 small cases, 3 × 15,000 all-fit cases).

---

<sub>Entered on [make.fun](https://make.fun/?ref=y12bs3e6&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
