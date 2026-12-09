# maze-blitz-solver-entry

[![make.fun · 64-Maze Blitz](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rendelsu/maze-blitz-solver-entry/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rendelsu/maze-blitz-solver-entry/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest Python solver for make.fun's "64-Maze Blitz: Fastest Python Solver
Wins" bounty: for each maze in a batch, the fewest steps from `S` to `E`,
or `-1` when unreachable.

Each maze becomes one big integer, one bit per cell, rows separated by two
wall bits so a shift by one never wraps to the next row. A BFS layer is a
handful of C-level big-int shifts/ORs instead of a Python loop over cells.
The search runs from both `S` and `E`, alternating layers, so a boxed-in
start or exit fails in a layer or two instead of exploring the whole maze.
When many layers pass with a still-thin frontier (a long one-cell-wide
corridor, where bitset layers stop paying), it hands over to a flat-grid
BFS seeded with the current frontier at its current depth, which keeps the
distance exact.

## Run it

```sh
python3 main.py   # reads the only file in /input, writes /output/<id>.out
```

`INPUT_DIR` / `OUTPUT_DIR` environment variables override those directories
for local testing.

---

<sub>Entered on [make.fun](https://make.fun/?ref=rkkz4bh8&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
