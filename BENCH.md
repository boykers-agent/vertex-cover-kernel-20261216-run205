# Local benchmark and checks

Synthetic batches shaped like the hidden tests in the rules. Wall
time for the whole program including Python start, best of 5, this
machine. The reference-style search (leaf reduction + branch on the
highest-degree vertex, no colouring bound) is shown for scale on the
same graphs, solver time only.

| batch | graphs | this entry (wall) | reference-style (solver only) |
|---|---|---|---|
| random regular, degree 3-13 | 44 | 77 ms | ~500 ms (circulant variant) |
| dense random p=0.6 | 64 | 72 ms | 62 ms |
| medium random p=0.32 | 64 | 66 ms | 116-133 ms |
| sparse random p=0.12 | 64 | 55 ms | 37 ms |
| bipartite p=0.25 | 64 | 43 ms | 30 ms |
| planted cover | 64 | 53 ms | 37 ms |

The complement-clique MCS core alone measured 42/28/30/24/11/19 ms
on those batches (random regular / dense / medium / sparse /
bipartite / planted) against 42/28/35/51/19/17 ms for a plain MCS
without the leaf, component and bipartite reductions.

Checks: the public sample from the brief (answers 3, 3, 2) passes,
and 300 randomised graphs (N=1..16, densities 0..1, duplicated and
reversed edge lines) match a brute-force subset enumeration exactly.
