#!/usr/bin/env python3
"""O222 scripts/91 -- R44: dual-edge candidate decomposition (zeros vs strict) and hybrid test."""
import importlib.util, io, json, os
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); DATA=os.path.join(ROOT,'data')
def lm(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
m=lm(os.path.join(HERE,'09_a2_rollback.py'),'a2')
axes,U,ids,types,hvec=m.load_inputs()
def dot(x,y):
    return (sum(p[0]*q[0]+5*p[1]*q[1] for p,q in zip(x,y)), sum(p[0]*q[1]+p[1]*q[0] for p,q in zip(x,y)))
G=np.array([[m.sgn(dot(U[i],U[j])) for j in range(62)] for i in range(62)])
A=np.array([[float(c[0])+float(c[1])*np.sqrt(5) for c in u] for u in U])
Ft=[i for i in range(62) if types[i]=='face']; Et=[i for i in range(62) if types[i]=='edge']
def norm(x): return x/np.linalg.norm(x)
W=A.copy()
for e in Et:
    d=sorted([(float(A[e]@A[f]),f) for f in Ft],reverse=True)
    W[e]=norm(A[d[0][1]]+A[d[1][1]])
sg=np.sign(W@W.T)
C=json.load(io.open(os.path.join(DATA,'40_candidates.json'),encoding='utf-8'))
cand=[x for x in C['candidates'] if x['r']==3][0]
vs=np.sign(np.array(cand['V'])@np.array(cand['V']).T)
res={'dual_zeros':int((sg==0).sum()),'dual_mismatch':int((sg!=vs).sum()),
     'dual_strict':int(((sg!=0)&(sg!=vs)).sum()),
     'axis_zeros':int((G==0).sum()),'axis_strict':int(((G!=0)&(G!=vs)).sum())}
Hy=G.copy(); msk=(G==0); Hy[msk]=sg[msk].astype(int)
res['hybrid_mismatch']=int((Hy!=vs).sum()); res['hybrid_zeros']=int((Hy==0).sum())
print(json.dumps(res,indent=1))
json.dump(res,io.open(os.path.join(DATA,'91_r44_dual_decomposition.json'),'w',encoding='utf-8'),indent=1)
print('[INFO] dual trades zeros for flips' if res['dual_strict']>res['axis_strict'] else '[INFO]')
