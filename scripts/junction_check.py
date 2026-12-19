#!/usr/bin/env python3
"""Empirical check of the lifting lemmas of Friedman's Section 3 on random strong
(2n,3n,b,k,d)-sequences.  For every pair n <= i < j <= F(d-1) with x'[i..2i] a subsequence of
x'[j..2j] we record the pair of block types; the lemmas say which pairs can occur at all, and
the Main Lemma says every such pair comes with cells C_p, C_q (p<q), C_p a proper subsequence of C_q."""
import random, sys, collections
def F(n,m,i):
    a,b=n,m
    for _ in range(i-1): a,b=b,2*a+1
    return a
def sub(a,b):
    it=iter(b); return all(c in it for c in a)
def make(n,b,k,d,rng):
    N=F(2*n,3*n,d+1)-1
    x={}                                   # x'[n..N]
    for p in range(n,2*n-1): x[p]=3
    x[2*n-1]=2
    cells=[]
    for i in range(1,d+1):
        s=F(2*n,3*n,i); e=F(2*n,3*n,i+1)-1
        for p in range(s,s+b): x[p]=3
        L=e-(s+b)+1
        if i==1: c=[2]*(L-k-2)+[3]*k+[2,2]
        elif i==2: c=[2]*(L-k-1)+[3]*k+[2]
        else:
            c=[2]*L
            for q in rng.sample(range(1,L-1),k): c[q]=3
        for t,v in enumerate(c): x[s+b+t]=v
        cells.append(c)
    return x,N,cells
def typ(i,n,b,x,Fs):
    if i<2*n:
        e=2*i
        if e<=2*n+b-2: return 'IV'
        if e<=3*n-2: return 'III'
        if e<=3*n+b-2: return 'II'
        return 'I'
    # position of i inside x: in some B_p or C_p
    p=max(q for q in range(1,len(Fs)) if Fs[q]<=i)
    if i==Fs[p]: return 'B'                       # start of B_p
    if i<Fs[p]+b: return 'C'                      # inside B_p, not at start
    if i==Fs[p]+b: return 'C'                     # start of C_p
    return 'B'                                    # inside C_p
def run(n,b,k,d,seed):
    rng=random.Random(seed); x,N,cells=make(n,b,k,d,rng)
    Fs=[None]+[F(2*n,3*n,i) for i in range(1,d+2)]
    top=F(2*n,3*n,d-1)
    blk=lambda i: [x[p] for p in range(i,2*i+1)]
    cellsub=any(sub(cells[p],cells[q]) for p in range(d) for q in range(p+1,d))
    pairs=collections.Counter()
    B=[None]*(top+1)
    for i in range(n,top+1): B[i]=blk(i)
    for j in range(n+1,top+1):
        for i in range(n,j):
            if len(B[i])<=len(B[j]) and sub(B[i],B[j]): pairs[(typ(i,n,b,x,Fs),typ(j,n,b,x,Fs))]+=1
    return pairs,cellsub,sub(cells[0],cells[1])
tot=collections.Counter(); bad=0; inst=0
for (n,b,k,d) in [(31,7,2,6),(33,7,2,6),(34,7,2,5),(40,8,2,5),(44,10,3,5),(47,10,3,5)]:
    for seed in range(6):
        pairs,cellsub,c12=run(n,b,k,d,seed); inst+=1
        tot.update(pairs)
        if pairs and not cellsub: bad+=1
        assert not c12
print("instances:",inst," Main Lemma violations (embedding without any C_p in C_q):",bad)
for kx,v in sorted(tot.items()): print("  %-4s -> %-4s : %d embeddings"%(kx[0],kx[1],v))
