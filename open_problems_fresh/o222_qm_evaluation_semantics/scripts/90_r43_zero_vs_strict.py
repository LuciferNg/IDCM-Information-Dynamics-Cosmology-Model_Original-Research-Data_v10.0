#!/usr/bin/env python3
"""O222 scripts/90 -- R43: recalibrate R40 -- 790 'mismatch' = 600 exact zeros + 190 strict sign flips."""
import importlib.util, io, json, os
import numpy as np
from collections import Counter
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); DATA=os.path.join(ROOT,'data')
def lm(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
m=lm(os.path.join(HERE,'09_a2_rollback.py'),'a2')
axes,U,ids,types,hvec=m.load_inputs()
def dot(x,y):
    return (sum(p[0]*q[0]+5*p[1]*q[1] for p,q in zip(x,y)), sum(p[0]*q[1]+p[1]*q[0] for p,q in zip(x,y)))
G=np.array([[m.sgn(dot(U[i],U[j])) for j in range(62)] for i in range(62)])
C=json.load(io.open(os.path.join(DATA,'40_candidates.json'),encoding='utf-8'))
cand=[x for x in C['candidates'] if x['r']==3][0]
vs=np.sign(np.array(cand['V'])@np.array(cand['V']).T)
zeros=int((G==0).sum()); mm=int((G!=vs).sum())
strict=int(((G!=0)&(G!=vs)).sum())
nz=3844-zeros; agree_nz=int((G==vs).sum())
print('zeros',zeros,'mismatch_total',mm,'strict_flips',strict,'nonzero_pairs',nz,'agree_on_nonzero',agree_nz,'rate',agree_nz/nz)
zt=Counter((types[i],types[j]) for i in range(62) for j in range(62) if G[i,j]==0)
st=Counter((types[i],types[j]) for i in range(62) for j in range(62) if G[i,j]!=0 and G[i,j]!=vs[i,j])
print(dict(zt)); print(dict(st))
json.dump({'zeros':zeros,'mismatch_total':mm,'strict_flips':strict,'nonzero_pairs':nz,'agree_on_nonzero':agree_nz,
 'rate_nonzero':agree_nz/nz,'zero_by_type':{'|'.join(k):v for k,v in zt.items()},'strict_by_type':{'|'.join(k):v for k,v in st.items()}},
 io.open(os.path.join(DATA,'90_r43_zero_vs_strict.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
