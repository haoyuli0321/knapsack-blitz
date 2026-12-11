"""Exact 0/1 knapsack batch solver.

Reads a batch of cases from the single file in /input and writes one
answer per case to the matching file in /output.  With two command line
arguments it reads and writes those paths instead (for local testing).

Each case is solved exactly by whichever method fits it cheapest:
all items fit, DP over capacities, DP over values, or meet in the
middle over Pareto frontiers.  A full Pareto-frontier DP is kept as an
exact fallback.
"""

from bisect import bisect_right
from os import listdir
from sys import argv


def dp_capacity(items, W):
    if len(items) > 64 and len(items) > 4 * W:
        # At most W // w items of weight w can be taken; keep the best.
        by_weight = {}
        for w, v in items:
            by_weight.setdefault(w, []).append(v)
        items = []
        for w, values in by_weight.items():
            keep = W // w
            if len(values) > keep:
                values.sort(reverse=True)
                del values[keep:]
            items += [(w, v) for v in values]
    if len(items) > 24:
        items = sorted(items)
    dp = [0] * (W + 1)
    hi = 0
    for w, v in items:
        hi += w
        if hi > W:
            hi = W
        # Only capacities up to hi are reachable so far.  Entries past
        # the reachable width can lag, so the answer is max(dp).
        dp[w:hi + 1] = [a if a >= (t := b + v) else t
                        for a, b in zip(dp[w:hi + 1], dp)]
    return max(dp)


def dp_value(items, W, total_v):
    inf = W + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        cur += v
        dp[v:cur + 1] = [a if a <= (t := b + w) else t
                         for a, b in zip(dp[v:cur + 1], dp)]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def frontier_states(items, W):
    """Nondominated (weight, value) pairs, both strictly increasing."""
    states = [(0, 0)]
    for w, v in items:
        shifted = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        merged = []
        append = merged.append
        i = j = 0
        len_states = len(states)
        len_shifted = len(shifted)
        best = -1
        while i < len_states and j < len_shifted:
            if states[i][0] <= shifted[j][0]:
                sw, sv = states[i]
                i += 1
            else:
                sw, sv = shifted[j]
                j += 1
            if sv > best:
                best = sv
                append((sw, sv))
        while i < len_states:
            sw, sv = states[i]
            i += 1
            if sv > best:
                best = sv
                append((sw, sv))
        while j < len_shifted:
            sw, sv = shifted[j]
            j += 1
            if sv > best:
                best = sv
                append((sw, sv))
        states = merged
    return states


def meet_in_middle(items, W):
    half = len(items) // 2
    right = frontier_states(items[half:], W)
    left = frontier_states(items[:half], W)
    weights = [state[0] for state in right]
    values = [state[1] for state in right]
    ans = 0
    for pw, pv in left:
        total = pv + values[bisect_right(weights, W - pw) - 1]
        if total > ans:
            ans = total
    return ans


def solve(items, W, total_v):
    n = len(items)
    cap_cost = n * W
    val_cost = n * total_v // 2
    mitm_cost = (1 << (n // 2 + 1)) * 20 if n <= 34 else cap_cost + val_cost + 1
    if cap_cost <= val_cost and cap_cost <= mitm_cost and W <= 4000000:
        return dp_capacity(items, W)
    if val_cost <= mitm_cost and total_v <= 4000000:
        return dp_value(items, W, total_v)
    if n <= 34:
        return meet_in_middle(items, W)
    return frontier_states(items, W)[-1][1]


def main():
    if len(argv) > 2:
        in_path, out_path = argv[1], argv[2]
    else:
        names = [name for name in listdir("/input") if name.endswith(".in")]
        name = names[0]
        in_path = "/input/" + name
        out_path = "/output/" + name[:-3] + ".out"
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    answers = []
    pos = 1
    for _ in range(nums[0]):
        n_items = nums[pos]
        W = nums[pos + 1]
        pos += 2
        end = pos + 2 * n_items
        if n_items == 0 or W == 0:
            answers.append(0)
            pos = end
            continue
        items = []
        total_w = 0
        total_v = 0
        for i in range(pos, end, 2):
            w = nums[i]
            v = nums[i + 1]
            if w <= W and v:
                items.append((w, v))
                total_w += w
                total_v += v
        pos = end
        if not items:
            answers.append(0)
        elif total_w <= W:
            answers.append(total_v)
        else:
            answers.append(solve(items, W, total_v))
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, answers)))
        f.write("\n")


if __name__ == "__main__":
    main()
