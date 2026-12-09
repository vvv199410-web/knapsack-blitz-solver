"""0/1 knapsack, exact, batch solver.

Reads the single batch file in /input and writes one answer per case to
/output/<id>.out. Every case is guaranteed to meet at least one of four
bounds, and the solver picks, per case, a method that is fast under a
bound the case meets:

  * every usable item fits        -> the answer is the total value
  * n * W is small                 -> DP over capacities
  * n * total value is small       -> DP over values
  * n is at most 30                -> meet in the middle

Standard library only.
"""

import os
from bisect import bisect_right

BOUND = 2_000_000


def solve_dp_capacity(items, capacity):
    dp = [0] * (capacity + 1)
    reach = 0
    for w, v in items:
        top = reach if reach < capacity - w else capacity - w
        for c in range(top, -1, -1):
            nv = dp[c] + v
            if nv > dp[c + w]:
                dp[c + w] = nv
        reach += w
    # dp[c] holds the best value at exactly weight c; the optimum may
    # leave capacity unused, so the answer is the best over all weights.
    return max(dp)


def solve_dp_value(items, capacity):
    total_v = sum(v for _, v in items)
    inf = 1 << 62
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    reach = 0
    for w, v in items:
        for s in range(reach, -1, -1):
            cur = dp[s]
            if cur != inf:
                nv = cur + w
                if nv < dp[s + v]:
                    dp[s + v] = nv
        reach += v
    for s in range(total_v, -1, -1):
        if dp[s] <= capacity:
            return s
    return 0


def _subsets(items):
    out = [(0, 0)]
    for w, v in items:
        out += [(ww + w, vv + v) for ww, vv in out]
    return out


def solve_meet_in_the_middle(items, capacity):
    mid = len(items) // 2
    left = _subsets(items[:mid])
    right = _subsets(items[mid:])
    right.sort()
    pruned_w = []
    pruned_v = []
    best = -1
    for w, v in right:
        if v > best:
            pruned_w.append(w)
            pruned_v.append(v)
            best = v
    answer = 0
    for w, v in left:
        if w > capacity:
            continue
        i = bisect_right(pruned_w, capacity - w) - 1
        if i >= 0:
            cand = v + pruned_v[i]
            if cand > answer:
                answer = cand
    return answer


def solve_case(capacity, items):
    usable = [(w, v) for w, v in items if w <= capacity and v > 0]
    if not usable:
        return 0
    if sum(w for w, _ in usable) <= capacity:
        return sum(v for _, v in usable)
    n = len(usable)
    total_v = sum(v for _, v in usable)
    cost_capacity = n * capacity
    cost_value = n * total_v
    if cost_capacity <= BOUND and cost_capacity <= cost_value:
        return solve_dp_capacity(usable, capacity)
    if cost_value <= BOUND:
        return solve_dp_value(usable, capacity)
    return solve_meet_in_the_middle(usable, capacity)


def main():
    names = os.listdir("/input")
    if not names:
        return
    name = names[0]
    with open(os.path.join("/input", name), "rb") as f:
        numbers = iter(map(int, f.read().split()))
    t = next(numbers)
    answers = []
    for _ in range(t):
        n = next(numbers)
        capacity = next(numbers)
        items = [(next(numbers), next(numbers)) for _ in range(n)]
        answers.append(str(solve_case(capacity, items)))
    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join("/output", out_name), "w", encoding="utf-8") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
