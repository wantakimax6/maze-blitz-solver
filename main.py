"""64-Maze Blitz: fastest Python maze solver.

Reads a batch of 2D grid mazes and writes one line per maze: the minimum number of
4-directional steps from 'S' to 'E', or -1 if 'E' cannot be reached.

I/O contract (per the bounty kit RULES.txt): grading runs this program once per test
case with the batch in /input/<id>.in and expects the answers in /output/<id>.out;
standard input is closed and standard output is not read. The public sample check
pipes stdin -> stdout instead. This program supports both: when /input holds a .in
file it uses file mode, otherwise it reads stdin and writes stdout.

Method: whole-grid bit-parallel BIDIRECTIONAL BFS. The entire maze is a single
Python int, one bit per cell, with a permanent wall (guard) bit between rows: the
rows are joined with '#', so a horizontal shift can never leak into the next row
(the leak lands on a guard bit, which is always closed) and no column masks are
needed at all. One BFS level is then just four shifts, three ORs and two ANDs,
whatever the maze size, so the cost of a level does not depend on the frontier
size -- which means the two searches can simply alternate levels: the first
meeting of the frontiers is at exactly dS + dE = L, the shortest path length,
whatever order the sides expand in. A flat-array deque BFS is kept as a fallback
for very long, snake-like paths where bit-parallel BFS would need too many levels.
"""

import os
import sys

# bytes translation: wall -> '0', open/start/exit -> '1' (for int(..., 2) masks).
_TAB = bytes.maketrans(b"#SE.", b"0111")
_HASH = 35  # ord('#')

# Expansion budget for the bit-parallel search, in units of (levels * bits/64).
# Past it, a long snake-like path makes bit-parallel BFS slower than a plain
# cell BFS, so we switch to the cell BFS instead of burning the time cap.
_LEVEL_BUDGET = 150000


def _cell_bfs(R, C, rows, s_idx, e_idx):
    """Plain BFS on a flat, wall-padded grid. O(cells), immune to path length."""
    W = C + 2
    g = bytearray(b"#" * ((R + 2) * W))
    for r in range(R):
        row = rows[r]
        g[(r + 1) * W + 1:(r + 1) * W + 1 + C] = row
    s = (s_idx // C + 1) * W + (s_idx % C) + 1
    e = (e_idx // C + 1) * W + (e_idx % C) + 1
    seen = bytearray(len(g))
    seen[s] = 1
    cur = [s]
    dist = 0
    while cur:
        dist += 1
        nxt = []
        ap = nxt.append
        for p in cur:
            q = p - 1
            if not seen[q] and g[q] != _HASH:
                if q == e:
                    return dist
                seen[q] = 1
                ap(q)
            q = p + 1
            if not seen[q] and g[q] != _HASH:
                if q == e:
                    return dist
                seen[q] = 1
                ap(q)
            q = p - W
            if not seen[q] and g[q] != _HASH:
                if q == e:
                    return dist
                seen[q] = 1
                ap(q)
            q = p + W
            if not seen[q] and g[q] != _HASH:
                if q == e:
                    return dist
                seen[q] = 1
                ap(q)
        cur = nxt
    return -1


def _solve_maze(R, C, rows):
    # Rows joined with a '#' guard between them: bit L-1-i is flat[i], and a
    # horizontal shift off a row's edge lands on a guard bit (always closed),
    # so no column masks are needed. A vertical step is a shift by C+1.
    flat = b"#".join(rows)
    L = len(flat)
    open_mask = int(flat.translate(_TAB), 2)
    s_idx = flat.find(b"S")
    e_idx = flat.find(b"E")
    step = C + 1

    # No walls at all: the shortest path is the Manhattan distance. The
    # all-open mask is all ones except the guard bits between rows.
    if R > 1:
        guard = (1 << C) * (((1 << ((R - 1) * step)) - 1) // ((1 << step) - 1))
    else:
        guard = 0
    if open_mask == ((1 << L) - 1) ^ guard:
        sr, sc = divmod(s_idx, step)
        er, ec = divmod(e_idx, step)
        return abs(sr - er) + abs(sc - ec)

    f_s = 1 << (L - 1 - s_idx)
    f_e = 1 << (L - 1 - e_idx)
    v_s = f_s
    v_e = f_e
    d_s = 0
    d_e = 0
    budget = _LEVEL_BUDGET // (L >> 6) if L >= 64 else _LEVEL_BUDGET
    while True:
        # Expand from S one level.
        d_s += 1
        f = f_s
        f_s = (((f << 1) | (f >> 1) | (f << step) | (f >> step))
               & open_mask) & ~v_s
        if not f_s:
            return -1
        if f_s & v_e:
            return d_s + d_e
        v_s |= f_s
        # Expand from E one level.
        d_e += 1
        f = f_e
        f_e = (((f << 1) | (f >> 1) | (f << step) | (f >> step))
               & open_mask) & ~v_e
        if not f_e:
            return -1
        if f_e & v_s:
            return d_s + d_e
        v_e |= f_e
        if d_s + d_e >= budget:
            # Long winding path: plain cell BFS is cheaper from here.
            # Strip the guard positions back to row-major cell indexes.
            return _cell_bfs(R, C, rows,
                             s_idx - s_idx // step, e_idx - e_idx // step)


def solve_all(data):
    toks = data.split()
    t = int(toks[0])
    idx = 1
    out = []
    ap = out.append
    for _ in range(t):
        R = int(toks[idx])
        C = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + R]
        idx += R
        ap(_solve_maze(R, C, rows))
    return out


def main():
    data = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    in_files = [n for n in names if n.endswith(".in")]
    if in_files:
        in_path = "/input/" + in_files[0]
        out_path = "/output/" + in_files[0][:-3] + ".out"
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    answers = solve_all(data)
    text = "\n".join(map(str, answers)) + "\n"
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "wb") as fh:
            fh.write(text.encode())
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
