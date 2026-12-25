# set-cover-blitz

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/Ahs10086/set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/Ahs10086/set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact minimum set cover in Python (standard library only), built for least CPU time. Each instance gives a universe of U elements (1 to 40) and M subsets (1 to 64); the program prints the fewest subsets covering the whole universe, or -1 when some element is in no subset.

The solver represents subsets as bitmasks, removes duplicate and dominated subsets, renumbers elements rarest-first, and combines a greedy upper bound with lower bounds from the largest subset sizes and from element packings. It then runs iterative-deepening depth-first search from the lower bound upward, branching on the rarest uncovered element, pruning with two greedy packing bounds and a required-gain filter, and memoising failed states.

## Run it

On the make.fun graders the program reads the single file in `/input` and writes `/output/<id>.out`. Locally it falls back to standard input and output:

```sh
python3 main.py < sample.txt
```

Input: line 1 is T, then each instance is a line `U M` followed by M lines, each starting with k followed by k element indices. Output is one integer per instance.

---
<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
