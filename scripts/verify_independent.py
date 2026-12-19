#!/usr/bin/env python3
"""Stand-alone checker for Friedman's property * (needs only Python 3 and numpy).

    python3 verify_independent.py FILE START            # property * from index START
    python3 verify_independent.py FILE special          # FILE is a special sequence over {1,2,3}
    python3 verify_independent.py --selftest            # compare with the naive definition

FILE holds the sequence as a string of digits (other characters are ignored).

Definitions (Friedman, "Long Finite Sequences").  For x[1..p] the block B_i is x[i..2i].
x has property * from index n0 if there are no n0 <= i < j <= p/2 with B_i a subsequence
of B_j.  A sequence a over {1,2,3} is special if it has property * from index 1, has the
form u 1 3^(n-1) with length 2n-2, and every block B_i with 1 <= i <= n-1 contains a 1.

Method.  For each j, every i < j is tested (there is no pruning of pairs).  The test for one
pair is the usual greedy one, "match each letter of B_i at the earliest possible place in
B_j", carried out one run of equal letters at a time: to place L copies of letter c
starting at text position q, jump to the L-th occurrence of c at or after q.  The loop over
i is vectorised with numpy.  `naive_ok` below is the definition transcribed directly and is
used by --selftest to check this program on many short random sequences.
"""
import sys, random
import numpy as np


def naive_ok(s, n0):
    """Property * from index n0, straight from the definition (slow)."""
    def subseq(a, b):
        it = iter(b)
        return all(ch in it for ch in a)
    p = len(s)
    for j in range(n0 + 1, p // 2 + 1):
        bj = s[j - 1:2 * j]
        for i in range(n0, j):
            if subseq(s[i - 1:2 * i], bj):
                return False
    return True


def first_violation(s, n0, progress=False):
    """Return None if s has property * from index n0, else a pair (i, j) with B_i inside B_j."""
    p = len(s)
    letters = sorted(set(s))
    code = {ch: k for k, ch in enumerate(letters)}
    K = len(letters)
    x = np.zeros(p + 2, dtype=np.int64)
    x[1:p + 1] = [code[ch] for ch in s]
    x[p + 1] = -1
    # cnt[c][t] = number of c among x[1..t];  pos[c][k] = position of the k-th c
    cnt = np.zeros((K, p + 1), dtype=np.int64)
    pos = []
    for c in range(K):
        cnt[c, 1:] = np.cumsum(x[1:p + 1] == c)
        pos.append(np.concatenate(([0], np.nonzero(x[1:p + 1] == c)[0] + 1)))
    # nd[t] = first position after t whose letter differs from x[t]
    nd = np.zeros(p + 2, dtype=np.int64)
    nd[p + 1] = p + 1
    for t in range(p, 0, -1):
        nd[t] = nd[t + 1] if x[t + 1] == x[t] else t + 1
    for j in range(n0 + 1, p // 2 + 1):
        if progress and j % 20000 == 0:
            print("  ... j =", j, flush=True)
        i = np.arange(n0, j)
        # necessary condition: B_j has at least as many of each letter as B_i
        keep = np.ones(len(i), dtype=bool)
        for c in range(K):
            keep &= (cnt[c, 2 * i] - cnt[c, i - 1]) <= (cnt[c, 2 * j] - cnt[c, j - 1])
        i = i[keep]
        pp = i.copy()                         # next unmatched position of B_i
        q = np.full(len(i), j, dtype=np.int64)  # next usable position of B_j
        while len(i):
            done = pp > 2 * i
            if done.any():
                return int(i[done][0]), j
            c = x[pp]
            end = np.minimum(nd[pp], 2 * i + 1)   # run x[pp..end-1], cut at the end of B_i
            L = end - pp
            ok = np.zeros(len(i), dtype=bool)
            newq = np.zeros(len(i), dtype=np.int64)
            for cc in range(K):
                m = c == cc
                if not m.any():
                    continue
                k = cnt[cc, q[m] - 1] + L[m]          # index of the last copy to be used
                fits = k <= cnt[cc, 2 * j]
                kk = np.where(fits, k, 0)
                ok[m] = fits
                newq[m] = pos[cc][kk] + 1
            i, pp, q = i[ok], end[ok], newq[ok]
    return None


def check_special(a, progress=True):
    L = len(a)
    assert set(a) <= set("123"), "letters must be 1,2,3"
    assert L % 2 == 0, "length must be 2n-2"
    n = L // 2 + 1
    assert a[n - 2] == "1" and a[n - 1:] == "3" * (n - 1), "form u 1 3^(n-1) fails"
    pref = np.concatenate(([0], np.cumsum(np.frombuffer(a.encode(), dtype=np.uint8) == ord("1"))))
    i = np.arange(1, n)
    assert ((pref[2 * i] - pref[i - 1]) > 0).all(), "some block B_i, i<=n-1, has no 1"
    v = first_violation(a, 1, progress)
    assert v is None, "property * fails: block %d is a subsequence of block %d" % v
    return n


def selftest(trials=20000, seed=1):
    rng = random.Random(seed)
    bad = 0
    for t in range(trials):
        K = rng.choice([2, 3])
        p = rng.randint(1, 36)
        # mix of uniformly random strings and strings with long runs (more likely to be valid)
        if rng.random() < 0.5:
            s = "".join(rng.choice("123"[:K]) for _ in range(p))
        else:
            s = ""
            while len(s) < p:
                s += rng.choice("123"[:K]) * rng.randint(1, 9)
            s = s[:p]
        n0 = rng.randint(1, 4)
        a, b = naive_ok(s, n0), first_violation(s, n0) is None
        bad += a != b
    print("selftest: %d random sequences, %d disagreements with the naive definition" % (trials, bad))
    return bad == 0


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        sys.exit(0 if selftest() else 1)
    s = "".join(ch for ch in open(sys.argv[1]).read() if ch.isdigit())
    if sys.argv[2] == "special":
        n = check_special(s)
        print("OK: special sequence, length %d = 2n-2 with n = %d" % (len(s), n))
    else:
        n0 = int(sys.argv[2])
        v = first_violation(s, n0, True)
        if v is None:
            print("OK: length %d, property * holds from index %d" % (len(s), n0))
        else:
            print("FAIL: block %d is a subsequence of block %d" % v)
            sys.exit(2)
