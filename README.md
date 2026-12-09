# Maze Blitz Solver

[![make.fun · 64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/airdropmenn-max/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/airdropmenn-max/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast, exact shortest-path solver for batches of grid mazes, written for
the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty on make.fun. Python 3.13, standard library only.

## What it does

`main.py` reads one batch file `<id>.in` from `MAKEFUN_INPUT_DIR` (or
`/input` when unset) and writes one answer line per maze to `<id>.out` in
`MAKEFUN_OUTPUT_DIR` (or `/output`). Each answer is the fewest
4-directional steps from `S` to `E`, or `-1` when `E` cannot be reached.
Standard input and output are never used.

## How it is fast

Each maze is solved on a flat grid padded with a wall border, so neighbours
never need a bounds check, and cells are integer indices instead of
coordinate pairs. Two stages:

1. **Bounded probe from `E`** (large mazes only, at least 4000 padded
   cells): a breadth-first search from the exit, capped at 128 visited
   cells, with its own visited array so the grid stays untouched. It
   settles the maze outright when the exit sits in a small walled pocket
   (the pocket is fully explored: unreachable) or when the start is close
   (the probe itself finds the shortest distance). When the cap runs out,
   the probe has cost almost nothing and the full search runs on the
   pristine grid.
2. **Plain breadth-first search from `S`**, layer by layer over a frontier
   list, with visited cells folded back into the grid as walls. The exit
   test runs once per layer instead of once per neighbour.

The input is parsed as bytes with a single translation table
(`.`/`S`/`E` to open, `#` to wall).

## Local results (Python 3.13 on this machine)

Public examples, end to end including interpreter start (minimum of 5 runs):

| Case | Time | Output |
| --- | --- | --- |
| ex1-brief | 0.0203 s | byte-identical to reference |
| ex2-edges | 0.0207 s | byte-identical to reference |
| p1-practice (40 mazes, 212,393 cells) | 0.0456 s | byte-identical to reference |

`grade-local`: 3/3 cases, 100 points. Every answer was also verified
against an independent oracle (plain tuple/dict BFS) on a stress pack
mimicking the twelve hidden tests — open grids, rooms, caves, dense
random walls, serpentine/spiral corridors, perfect and braided mazes,
unreachable pockets, and a 64-maze batch near the 250,000-cell cap — all
correct.

## Run it

```sh
MAKEFUN_INPUT_DIR=/path/to/in MAKEFUN_OUTPUT_DIR=/path/to/out python3.13 main.py
```

## License

MIT — see [LICENSE](LICENSE).
