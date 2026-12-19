#!/usr/bin/env python3
"""Write the run-length displays and stage tables used by paper/friedman-n3-note.tex
directly from the data files, so that the paper cannot drift from the data."""
import itertools, hashlib, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..')
def runs(s): return [(c, len(list(g))) for c, g in itertools.groupby(s)]
def rle_tex(s):
    return ' '.join('$%s%s$' % (c, '^{%d}' % n if n > 1 else '') for c, n in runs(s))
def word_tex(rs):
    return r'\,'.join('%s%s' % (c, '^{%d}' % n if n > 1 else '') for c, n in rs)
def stages(s, longletter, first):
    """Split after the start into (separator, long run) pairs; `first` = index of the first long run."""
    rs = runs(s); out = []; i = first
    start = rs[:first]
    # a long run is a run of `longletter` at least as long as everything before it / 4
    pos = sum(n for _, n in start); sep = []
    for c, n in rs[first:]:
        if c == longletter and n >= max(8, pos // 4):
            out.append((sep, n)); sep = []
        else:
            sep.append((c, n))
        pos += n
    return start, out, sep
out = {}
for name in ['m4_1310741', 'm4_393219', 'm4_245779', 'special_245772']:
    s = open(os.path.join(root, 'data', name + '.txt')).read().strip()
    key = name.replace('_', '').replace('4', 'four', 1) if name.startswith('m4') else name.replace('_', '')
    out[name] = (s, rle_tex(s), hashlib.sha256(s.encode()).hexdigest())
with open(os.path.join(root, 'paper', 'fragments.tex'), 'w') as f:
    for name, macro in [('m4_1310741', 'seqA'), ('m4_393219', 'seqB'), ('m4_245779', 'seqC'), ('special_245772', 'seqS')]:
        s, tex, h = out[name]
        f.write('\\newcommand{\\%s}{%s}\n' % (macro, tex))
        f.write('\\newcommand{\\%shash}{\\texttt{%s}\\\\\\texttt{%s}}\n' % (macro, h[:32], h[32:]))
        f.write('\\newcommand{\\%sruns}{%d}\n' % (macro, len(runs(s))))
    # stage table for the special sequence (long letter 3) and for the m(4) record (long letter 0)
    s = out['special_245772'][0]; rs = runs(s)
    first = next(i for i, (c, n) in enumerate(rs) if c == '3' and n == 22)
    start, st, tail = stages(s, '3', first)
    f.write('\\newcommand{\\specialstart}{$%s$}\n' % word_tex(start[:-0] if False else rs[:first-3]))
    rows = []
    sep = rs[first-3:first]
    body = rs[first:]
    cur = sep; t = 1
    for c, n in body:
        if c == '3' and n >= 22 and n > sum(m for _, m in cur):
            rows.append('%d & $%s$ & %d \\\\' % (t, word_tex(cur), n)); cur = []; t += 1
        else:
            cur.append((c, n))
    f.write('\\newcommand{\\specialrows}{%s}\n' % '\n'.join(rows))
    s = out['m4_1310741'][0]; rs = runs(s)
    first = next(i for i, (c, n) in enumerate(rs) if c == '1' and n == 14)
    f.write('\\newcommand{\\recordstart}{$%s$}\n' % word_tex(rs[:first]))
    rows = []; body = rs[first:]
    for t in range(0, len(body) - 1, 2):
        (c1, k), (c0, r) = body[t], body[t+1]
        if c1 == '1' and c0 == '0' and k <= 14 and t // 2 < 14:
            rows.append('%d & $1^{%d}$ & %d \\\\' % (t // 2 + 1, k, r))
        else:
            f.write('\\newcommand{\\recordtail}{$%s$}\n' % word_tex(body[t:])); break
    f.write('\\newcommand{\\recordrows}{%s}\n' % '\n'.join(rows))
print(open(os.path.join(root, 'paper', 'fragments.tex')).read()[-2600:])
