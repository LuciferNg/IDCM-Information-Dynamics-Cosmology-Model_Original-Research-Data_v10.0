#!/usr/bin/env python3
"""O227 scripts/20 -- R15: N-b -- the mechanism criterion p* = 1/sqrt2 is the LHV boundary in the
Horodecki normalisation; the frozen protocol stays at p <= 4*sqrt2/15 (gap 15/8).

Predicates (exact rational arithmetic on squares; the CHSH maximum is read from data/02_r1_results.json):
  U1  frozen CHSH max (data/02 P4b, block window, E1_all4) = 16/15
  U2  p_max := CHSH/(2*sqrt2) = 4*sqrt2/15   (squared: 32/225)
  U3  p* = 1/sqrt2  <=>  S = 2*sqrt2 p = 2 = the CHSH classical (LHV) bound  -> p* is the boundary
      in this normalisation (definitional identity, not an independent IDCM number)
  U4  p*/p_max = 15/8 exactly (squared: 225/64)
  U5  since 4*sqrt2/15 < 1/sqrt2, no frozen-domain correlation reaches the mechanism criterion
      -> N-b is a no-go inside the frozen protocol; deriving p* needs the coherence layer (door C)
Writes data/20_r15_pbound.json + logs/20_r15_pbound.out.
"""
import io
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAIMS = []


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def main():
    d = json.load(io.open(os.path.join(ROOT, 'data', '02_r1_results.json'), encoding='utf-8'))
    p4b = d['cells']['P4b']['value']['own_sweep']['block']['E1_all4']
    S = F(p4b)
    ck('U1', S == F(16, 15), 'frozen CHSH max from data/02 P4b (block, E1_all4) = %s' % str(S))

    pmax_sq = (S / 2) ** 2 / 2
    ck('U2', pmax_sq == F(4, 15) ** 2 * 2,
       'p_max = S/(2*sqrt2) ; p_max^2 = %s = (4*sqrt2/15)^2 = %s' % (pmax_sq, F(4, 15) ** 2 * 2))

    S_lhv = F(2)
    pstar_sq = (S_lhv / 2) ** 2 / 2
    ck('U3', pstar_sq == F(1, 2), 'p* = S_LHV/(2*sqrt2) with S_LHV = 2 -> p*^2 = %s = 1/2' % pstar_sq)

    ratio_sq = pstar_sq / pmax_sq
    ck('U4', ratio_sq == F(15, 8) ** 2, 'p*/p_max squared = %s = (15/8)^2' % ratio_sq)
    ck('U5', pmax_sq < pstar_sq,
       'p_max = 4*sqrt2/15 = %.5f < p* = 1/sqrt2 = %.5f -> no frozen-domain correlation reaches p*; '
       'p* is the LHV boundary in this normalisation (convention), not an independent IDCM number'
       % (float(pmax_sq) ** 0.5, float(pstar_sq) ** 0.5))

    out = {'rules': 'o227-r15-pbound-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'S_max': str(S), 'pmax_sq': str(pmax_sq), 'pstar_sq': str(pstar_sq),
                      'ratio_sq': str(ratio_sq), 'ratio': '15/8'}}
    with io.open(os.path.join(ROOT, 'data', '20_r15_pbound.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '20_r15_pbound.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R15-PBOUND: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R15-PBOUND: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
