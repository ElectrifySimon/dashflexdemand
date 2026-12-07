#!/usr/bin/env python3
"""Regression checks for the shipped Australia country file.

Verifies the numbers the tool shows against the figures in the CSIRO report.
Run from this folder: python3 selftest.py
"""
import json, sys

AU = json.load(open('countries/australia-2026.json'))
RECS = AU['records']

def cum_below(recs, key, threshold):
    total = 0.0
    for r in recs:
        v = r.get(key, [None, None, None])[1]
        if v is not None and v <= threshold:
            total += v_axis(r)
    return total

def v_axis(r):
    return (r.get('cap') or [0, 0, 0])[1] or 0

checks = []

def check(label, got, want, tol):
    ok = abs(got - want) <= tol
    checks.append((ok, label, got, want))
    return ok

p50 = [r for r in RECS if r['poa'] == 50]
p7884 = [r for r in RECS if r['poa'] == 7884]

check('records', len(RECS), 128, 0)
check('top 50 h, total capacity MW', sum(v_axis(r) for r in p50), 14779, 5)
check('top 50 h, capacity below $23.20', cum_below(p50, 'lcodf', 23.20), 14212, 30)
check('top 50 h, capacity below $5.22', cum_below(p50, 'lcodf', 5.22), 8216, 60)
check('bulk energy, total energy GWh', sum((r.get('energy') or [0,0,0])[1] or 0 for r in p7884), 12155, 5)

gwh = sum(((r.get('energy') or [0,0,0])[1] or 0) for r in p7884 if (r.get('lcodf') or [0,0,0])[1] is not None and r['lcodf'][1] <= 0.30)
check('bulk energy, energy below $0.30 GWh', gwh, 8501, 20)

# every period has 32 measures
for p in (50, 500, 1825, 7884):
    check(f'measures in period {p}', len([r for r in RECS if r['poa'] == p]), 32, 0)

# no record silently missing costs
missing = [r['measure'] for r in RECS if not (r.get('lcodf') or [None,None,None])[1]]
check('records missing LCODF', len(missing), 0, 0)
missing2 = [r['measure'] for r in RECS if not (r.get('lcodt') or [None,None,None])[1]]
check('records missing LCODT', len(missing2), 0, 0)

fails = [c for c in checks if not c[0]]
for ok, label, got, want in checks:
    print(('PASS ' if ok else 'FAIL ') + f'{label}: {got:.1f} (expected about {want})')
print()
print(f'{len(checks)-len(fails)} of {len(checks)} checks pass')
sys.exit(1 if fails else 0)
