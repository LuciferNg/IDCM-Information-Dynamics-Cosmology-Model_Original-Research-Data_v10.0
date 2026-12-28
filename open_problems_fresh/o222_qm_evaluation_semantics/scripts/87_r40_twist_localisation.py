#!/usr/bin/env python3
"""O222 scripts/87 -- R40: localise the vsign-vs-axisGram twist -- it lives on the 30 edge axes only."""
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
C=json.load(io.open(os.path.join(DATA,'40_candidates.json'),encoding='utf-8'))
cand=[x for x in C['candidates'] if x['r']==3][0]
vs=np.sign(np.array(cand['V'])@np.array(cand['V']).T)
mm=(G!=vs)
ts=sorted(set(types)); tab={}
for a in ts:
    for b in ts:
        ia=[i for i in range(62) if types[i]==a]; ib=[j for j in range(62) if types[j]==b]
        tab[a+'|'+b]=int(mm[np.ix_(ia,ib)].sum())
nonedge=[i for i in range(62) if types[i]!='edge']
ne_bad=int(mm[np.ix_(nonedge,nonedge)].sum())
edges=[i for i in range(62) if types[i]=='edge']
# cocycle attempt on edges
eps={edges[0]:1}
for i in edges:
    if i in eps: continue
    pass
changed=True
while changed:
    changed=False
    for i in edges:
        if i not in eps: continue
        for j in edges:
            if j not in eps:
                eps[j]=int(round(vs[i,j]*G[i,j]*eps[i])); changed=True
cocycle=all(int(eps[i]*eps[j]*G[i,j])==int(vs[i,j]) for i in edges for j in edges)
print(json.dumps({'type_pair_mismatch':tab,'nonedge_block_mismatch':ne_bad,'nonedge_pairs':len(nonedge)**2,'edge_cocycle_exists':bool(cocycle)},indent=1))
print('[PASS] twist localised to edge (non-edge block 0/%d)'%(len(nonedge)**2) if ne_bad==0 else '[FAIL]')
print('[PASS] edge sign-cocycle refuted' if not cocycle else '[FAIL] cocycle exists')
json.dump({'type_pair_mismatch':tab,'nonedge_block_mismatch':ne_bad,'nonedge_pairs':len(nonedge)**2,'edge_cocycle_exists':bool(cocycle)},
          io.open(os.path.join(DATA,'87_r40_twist_localisation.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
