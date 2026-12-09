#!/usr/bin/env python3
"""Shortest Path Blitz: single-source shortest path solver (Python 3.13 stdlib only).

Grading contract (from the competition rules):
- main.py at the repo root, run once per test case.
- Reads the case from /input/<id>.in (the only file in /input) and writes
  answers to /output/<id>.out. Standard input is closed, stdout is not read.
- Local-dev fallback: `python3 main.py <infile> <outfile>`; with no args it
  reads stdin and writes stdout (handy for quick checks).
- Input: first line N M Q; then M lines "u v w" (directed edge u->v, weight w);
  then Q lines "s t" (query). Nodes 0..N-1. Exact integer answers, -1 when
  unreachable, 0 when s == t.
- Bounds: N <= 25,000, M <= 60,000, Q <= 50,000, 0 <= w <= 10^12, total
  reach over distinct sources <= 160,000. Time caps 0.6-1.65 s wall incl.
  interpreter start, 1 CPU, 1024 MB.

Strategy: Dijkstra (heapq, exact ints) once per distinct source, grouped
queries, early stop once that source's targets are all settled, answers
cached per (source, target) pair. Parallel edges and zero weights kept as-is.
"""
import heapq
import os
import sys

INF = 1 << 62  # max path < 25,000 * 10^12 = 2.5e16 < 2^62; exact ints throughout


def solve(data: bytes) -> bytes:
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    it = iter(nums)
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    # Group queries by source, then by target (repeated pairs answered once).
    by_src = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        by_src.setdefault(s, {}).setdefault(t, []).append(qi)

    ans = [""] * q
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, targets in by_src.items():
        # Dijkstra from s, stopping once every target of s is settled.
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        remaining = set(targets)
        while heap and remaining:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            if u in remaining:
                remaining.discard(u)
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for t, qidxs in targets.items():
            d = dist[t]
            a = str(d) if d != INF else "-1"
            for qi in qidxs:
                ans[qi] = a
    if not ans:
        return b""
    return ("\n".join(ans) + "\n").encode()


def main() -> None:
    if len(sys.argv) >= 3:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        out = solve(data)
        with open(sys.argv[2], "wb") as f:
            f.write(out)
        return
    if os.path.isdir("/input"):
        names = sorted(os.listdir("/input"))
        if names:
            in_path = os.path.join("/input", names[0])
            with open(in_path, "rb") as f:
                data = f.read()
            os.makedirs("/output", exist_ok=True)
            base = names[0]
            if base.endswith(".in"):
                base = base[:-3]
            with open(os.path.join("/output", base + ".out"), "wb") as f:
                f.write(solve(data))
            return
    # Local fallback: stdin -> stdout.
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
