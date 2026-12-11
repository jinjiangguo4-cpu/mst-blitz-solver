"""Exact minimum spanning tree total weight.

Reads the single case file in the input directory (MAKEFUN_INPUT_DIR,
default /input) and writes the answer to the matching file in the output
directory (MAKEFUN_OUTPUT_DIR, default /output): the exact MST total
weight as a decimal integer, or -1 when the graph is disconnected.

Method: Kruskal's algorithm.  The whole input is parsed in bulk with
map(int, data.split()) so every weight stays an exact Python integer
(weights run up to 2**62 - 1 and the answer can pass 2**63, so no
floats anywhere).  Edges are ordered by sorting edge indices with the
weight list's __getitem__ as key, which keeps the sort in C without
building a tuple per edge.  Union-find stores the component size as a
negative number at the root (union by size) and finds roots with path
halving, all in one tight local-variable loop that stops as soon as
n - 1 edges have been taken.  Self-loops are skipped; parallel edges
need no special handling.
"""

from os import environ, listdir


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        data = fh.read()

    # Header first: a single vertex is connected with total 0, and fewer
    # than n - 1 edges can never connect the graph, so both answers are
    # known without parsing the edge list.
    nl = data.find(b"\n")
    n, m = map(int, data[:nl].split())
    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        nums = list(map(int, data[nl + 1:].split()))
        us = nums[0::3]
        vs = nums[1::3]
        ws = nums[2::3]
        del nums
        # When every weight is a small integer (checked on a sample first
        # so the common case pays almost nothing), counting buckets order
        # the edges faster than a comparison sort.  Any order among equal
        # weights gives the same MST total, so bucket order is exact.
        order = None
        if max(ws[:512]) <= 4096:
            top = max(ws)
            if top <= 4096 and m > 4 * (top + 1):
                buckets = [[] for _ in range(top + 1)]
                for i, w in enumerate(ws):
                    buckets[w].append(i)
                order = [i for bucket in buckets for i in bucket]
                del buckets
        if order is None:
            order = sorted(range(m), key=ws.__getitem__)

        parent = [-1] * n
        total = 0
        taken = 0
        need = n - 1
        for i in order:
            u = us[i]
            v = vs[i]
            if u == v:
                continue
            ru = u
            while parent[ru] >= 0:
                p = parent[ru]
                if parent[p] >= 0:
                    parent[ru] = parent[p]
                ru = p
            rv = v
            while parent[rv] >= 0:
                p = parent[rv]
                if parent[p] >= 0:
                    parent[rv] = parent[p]
                rv = p
            if ru == rv:
                continue
            # parent[root] is the negative component size; keep the
            # larger component (more negative) as the new root.
            if parent[ru] > parent[rv]:
                ru, rv = rv, ru
            parent[ru] += parent[rv]
            parent[rv] = ru
            total += ws[i]
            taken += 1
            if taken == need:
                break
        answer = total if taken == need else -1

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "w") as fh:
        fh.write(str(answer) + "\n")


main()
