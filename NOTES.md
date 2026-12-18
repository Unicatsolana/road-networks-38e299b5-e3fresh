# 32 Road Networks — notes

Scoring (RULES.txt): pass every hidden test; among passers, least CPU time
over repeated timed runs, net of the null-entry control, wins. Dev phase
runs the 3 public examples; final runs 14 hidden tests (30k-80k roads
each, 2-32 maps, 0.75s cap per test including Python start).

Three biggest score determinants, in work order:
1. Parsing ~130k integer tokens per large test (split + int conversion).
2. Building adjacency: one Python-level pass over every road.
3. Dijkstra relaxation: one Python-level pass over every road out of a
   settled node, plus heap pushes per distance improvement.
Plus fixed cost: importing heapq.py compiles it every run (~10ms), so
main.py imports the C module _heapq directly; os is already loaded by
the interpreter.

Design:
- bytes.split() tokenizes any whitespace shape (double spaces, tabs, CR,
  blank lines, no trailing whitespace) — the plain path is correct for
  all of them and is the fallback for the fast path.
- Large inputs (>150KB): node-id columns parse through a prebuilt
  token->id cache for ids < 5000; unknown tokens fall back to plain.
- Roads packed as one int (w << 13) | v in per-node lists.
- Dense maps (M > 2*N*N): keep only the cheapest parallel road per
  ordered pair, drop self-loops.
- Small sampled weights (<=128): bucket nodes by distance (dict of
  lists + heap over distinct distances) instead of a heap entry per
  improvement. Correct for any weights; chosen only when it wins.
- Otherwise multi-source Dijkstra, heap entries packed (dist << 13) | node,
  stale entries skipped, stop when every node is settled.
- Shortcuts: M == 0, and S == N (answer N 0 without touching roads on
  the large-input path).
