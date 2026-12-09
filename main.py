"""64-Maze Blitz solver: bidirectional bitset BFS + corridor fallback.

Each maze becomes one big integer, one bit per cell, rows separated by
two wall bits so a shift by one never wraps to the next row. A BFS
layer is then a handful of C-level big-int shifts/ORs instead of a
Python loop over cells. Search runs from both S and E, alternating
layers; the first time a layer reaches ground the other side has
visited, the two depths sum to the shortest path. If either frontier
dies first, E is unreachable (this also makes a boxed-in E or S fail
in a layer or two instead of exploring the whole maze).

Bitset layers cost the same however thin the frontier is, so a long
one-cell-wide corridor (serpentine/perfect maze, thousands of layers)
is the one shape where plain BFS wins. When many layers have passed
and the frontier is still thin, the search hands over to a flat-grid
BFS seeded with the current S-side frontier at its current depth;
everything the S side already visited stays blocked, the rest
(including E's side) is open ground for that BFS, so the distance it
finds is still exact. A wide frontier keeps the bitset search, which
is far faster per cell there.
"""
import os

# '#' -> '0', everything else -> '1', for int(bits, 2).
_TO_BITS = b"1" * 35 + b"0" + b"1" * 220
# '0' -> 0, '1' -> 1, for turning a bit mask back into a byte grid.
_TO_GRID = b"\x00" * 49 + b"\x01" + b"\x00" * 206


def _finish_with_bfs(open_mask, seen_a, front_a, depth_a, goal, n, width):
    """Plain BFS from the S-side frontier; returns the exact distance."""
    grid_bits = format(open_mask ^ (seen_a ^ front_a), "b").zfill(n).encode()
    grid = bytearray(b"\x00" * width + b"\x00" + grid_bits.translate(_TO_GRID)
                     + b"\x00" + b"\x00" * width)
    front = []
    front_bits = format(front_a, "b").zfill(n).encode()
    pos = front_bits.find(49)
    while pos >= 0:
        front.append(pos + width + 1)
        pos = front_bits.find(49, pos + 1)
    for pos in front:
        grid[pos] = 0
    goal_pos = goal + width + 1
    depth = depth_a
    while front:
        depth += 1
        nxt = []
        append = nxt.append
        for pos in front:
            q = pos - 1
            if grid[q]:
                if q == goal_pos:
                    return depth
                grid[q] = 0
                append(q)
            q = pos + 1
            if grid[q]:
                if q == goal_pos:
                    return depth
                grid[q] = 0
                append(q)
            q = pos - width
            if grid[q]:
                if q == goal_pos:
                    return depth
                grid[q] = 0
                append(q)
            q = pos + width
            if grid[q]:
                if q == goal_pos:
                    return depth
                grid[q] = 0
                append(q)
        front = nxt
    return -1


def solve_one(rows, cols):
    width = cols + 2
    blob = b"##".join(rows)
    start = blob.find(83)  # 'S'
    goal = blob.find(69)  # 'E'
    n = len(blob)
    open_mask = int(blob.translate(_TO_BITS), 2)
    front_a = 1 << (n - 1 - start)
    front_b = 1 << (n - 1 - goal)
    seen_a = front_a
    seen_b = front_b
    rest = open_mask ^ front_a ^ front_b
    depth_a = depth_b = 0
    # Hand over to plain BFS only once the bitset has had a fair run
    # (layer budget grows with maze size) and the frontier is thin.
    layer_budget = max(100, n // 60)
    thin = max(8, n // 500)
    while front_a and front_b:
        depth_a += 1
        spread = (front_a << 1) | (front_a >> 1) | (front_a << width) | (front_a >> width)
        if spread & seen_b:
            return depth_a + depth_b
        front_a = spread & rest
        rest ^= front_a
        seen_a |= front_a
        if not front_a:
            break
        depth_b += 1
        spread = (front_b << 1) | (front_b >> 1) | (front_b << width) | (front_b >> width)
        if spread & seen_a:
            return depth_a + depth_b
        front_b = spread & rest
        rest ^= front_b
        seen_b |= front_b
        if depth_a + depth_b > layer_budget and front_b:
            if front_a.bit_count() + front_b.bit_count() <= thin:
                return _finish_with_bfs(open_mask, seen_a, front_a, depth_a,
                                        goal, n, width)
            layer_budget = depth_a + depth_b + max(50, layer_budget // 2)
    return -1


def main():
    in_dir = os.environ.get("INPUT_DIR") or "/input"
    out_dir = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        tokens = fh.read().split()
    answers = []
    i = 1
    for _ in range(int(tokens[0])):
        rows_n = int(tokens[i])
        cols = int(tokens[i + 1])
        i += 2
        answers.append(str(solve_one(tokens[i:i + rows_n], cols)))
        i += rows_n
    os.makedirs(out_dir, mode=0o755, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = os.open(os.path.join(out_dir, out_name), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.fchmod(fd, 0o644)
    try:
        os.write(fd, ("\n".join(answers) + "\n").encode())
    finally:
        os.close(fd)


main()
