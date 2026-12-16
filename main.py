# SPDX-License-Identifier: MIT
"""Exact minimum vertex cover for a batch of up to 64 graphs (N <= 40).

Coordinator revision: reductions first (isolated/leaf vertices, component
split, bipartite graphs via Koenig), then max-clique on the complement
with MCS coloring bound for the hard remainder - exact, never heuristic.

Reads the only file in /input (<id>.in): T, then per graph "N M" and M
edge lines "u v" (edges may repeat, either way round). Writes one exact
minimum vertex cover size per line to /output/<id>.out. Pure standard
library; least CPU wins, so the solver is built for speed:

- Adjacency is one Python int bitmask per vertex; parsing is a single
  map(int, data.split()).
- Leaf / isolated reductions first: some maximum independent set (MIS)
  contains every leaf, so take the leaf and drop it with its neighbour;
  isolated vertices are in the MIS and never in the cover. Minimum
  vertex cover = N - (maximum independent set size).
- The remainder splits into connected components, solved apart.
- A bipartite component is answered by Koenig's theorem: the cover
  size equals a maximum matching (Kuhn augmenting paths). Skipped when
  the edge count already exceeds Mantel's bipartite bound.
- Any other component is a maximum clique on the complement graph,
  solved by MCS branch and bound: greedy colouring of the candidate
  set gives per-vertex upper bounds, vertices are tried in reverse
  colour order, and a greedy clique seeds the lower bound. Vertices
  are ordered by complement degree before the search.
"""

import os


def cover_size(n, adj):
    alive = (1 << n) - 1
    taken = 0   # vertices placed in the independent set by reductions
    removed = 0
    while True:
        acted = False
        m = alive
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            if not (alive >> v) & 1:
                continue
            nb = adj[v] & alive
            if nb == 0:
                alive ^= b
                removed += 1
                taken += 1
                acted = True
            elif nb & (nb - 1) == 0:
                alive &= ~(nb | b)
                removed += 2
                taken += 1
                acted = True
        if not acted:
            break
    cover = removed - taken
    if not alive:
        return cover

    seen = 0
    for s in range(n):
        if not (alive >> s) & 1 or (seen >> s) & 1:
            continue
        stack = [s]
        seen |= 1 << s
        comp = []
        while stack:
            v = stack.pop()
            comp.append(v)
            nb = adj[v] & alive & ~seen
            while nb:
                bb = nb & -nb
                u = bb.bit_length() - 1
                seen |= bb
                stack.append(u)
                nb ^= bb
        k = len(comp)
        if k == 1:
            continue
        edges2 = 0
        for v in comp:
            edges2 += (adj[v] & alive).bit_count()
        # Bipartite? (Mantel: bipartite => edges <= k^2/4)
        bip = False
        color = None
        if edges2 <= k * k // 2:
            color = {comp[0]: 0}
            stack = [comp[0]]
            bip = True
            while stack and bip:
                v = stack.pop()
                nb = adj[v] & alive
                while nb:
                    bb = nb & -nb
                    u = bb.bit_length() - 1
                    nb ^= bb
                    if u not in color:
                        color[u] = color[v] ^ 1
                        stack.append(u)
                    elif color[u] == color[v]:
                        bip = False
                        break
        if bip:
            match_to = {}

            def try_k(u, vis):
                nb = adj[u] & alive
                while nb:
                    bb = nb & -nb
                    w = bb.bit_length() - 1
                    nb ^= bb
                    if w in vis:
                        continue
                    vis.add(w)
                    if w not in match_to or try_k(match_to[w], vis):
                        match_to[w] = u
                        return True
                return False

            matching = 0
            for v in comp:
                if color[v] == 0 and try_k(v, set()):
                    matching += 1
            cover += matching
            continue

        # Maximum clique on the complement graph (MCS branch and bound).
        order_v = sorted(
            comp, key=lambda v: (adj[v] & alive).bit_count())
        idx = {v: i for i, v in enumerate(order_v)}
        full = (1 << k) - 1
        cadj = [0] * k
        for i, v in enumerate(order_v):
            nb = 0
            m2 = adj[v] & alive
            while m2:
                bb = m2 & -m2
                u = bb.bit_length() - 1
                m2 ^= bb
                nb |= 1 << idx[u]
            cadj[i] = full & ~nb & ~(1 << i)

        best = [0]
        # Greedy clique lower bound.
        p = full
        c = 0
        while p:
            bv = -1
            bd = -1
            m2 = p
            while m2:
                bb = m2 & -m2
                v = bb.bit_length() - 1
                m2 ^= bb
                d = (cadj[v] & p).bit_count()
                if d > bd:
                    bd = d
                    bv = v
            c += 1
            p &= cadj[bv]
        best[0] = c

        def expand(p, depth):
            order = []
            bounds = []
            colour = 0
            uncoloured = p
            while uncoloured:
                colour += 1
                avail = uncoloured
                while avail:
                    bb = avail & -avail
                    v = bb.bit_length() - 1
                    order.append(v)
                    bounds.append(colour)
                    uncoloured ^= bb
                    avail &= ~bb
                    avail &= ~cadj[v]
            for i in range(len(order) - 1, -1, -1):
                if depth + bounds[i] <= best[0]:
                    return
                v = order[i]
                new_p = p & cadj[v]
                if new_p:
                    expand(new_p, depth + 1)
                elif depth + 1 > best[0]:
                    best[0] = depth + 1
                p &= ~(1 << v)

        expand(full, 0)
        cover += k - best[0]
    return cover


def main():
    name = [f for f in os.listdir("/input") if f.endswith(".in")][0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(cover_size(n, adj)))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
