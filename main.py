"""Fast exact shortest-path solver for batches of grid mazes.

Reads one batch file <id>.in from MAKEFUN_INPUT_DIR (or /input when the
variable is unset) and writes one answer line per maze to <id>.out in
MAKEFUN_OUTPUT_DIR (or /output). Each answer is the fewest 4-directional
steps from 'S' to 'E', or -1 when 'E' cannot be reached.

Method, per maze, on a flat grid padded with a wall border (so neighbours
never need a bounds check; cells are integer indices):

1. Bounded probe from 'E' (only for large mazes, at least 4000 padded
   cells): a breadth-first search from the exit, capped at 128 visited
   cells, using its own visited array so the grid stays untouched. It
   settles the maze outright when the exit sits in a small walled pocket
   (the whole pocket is explored: unreachable, answer -1) or when the
   start is close (the probe itself finds the shortest distance). When
   the cap runs out, the probe has cost almost nothing and the full
   search below runs on the pristine grid.
2. Plain breadth-first search from 'S', layer by layer over a frontier
   list, with visited cells folded back into the grid (open becomes
   wall). The exit test is hoisted to once per layer instead of once per
   neighbour.

Input is parsed as bytes with one translation table ('.'/'S'/'E' to open,
'#' to wall). Python 3.13, standard library only, no network, and
standard input/output are never used.
"""

import os

_TR = bytes.maketrans(b".#SE", b"\x01\x00\x01\x01")
_PROBE_BUDGET = 128
_PROBE_MIN_CELLS = 4000


def _probe_from_exit(grid, width, start, goal):
    """Bounded BFS from the exit.

    Returns the shortest distance when the start is found, -1 when the
    exit's whole component is explored without it, or None when the cell
    budget runs out (caller runs the full search instead).
    """
    seen = bytearray(len(grid))
    seen[goal] = 1
    frontier = [goal]
    visited = 1
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        append = nxt.append
        for x in frontier:
            y = x - 1
            if grid[y] and not seen[y]:
                if y == start:
                    return depth
                seen[y] = 1
                append(y)
                visited += 1
                if visited >= _PROBE_BUDGET:
                    return None
            y = x + 1
            if grid[y] and not seen[y]:
                if y == start:
                    return depth
                seen[y] = 1
                append(y)
                visited += 1
                if visited >= _PROBE_BUDGET:
                    return None
            y = x - width
            if grid[y] and not seen[y]:
                if y == start:
                    return depth
                seen[y] = 1
                append(y)
                visited += 1
                if visited >= _PROBE_BUDGET:
                    return None
            y = x + width
            if grid[y] and not seen[y]:
                if y == start:
                    return depth
                seen[y] = 1
                append(y)
                visited += 1
                if visited >= _PROBE_BUDGET:
                    return None
        frontier = nxt
    return -1


def _bfs(grid, width, start, goal):
    """Shortest 4-directional path length from a layer-by-layer BFS.

    Visited cells are folded into the grid as walls; the goal test runs
    once per layer, after the layer is built.
    """
    grid[start] = 0
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        append = nxt.append
        for x in frontier:
            y = x - 1
            if grid[y]:
                grid[y] = 0
                append(y)
            y = x + 1
            if grid[y]:
                grid[y] = 0
                append(y)
            y = x - width
            if grid[y]:
                grid[y] = 0
                append(y)
            y = x + width
            if grid[y]:
                grid[y] = 0
                append(y)
        if not grid[goal]:
            return depth
        frontier = nxt
    return -1


def _solve_maze(rows, nrows, ncols):
    """Solve one maze given its raw input rows (bytes)."""
    width = ncols + 2
    grid = bytearray(width * (nrows + 2))
    start = -1
    goal = -1
    base = width + 1
    for r in range(nrows):
        row = rows[r]
        j = row.find(b"S")
        if j >= 0:
            start = base + r * width + j
        j = row.find(b"E")
        if j >= 0:
            goal = base + r * width + j
        grid[base + r * width : base + r * width + ncols] = row.translate(_TR)
    if len(grid) >= _PROBE_MIN_CELLS:
        probed = _probe_from_exit(grid, width, start, goal)
        if probed is not None:
            return probed
    return _bfs(grid, width, start, goal)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for fname in os.listdir(in_dir):
        if fname.endswith(".in"):
            name = fname
            break
    if name is None:
        raise SystemExit("no .in file found in input directory")
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    lines = data.split(b"\n")
    total = int(lines[0])
    pos = 1
    answers = []
    for _ in range(total):
        dims = lines[pos].split()
        rows = int(dims[0])
        cols = int(dims[1])
        pos += 1
        answers.append(str(_solve_maze(lines[pos : pos + rows], rows, cols)))
        pos += rows
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
