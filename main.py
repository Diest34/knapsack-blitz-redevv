"""0/1 Knapsack Blitz: exact solver, Python 3.13 stdlib only.

Reads a batch of knapsack cases from /input/<id>.in and writes one optimal
value per case to /output/<id>.out. Standard input is closed and standard
output is not read.

Input format: first line T, then per case a line "N W" followed by N lines
"weight value". Bounds: 1 <= T <= 2000, 0 <= N <= 20000, 0 <= W <= 10^18,
1 <= weight <= 10^12, 0 <= value <= 10^9. Every case meets at least one of:
n*W <= 2,000,000, n*total-value <= 2,000,000, n <= 30, or every usable item
fits (n = usable items, weight <= W).

Method per case (exact in all paths):
  * drop value-0 items (never help) and items heavier than W;
  * if every usable item fits, the answer is their total value;
  * prune: for each weight w keep only the best floor(W/w) items of that
    weight (a solution can hold at most that many of weight w);
  * primary: Pareto-frontier DP over (weight, value) pairs, merged in one
    pass per item, with a step/size budget -- it is fastest whenever the
    frontier stays small, which random-value cases do;
  * fallback on budget abort: meet-in-the-middle for n <= 34, else the
    cheaper of DP over capacity / DP over value (both bounded by the
    stated guarantees), so an adversarial frontier blow-up still ends
    exact and in time.
"""

import os
from bisect import bisect_right

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# Frontier work budget: merge steps are deterministic, so the budget behaves
# the same on any machine. 1,000,000 steps is far above what the frontier
# needs on the stated test shapes (the heaviest, value~weight+800, needs
# under it) and far below any blow-up.
STEP_BUDGET = 1_000_000
# Memory guard: a frontier this large is abandoned for a DP / MITM instead.
SIZE_CAP = 100_000
DP_LIMIT = 2_000_000


def solve_frontier(items, W, budget=STEP_BUDGET):
    """Pareto-frontier DP. Returns the best value, or None if the budget
    (merge steps) or the size cap is exceeded. `items` is a list of
    (weight, value) with 1 <= weight <= W and value >= 1."""
    pts = [(0, 0)]
    steps = 0
    for w, v in items:
        merged = []
        append = merged.append
        best = -1
        i = 0
        j = 0
        n = len(pts)
        # Merge pts (as-is) with pts shifted by (w, v); both sequences are
        # sorted by weight, so one pass keeps the Pareto frontier: pairs
        # with strictly increasing value as weight grows.
        while i < n or j < n:
            steps += 1
            if steps > budget:
                return None
            if j < n and pts[j][0] + w > W:
                j = n  # every later shifted pair is heavier still
            if i >= n:
                if j >= n:
                    break
                pw, pv = pts[j][0] + w, pts[j][1] + v
                j += 1
            elif j >= n:
                pw, pv = pts[i]
                i += 1
            elif pts[i][0] <= pts[j][0] + w:
                pw, pv = pts[i]
                i += 1
            else:
                pw, pv = pts[j][0] + w, pts[j][1] + v
                j += 1
            if pv > best:
                best = pv
                append((pw, pv))
        if len(merged) > SIZE_CAP:
            return None
        pts = merged
    return pts[-1][1] if pts else 0


def solve_dp_cap(items, W):
    """DP over capacity, list-comprehension inner loop."""
    dp = [0] * (W + 1)
    for w, v in items:
        sh = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = [a if a >= b else b for a, b in zip(dp[w:], sh)]
    return dp[W]


def solve_dp_val(items, W, total_v):
    """DP over value: dp[x] = min weight achieving value x."""
    inf = W + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        sh = [x + w for x in dp[:total_v + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], sh)]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def solve_mitm(items, W):
    """Meet in the middle: enumerate both halves, sort one, bisect."""
    half = len(items) // 2
    left, right = items[:half], items[half:]
    sums = [(0, 0)]
    for w, v in left:
        sums += [(w + pw, v + pv) for pw, pv in sums]
    sums = [p for p in sums if p[0] <= W]
    sums.sort()
    ws = []
    vals = []
    best = -1
    for w, v in sums:
        if v > best:
            best = v
            ws.append(w)
            vals.append(v)
    subs = [(0, 0)]
    for w, v in right:
        subs += [(w + pw, v + pv) for pw, pv in subs]
    ans = 0
    for w, v in subs:
        if w > W:
            continue
        k = bisect_right(ws, W - w) - 1
        if k >= 0:
            t = v + vals[k]
            if t > ans:
                ans = t
    return ans


def prune_weight_groups(items, W):
    """Exact pruning: at most floor(W/w) items of weight w can ever be
    taken, so keep only the highest-value ones of each weight. `items`
    must already be usable (weight <= W, value >= 1)."""
    items.sort()
    out = []
    extend = out.extend
    i = 0
    n = len(items)
    while i < n:
        w = items[i][0]
        j = i
        while j < n and items[j][0] == w:
            j += 1
        k = W // w
        if j - i > k:
            extend(items[j - k:j])
        else:
            extend(items[i:j])
        i = j
    return out


def solve_case(items, W):
    """items: list of (weight, value). Returns the exact optimum."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    items = prune_weight_groups(usable, W)
    n = len(items)
    total_v = 0
    for _, v in items:
        total_v += v
    ans = solve_frontier(items, W)
    if ans is not None:
        return ans
    # Frontier blew its budget: fall back to the cheapest exact method
    # the case's guarantee allows.
    if n <= 34:
        return solve_mitm(items, W)
    cap_cost = n * W if W <= DP_LIMIT else None
    val_cost = n * total_v if total_v <= DP_LIMIT else None
    if cap_cost is not None and (val_cost is None or cap_cost <= val_cost):
        return solve_dp_cap(items, W)
    if val_cost is not None:
        return solve_dp_val(items, W, total_v)
    # Unreachable for inputs meeting the stated bounds; stay exact anyway.
    if W <= 10_000_000:
        return solve_dp_cap(items, W)
    if total_v <= 10_000_000:
        return solve_dp_val(items, W, total_v)
    return solve_frontier(items, W, budget=10 * STEP_BUDGET)


def main():
    names = os.listdir(INPUT_DIR)
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        in_name = names[0]
    case_id = in_name[:-3] if in_name.endswith(".in") else in_name
    with open(os.path.join(INPUT_DIR, in_name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 1
    t = nums[0]
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = list(zip(nums[pos:pos + 2 * n:2], nums[pos + 1:pos + 2 * n:2]))
        pos += 2 * n
        out.append(str(solve_case(items, W)))
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, case_id + ".out"), "wb") as f:
        f.write(("\n".join(out) + "\n").encode())


if __name__ == "__main__":
    main()
