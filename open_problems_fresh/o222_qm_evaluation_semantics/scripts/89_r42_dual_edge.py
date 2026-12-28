#!/usr/bin/env python3
"""O222 scripts/89 -- R42: edge twist candidate -- 'dual edge' direction (midpoint of the two adjacent face normals)."""
import importlib.util, io, json, os
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); DATA=os.path.join(ROOT,'data')
def lm(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
m=lm(os.path.join(HERE,'09_a2_rollback.py'),'a2')
axes,U,ids,types,hvec=m.load_inputs()
A=np.array([[float(c[0])+float(c[1])*np.sqrt(5) for c in u] for u in U])
Ft=[i for i in range(62) if types[i]=='face']; Et=[i for i in range(62) if types[i]=='edge']
C=json.load(io.open(os.path.join(DATA,'40_candidates.json'),encoding='utf-8'))
cand=[x for x in C['candidates'] if x['r']==3][0]
vs=np.sign(np.array(cand['V'])@np.array(cand['V']).T)
def norm(x): return x/np.linalg.norm(x)
W=A.copy()
for e in Et:
    d=sorted([(float(A[e]@A[f]),f) for f in Ft], reverse=True)
    W[e]=norm(A[d[0][1]]+A[d[1][1]])
S=np.sign(W@W.T)
res={'agree':float((S==vs).mean()),'mismatch':int((S!=vs).sum()),'baseline_axis':784/3838}
print(res)
json.dump(res, io.open(os.path.join(DATA,'89_r42_dual_edge.json'),'w',encoding='utf-8'),indent=1)
print('[INFO] not identity' if res['mismatch']>0 else '[PASS] IDENTITY')
