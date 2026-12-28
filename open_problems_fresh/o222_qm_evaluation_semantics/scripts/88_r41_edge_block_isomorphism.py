#!/usr/bin/env python3
"""O222 scripts/88 -- R41: is the edge-block twist a relabelling (permutation x sign-switch)?"""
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
E=[i for i in range(62) if types[i]=='edge']
A=G[np.ix_(E,E)]; Bm=vs[np.ix_(E,E)]
try:
    import networkx as nx
    def cover(M):
        g=nx.Graph(); n=len(M)
        for i in range(n):
            for j in range(i+1,n):
                for si in (1,-1):
                    for sj in (1,-1):
                        if M[i,j]==si*sj: g.add_edge((i,si),(j,sj))
        return g
    iso=nx.is_isomorphic(cover(A),cover(Bm))
    print("edge block (perm x sign): isomorphic =", iso)
    res={'edge_block_isomorphic': bool(iso), 'method':'2-cover graph isomorphism (networkx)'}
except ImportError:
    print("networkx unavailable"); res={'error':'no networkx'}
json.dump(res, io.open(os.path.join(DATA,'88_r41_edge_block_isomorphism.json'),'w',encoding='utf-8'),indent=1)
print('[PASS] not a relabelling' if res.get('edge_block_isomorphic') is False else '[INFO]', res)
