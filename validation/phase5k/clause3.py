"""Phase 5k: clause 3 of the Phase 5f decision rule applied to the sensitivity rows, level by level.
Clause 3: "in every sensitivity row it still fits all DECISION and VETO curves, or fails by no more
than the default srim changes between that row and the nominal row at the same level".
Reading used here: a level passes in a row if |error| <= 10 %, or if its excess over 10 % is not
larger than |error_srim(row) - error_srim(nominal)| at that level.  Reads the compare_hobler*.json
files (unrounded depths).  usage: python validation/phase5k/clause3.py
"""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
out = open(os.path.join(here, 'clause3.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
nom = json.load(open(os.path.join(here, 'compare_hobler.json')))
for row in ('div0.5', 'tilt0.5', 'div1.0'):
    r = json.load(open(os.path.join(here, 'compare_hobler_%s.json' % row)))
    log('row %s' % row)
    for cand in ('K1_imsil', 'K2_imsil_srim'):
        fails = []; allowed = []
        for fig in ('fig1', 'fig3'):
            for kev in (15, 35, 80):
                key = '%s|%d|' % (fig, kev)
                for k, (e, es, en) in enumerate(zip(r[key + cand]['rel'], r[key + 'srim']['rel'], nom[key + 'srim']['rel'])):
                    if abs(e) > 0.10:
                        excess = abs(e) - 0.10; shift = abs(es - en)
                        (allowed if excess <= shift else fails).append('%s %d keV level %d: error %+.1f %%, excess %.1f, srim shift %.1f'
                                                                       % (fig, kev, k + 1, 100 * e, 100 * excess, 100 * shift))
        log('   %-14s %s' % (cand, 'PASSES clause 3' if not fails else 'FAILS clause 3'))
        for a in allowed:
            log('      allowed by the srim shift: ' + a)
        for f in fails:
            log('      not allowed: ' + f)
