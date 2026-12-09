"""Local test suite for main.py (0/1 Knapsack Blitz).

Reference implementations here are written independently from main.py:
brute force over subsets, a textbook reverse-loop DP over capacity, a
textbook DP over value, and a two-list Pareto frontier. main.py must agree
with them on every case.

Run: python3 test_main.py
Exit code 0 only when every check passes.
"""

import os
import random
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main as solver

PASS = 0
FAIL = 0


def check(name, got, want):
    global PASS, FAIL
    if got == want:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAIL {name}: got {got!r} want {want!r}")


# ---------- independent references (textbook, deliberately slow) ----------

def ref_bruteforce(items, W):
    best = 0
    n = len(items)
    for mask in range(1 << n):
        w = 0
        v = 0
        for i in range(n):
            if mask >> i & 1:
                w += items[i][0]
                v += items[i][1]
        if w <= W and v > best:
            best = v
    return best


def ref_dp_cap(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        for c in range(W, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def ref_dp_val(items, W):
    tot = sum(v for _, v in items)
    inf = W + 1
    dp = [inf] * (tot + 1)
    dp[0] = 0
    for w, v in items:
        for x in range(tot, v - 1, -1):
            nw = dp[x - v] + w
            if nw < dp[x]:
                dp[x] = nw
    for x in range(tot, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def ref_frontier(items, W):
    pts = [(0, 0)]
    for w, v in items:
        if w > W or v == 0:
            continue
        cand = [(pw + w, pv + v) for pw, pv in pts if pw + w <= W]
        merged = sorted(pts + cand)
        out = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                best = pv
                out.append((pw, pv))
        pts = out
    return pts[-1][1] if pts else 0


def parse_cases(text):
    nums = list(map(int, text.split()))
    t = nums[0]
    pos = 1
    cases = []
    for _ in range(t):
        n, W = nums[pos], nums[pos + 1]
        pos += 2
        items = [(nums[pos + 2 * i], nums[pos + 2 * i + 1]) for i in range(n)]
        pos += 2 * n
        cases.append((items, W))
    return cases


def run_e2e(input_text, case_id):
    """Run main.py as a subprocess with /input + /output redirected."""
    with tempfile.TemporaryDirectory() as d:
        in_dir = os.path.join(d, "in")
        out_dir = os.path.join(d, "out")
        os.makedirs(in_dir)
        with open(os.path.join(in_dir, case_id + ".in"), "w") as f:
            f.write(input_text)
        env = dict(os.environ)
        env["MAKEFUN_INPUT_DIR"] = in_dir
        env["MAKEFUN_OUTPUT_DIR"] = out_dir
        t0 = time.perf_counter()
        r = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py")],
            env=env, capture_output=True, text=True, timeout=120,
        )
        dt = time.perf_counter() - t0
        assert r.returncode == 0, f"main.py exited {r.returncode}: {r.stderr}"
        with open(os.path.join(out_dir, case_id + ".out")) as f:
            got = f.read()
        return got, dt


KIT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "kit",
    "u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit",
)


def test_public_examples():
    for cid in ("ex1-brief", "ex2-brief", "ex3-edges"):
        with open(os.path.join(KIT, "examples", "input", cid + ".in")) as f:
            text = f.read()
        with open(os.path.join(KIT, "examples", "reference", cid + ".out")) as f:
            want = f.read()
        got, _ = run_e2e(text, cid)
        check(f"e2e {cid}", got, want)
    # p1 practice vs reference
    with open(os.path.join(KIT, "examples", "input", "p1-practice.in")) as f:
        text = f.read()
    with open(os.path.join(KIT, "examples", "reference", "p1-practice.out")) as f:
        want = f.read()
    got, dt = run_e2e(text, "p1-practice")
    check("e2e p1-practice", got, want)
    print(f"  p1-practice e2e wall: {dt * 1000:.0f} ms")
    # determinism: run twice, same bytes
    got2, _ = run_e2e(text, "p1-practice")
    check("e2e p1-practice deterministic", got2, got)


def test_edges():
    cases = [
        ([], 0, 0),
        ([], 5, 0),
        ([(1, 5), (2, 6)], 0, 0),
        ([(10, 100)], 5, 0),          # every item too heavy
        ([(3, 5), (4, 6)], 7, 11),    # exact fit, both items
        ([(5, 10), (4, 40), (6, 30)], 10, 70),  # public ex1
        ([(5, 0), (3, 0)], 6, 0),     # values of 0
        ([(2, 0), (3, 7)], 3, 7),     # zero-value item ignored
        ([(1, 9)], 10**18, 9),        # W = 1e18, all fit
        ([(10**12, 10**9), (999999999999, 999999999)], 10**18, 1999999999),
        ([(5, 50), (3, 27), (3, 27), (1, 9)], 6, 59),  # 5+1 fits: 50+9
        ([(8, 13), (9, 50)], 8, 13),
        # greedy by value/weight loses: (3,4),(4,5),(5,6) W=7 -> 4+5=9? no:
        # best is (3,4)+(4,5)=9; greedy takes (3,4) then (5,6) doesn't fit
        ([(3, 4), (4, 5), (5, 6)], 7, 9),
        # taking one item twice would win (but is forbidden): (4,10) W=8
        ([(4, 10), (5, 9)], 8, 10),
        # four equal items
        ([(2, 3)] * 4, 6, 9),
        # many duplicate weights, W small (pruning path)
        ([(1, i) for i in range(1, 101)], 10, sum(range(91, 101))),
        ([(2, 5)] * 50 + [(3, 7)] * 50, 10, 25),
    ]
    for idx, (items, W, want) in enumerate(cases):
        check(f"edge {idx}", solver.solve_case(items, W), want)
        check(f"edge {idx} ref-dp", ref_dp_cap(items, W) if W <= 10**6 else ref_bruteforce(items, W) if len(items) <= 20 else want, want)


def test_bruteforce_random():
    rnd = random.Random(12345)
    for trial in range(120):
        n = rnd.randint(0, 16)
        W = rnd.randint(0, 60)
        items = [(rnd.randint(1, 40), rnd.randint(0, 100)) for _ in range(n)]
        want = ref_bruteforce(items, W)
        check(f"bf-random {trial}", solver.solve_case(items, W), want)
    # value-correlated (frontier-hostile) small cases
    for trial in range(40):
        n = rnd.randint(0, 16)
        W = rnd.randint(0, 200)
        items = []
        for _ in range(n):
            w = rnd.randint(1, 100)
            items.append((w, w + rnd.randint(-5, 5) + 50))
        want = ref_bruteforce(items, W)
        check(f"bf-correlated {trial}", solver.solve_case(items, W), want)
    # huge weights / values, n <= 20 (MITM + frontier territory)
    for trial in range(40):
        n = rnd.randint(0, 20)
        W = rnd.randint(0, 10**12)
        items = [(rnd.randint(10**9, 10**12), rnd.randint(0, 10**9)) for _ in range(n)]
        want = ref_bruteforce(items, W)
        check(f"bf-huge {trial}", solver.solve_case(items, W), want)


def test_differential_medium():
    rnd = random.Random(999)
    # DP-cap regime
    for trial in range(15):
        n = rnd.randint(40, 120)
        W = rnd.randint(200, 800)
        items = [(rnd.randint(1, W // 2), rnd.randint(0, 10**6)) for _ in range(n)]
        want = ref_dp_cap(items, W)
        check(f"diff-cap {trial}", solver.solve_case(items, W), want)
    # DP-val regime: values 0..10, huge weights
    for trial in range(10):
        n = rnd.randint(40, 80)
        W = rnd.randint(10**8, 10**12)
        items = [(rnd.randint(10**8, 10**12), rnd.randint(0, 10)) for _ in range(n)]
        want = ref_dp_val(items, W)
        check(f"diff-val {trial}", solver.solve_case(items, W), want)
    # MITM regime: n 12..30, huge weights/values
    for trial in range(10):
        n = rnd.randint(12, 30)
        W = rnd.randint(10**11, 10**13)
        items = [(rnd.randint(10**11, 10**12), rnd.randint(10**8, 10**9)) for _ in range(n)]
        want = ref_frontier(items, W)
        check(f"diff-mitm {trial}", solver.solve_case(items, W), want)
        check(f"diff-mitm-vs-cap? {trial} (sanity via mitm)",
              solver.solve_mitm(items, W), want)
    # N=150 W=8000, value ~ weight+800 (hidden-test shape)
    for trial in range(3):
        n = 150
        W = 8000
        items = []
        for _ in range(n):
            w = rnd.randint(1, 4000)
            items.append((w, w + 800 + rnd.randint(-5, 5)))
        want = ref_dp_cap(items, W)
        check(f"diff-150x8000 {trial}", solver.solve_case(items, W), want)
    # N=500 values 1..4 (DP-val shape)
    for trial in range(2):
        n = 500
        items = [(rnd.randint(10**9, 10**12), rnd.randint(1, 4)) for _ in range(n)]
        W = sum(w for w, _ in items) * 3 // 10
        want = ref_dp_val(items, W)
        check(f"diff-500val {trial}", solver.solve_case(items, W), want)
    # N=20000 W=60 (pruning shape)
    n = 20000
    W = 60
    items = [(rnd.randint(1, 60), rnd.randint(0, 10**9)) for _ in range(n)]
    want = ref_dp_cap(items, W)
    check("diff-20000x60", solver.solve_case(items, W), want)
    # N=20000 W=4000, only 250 usable
    items = [(rnd.randint(1, 4000), rnd.randint(0, 10**9)) for _ in range(250)]
    items += [(rnd.randint(4001, 10**12), rnd.randint(0, 10**9)) for _ in range(19750)]
    rnd.shuffle(items)
    want = ref_dp_cap(items, 4000)
    check("diff-20000x4000", solver.solve_case(items, 4000), want)


def test_big_timing():
    rnd = random.Random(42)
    # 1500 small random cases in one batch (hidden-test shape)
    lines = ["1500"]
    for _ in range(1500):
        n = rnd.randint(1, 12)
        W = rnd.randint(0, 60)
        lines.append(f"{n} {W}")
        for _ in range(n):
            lines.append(f"{rnd.randint(1, 40)} {rnd.randint(0, 100)}")
    text = "\n".join(lines) + "\n"
    got, dt = run_e2e(text, "t1500")
    cases = parse_cases(text)
    want = "\n".join(str(ref_bruteforce(it, W)) for it, W in cases) + "\n"
    check("e2e 1500-small", got, want)
    print(f"  1500-small e2e wall: {dt * 1000:.0f} ms")
    # 3 x 15000 items, all fit (hidden-test shape)
    lines = ["3"]
    for _ in range(3):
        n = 15000
        ws = [rnd.randint(1, 10**12) for _ in range(n)]
        vs = [rnd.randint(0, 10**9) for _ in range(n)]
        lines.append(f"{n} {sum(ws)}")
        lines.extend(f"{w} {v}" for w, v in zip(ws, vs))
    text = "\n".join(lines) + "\n"
    got, dt = run_e2e(text, "t3x15000")
    cases = parse_cases(text)
    want = "\n".join(str(sum(v for _, v in it)) for it, _ in cases) + "\n"
    check("e2e 3x15000-allfit", got, want)
    print(f"  3x15000-allfit e2e wall: {dt * 1000:.0f} ms")
    # adversarial frontier blow-up: powers of two (must fall back, stay exact)
    # W is one less than the total weight, so not all fit and the frontier
    # would hold ~2**24 pairs; the budget abort must route to MITM.
    items = [(1 << k, 1 << k) for k in range(25)]
    W = (1 << 25) - 2
    check("adversarial pow2 n=25", solver.solve_case(items, W), (1 << 25) - 2)


if __name__ == "__main__":
    test_public_examples()
    test_edges()
    test_bruteforce_random()
    test_differential_medium()
    test_big_timing()
    print(f"\nPASS: {PASS}  FAIL: {FAIL}")
    sys.exit(0 if FAIL == 0 else 1)
