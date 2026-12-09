# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wantakimax6/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wantakimax6/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A whole-grid bit-parallel bidirectional BFS maze solver in pure Python 3.13 (standard library only). An entry for [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) on make.fun.

## The task

Read a batch of 2D grid mazes and write one line per maze: the minimum number of 4-directional steps from `S` to `E`, or `-1` if `E` cannot be reached. Line 1 is the integer `T` (1..64); each maze starts with `R C` (2 <= R, C <= 120), then `R` lines of `C` characters (`.` open, `#` wall, `S` start, `E` exit). Every hidden test holds at most 250,000 cells and must finish under 0.75 seconds; the fastest total CPU time wins.

## How it works

`main.py` reads the batch from `/input/<id>.in` and writes the answers to `/output/<id>.out` (the grading contract). When no `/input` file is present it reads stdin and writes stdout instead, so the public sample check works too.

The solver is a **whole-grid bit-parallel bidirectional BFS**:

- The entire maze is a single Python int, one bit per cell, with a permanent wall (guard) bit between rows — rows are joined with `#`, so a horizontal shift can never leak into the next row and no column masks are needed.
- One BFS level is just four shifts, three ORs and two ANDs, whatever the maze size, so the cost of a level does not depend on the frontier size.
- The searches from `S` and `E` simply alternate levels; the first time the new frontier touches the other side's visited set, the answer is exactly `dS + dE` — the shortest path length.
- Parsing is C-speed throughout: one `split()`, one `translate()` + `int(..., 2)` per maze, two `find()` calls for `S` and `E`. No per-cell Python loops on the hot path.
- A wall-free maze short-circuits to the Manhattan distance, and a flat-array deque BFS takes over for very long snake-like paths where bit-parallel BFS would need too many levels.

## Verification

- Public sample: `8` / `-1`.
- All three kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`) byte-identical to the reference outputs, in both file mode and stdin mode.
- 1,966 random fuzz mazes (2x2 to 40x40, wall densities 0–0.9) cross-checked against an independent plain BFS reference — zero mismatches.
- Big-shape checks (120x120 random/dense/open, 120x2, 2x120, true winding-snake 120x120 with a 7,258-step path) all match the reference.
- Timings (local, excluding interpreter start, which the grader nets out): the three dev cases together take ~10.8 ms; a 244,800-cell worst-case batch of 17 random 120x120 mazes takes ~7 ms, and 17 winding-snake 120x120 mazes take ~101 ms — far under the 750 ms cap per test.

## Run it

```sh
python3 main.py < sample.txt
```

## License

MIT. See [LICENSE](LICENSE).
