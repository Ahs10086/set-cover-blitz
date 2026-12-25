#!/usr/bin/env python3
"""Exact minimum set cover, least CPU.

Reads the batch from the single file in /input and writes answers to
/output/<same id>.out (the make.fun grader interface).  When /input is
absent it falls back to standard input / standard output, which is the
interface in the original brief.

Method, per instance: bitmask subsets with duplicate/dominated removal,
elements renumbered rarest-first (so the branch element is the lowest
set bit), a greedy upper bound, lower bounds from the largest subset
sizes and from element packings, then iterative-deepening depth-first
search for a cover of lower-bound size, one more, and so on.  The
search branches on the uncovered element contained in the fewest
subsets, prunes with two greedy packing bounds (rarest-first and
commonest-first) and with the gain a chosen subset must make for the
remaining subsets to be able to finish, and memoises failed states.
"""
import os
import sys

BIT = [1 << i for i in range(64)]


def solve_one(u, masks):
    full = (1 << u) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Dedupe, drop empty, sort largest first.
    masks = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    if masks[0] == full:
        return 1
    # Drop a subset contained in a strictly larger kept subset: swapping
    # it for the larger one never hurts a cover.
    kept = []
    kept_sizes = []
    for m in masks:
        s = m.bit_count()
        dominated = False
        for km, ks in zip(kept, kept_sizes):
            if ks == s:
                break
            if m & ~km == 0:
                dominated = True
                break
        if not dominated:
            kept.append(m)
            kept_sizes.append(s)
    masks = kept
    sizes = kept_sizes
    max_size = sizes[0]

    # Greedy upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        best_gain = 0
        best = 0
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > best_gain:
                best_gain = g
                best = m
        uncovered &= ~best
        ub += 1

    # Lower bound: fewest largest subsets whose sizes reach u.
    total = 0
    lb = 0
    for s in sizes:
        total += s
        lb += 1
        if total >= u:
            break
    if lb >= ub:
        return ub

    # Renumber elements rarest-first: bit 0 is in the fewest subsets.
    degrees = [0] * u
    for m in masks:
        x = m
        while x:
            lsb = x & -x
            degrees[lsb.bit_length() - 1] += 1
            x ^= lsb
    perm = [0] * u
    for new, old in enumerate(sorted(range(u), key=degrees.__getitem__)):
        perm[old] = new
    remapped = []
    for m in masks:
        nm = 0
        x = m
        while x:
            lsb = x & -x
            nm |= BIT[perm[lsb.bit_length() - 1]]
            x ^= lsb
        remapped.append(nm)
    masks = remapped

    # Element -> subsets containing it (largest first, as masks is
    # sorted that way); conflict[e] = elements sharing a subset with e.
    elem_sets = [[] for _ in range(u)]
    for m in masks:
        x = m
        while x:
            lsb = x & -x
            elem_sets[lsb.bit_length() - 1].append(m)
            x ^= lsb
    conflict = [0] * u
    for e in range(u):
        c = 0
        for m in elem_sets[e]:
            c |= m
        conflict[e] = c

    # Packing lower bound at the root, both orders: elements no two of
    # which share a subset each need their own subset in any cover.
    for reverse in (False, True):
        rem = full
        pack = 0
        while rem:
            if reverse:
                e = rem.bit_length() - 1
            else:
                e = (rem & -rem).bit_length() - 1
            pack += 1
            rem &= ~conflict[e]
        if pack > lb:
            lb = pack
    if lb >= ub:
        return ub

    fail = {}

    def dfs(unc, k, elem_sets=elem_sets, conflict=conflict, fail=fail,
            max_size=max_size, bit_count=int.bit_count):
        # Can unc be covered with k subsets?
        if not unc:
            return True
        pop = bit_count(unc)
        if pop > k * max_size:
            fail[unc] = k
            return False
        seen = fail.get(unc)
        if seen is not None and seen >= k:
            return False
        # Packing bounds: rarest-first, then commonest-first.
        rem = unc
        pack = 0
        while rem:
            e = (rem & -rem).bit_length() - 1
            pack += 1
            if pack > k:
                fail[unc] = k
                return False
            rem &= ~conflict[e]
        rem = unc
        pack = 0
        while rem:
            e = rem.bit_length() - 1
            pack += 1
            if pack > k:
                fail[unc] = k
                return False
            rem &= ~conflict[e]
        # Branch on the rarest uncovered element (lowest set bit).
        be = (unc & -unc).bit_length() - 1
        if k == 1:
            for m in elem_sets[be]:
                if m & unc == unc:
                    return True
            fail[unc] = 1
            return False
        # A chosen subset must gain enough that k-1 more can finish.
        need = pop - (k - 1) * max_size
        if need <= 1:
            for m in elem_sets[be]:
                if dfs(unc & ~m, k - 1):
                    return True
        else:
            for m in elem_sets[be]:
                if bit_count(m & unc) >= need and dfs(unc & ~m, k - 1):
                    return True
        if fail.get(unc, -1) < k:
            fail[unc] = k
        return False

    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    bit = BIT
    for _ in range(t):
        u = nums[pos]
        m = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            k = nums[pos]
            pos += 1
            mask = 0
            for j in range(pos, pos + k):
                mask |= bit[nums[j]]
            pos += k
            masks.append(mask)
        out.append(str(solve_one(u, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        result = solve(data)
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", stem + ".out"), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
