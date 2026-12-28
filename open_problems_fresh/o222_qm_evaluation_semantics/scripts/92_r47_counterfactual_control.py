#!/usr/bin/env python3
"""O222 scripts/92 -- R47: B1 counterfactual control -- does the 'value of b' stay uniform across contexts?

§1.3 (docs/02): counterfactual definiteness would require the value of an unperformed reading to be
fixed and UNIFORM over all ctx. Test in the frozen machine: for state s, setting b, and prior read a,
K[s][b]  vs  K[MUL[s][hx[a]]][b]   (the state after reading a).
"""
import importlib.util, io, json, os
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); DATA=os.path.join(ROOT,'data')
s=importlib.util.spec_from_file_location('b5',os.path.join(HERE,'12_b5_budget.py')); b5=importlib.util.module_from_spec(s); s.loader.exec_module(b5)
mm,K,MUL,hx,_,_=b5.load_machine()
K=np.array(K); MUL=np.array(MUL); hx=np.array(hx)
diff=0; tot=0
nonuni=0
for st in range(120):
    for a in range(62):
        s1=MUL[st][hx[a]]
        d=(K[s1]!=K[st])
        diff+=int(d.sum()); tot+=62
print('order-dependent entries:',diff,'/',tot,'= %.4f'%(diff/tot))
res={'diff':diff,'total':tot,'frac':diff/tot}
json.dump(res,io.open(os.path.join(DATA,'92_r47_counterfactual_control.json'),'w',encoding='utf-8'),indent=1)
print('[PASS] counterfactual value NOT uniform across ctx' if diff>0 else '[FAIL]')
