import os
import sys

# Futoshiki solver.
# Domains are bitmasks (bit v set <=> value v is still possible for the cell).
# Propagation is queue-driven: a singleton leaves its row and column, and each
# inequality pushes a bound through empty cells (the larger side must exceed
# the smaller side's minimum, the smaller side must stay below the larger
# side's maximum). When the queue drains, hidden singles are assigned in the
# rows and columns that changed since their last scan. Branching picks the
# first cell with the fewest values left and tries values from the end its
# inequalities point to: a cell that must exceed more neighbours than it must
# stay below tries large values first, and vice versa.

_STRUCT = {}


def struct_for(n):
    s = _STRUCT.get(n)
    if s is None:
        peers = []
        for r in range(n):
            for c in range(n):
                lst = [r * n + cc for cc in range(n) if cc != c]
                lst += [rr * n + c for rr in range(n) if rr != r]
                peers.append(lst)
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        dirty_bits = [(1 << (i // n)) | (1 << (n + i % n)) for i in range(n * n)]
        s = (peers, units, dirty_bits)
        _STRUCT[n] = s
    return s


def propagate(dom, queue, inq, peers, units, smaller, larger, dirty, dirty_bits):
    while True:
        while queue:
            i = queue.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for j in peers[i]:
                    dj = dom[j]
                    if dj & d:
                        nd = dj ^ d
                        if nd == 0:
                            return False
                        dom[j] = nd
                        dirty |= dirty_bits[j]
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
            if larger[i]:
                keep = ~((1 << ((d & -d).bit_length())) - 1)
                for j in larger[i]:
                    dj = dom[j]
                    nd = dj & keep
                    if nd != dj:
                        if nd == 0:
                            return False
                        dom[j] = nd
                        dirty |= dirty_bits[j]
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
            if smaller[i]:
                keep = (1 << (d.bit_length() - 1)) - 1
                for j in smaller[i]:
                    dj = dom[j]
                    nd = dj & keep
                    if nd != dj:
                        if nd == 0:
                            return False
                        dom[j] = nd
                        dirty |= dirty_bits[j]
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
        # Hidden singles: a value that fits in only one cell of a row/column
        # belongs to that cell. Bits seen exactly once across the unit:
        changed = False
        while dirty:
            low = dirty & -dirty
            dirty ^= low
            unit = units[low.bit_length() - 1]
            once = 0
            twice = 0
            for j in unit:
                d = dom[j]
                twice |= once & d
                once |= d
            hidden = once & ~twice
            if hidden:
                for j in unit:
                    d = dom[j]
                    nd = d & hidden
                    if nd and nd != d:
                        if nd & (nd - 1):
                            return False
                        dom[j] = nd
                        dirty |= dirty_bits[j]
                        changed = True
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
        if not changed:
            return True


def search(dom, peers, units, smaller, larger, nn, dirty_bits):
    best = -1
    best_cnt = 99
    for i in range(nn):
        d = dom[i]
        if d & (d - 1):
            cnt = d.bit_count()
            if cnt < best_cnt:
                best_cnt = cnt
                best = i
                if cnt == 2:
                    break
    if best < 0:
        return dom
    d = dom[best]
    desc = len(smaller[best]) >= len(larger[best])
    while d:
        bit = (1 << (d.bit_length() - 1)) if desc else (d & -d)
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        inq = bytearray(nn)
        inq[best] = 1
        if propagate(nd, [best], inq, peers, units, smaller, larger,
                     dirty_bits[best], dirty_bits):
            r = search(nd, peers, units, smaller, larger, nn, dirty_bits)
            if r is not None:
                return r
    return None


def solve_one(n, givens, ineq):
    nn = n * n
    full = (1 << (n + 1)) - 2
    dom = [full] * nn
    smaller = [[] for _ in range(nn)]
    larger = [[] for _ in range(nn)]
    touched = bytearray(nn)
    for a, b in ineq:  # a < b
        larger[a].append(b)
        smaller[b].append(a)
        touched[a] = 1
        touched[b] = 1
    peers, units, dirty_bits = struct_for(n)
    queue = []
    inq = bytearray(nn)
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << g
            queue.append(i)
            inq[i] = 1
    for i in range(nn):
        if touched[i] and not inq[i]:
            queue.append(i)
            inq[i] = 1
    if not propagate(dom, queue, inq, peers, units, smaller, larger,
                     (1 << (2 * n)) - 1, dirty_bits):
        return dom
    return search(dom, peers, units, smaller, larger, nn, dirty_bits)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    data = None
    out_path = None
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        names.sort()
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        out_path = os.path.join(out_dir, name[:-3] + ".out")
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, ineq)
        for r in range(n):
            base = r * n
            out.append(" ".join(str(dom[base + c].bit_length() - 1)
                                for c in range(n)))
    text = "\n".join(out) + "\n"
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
