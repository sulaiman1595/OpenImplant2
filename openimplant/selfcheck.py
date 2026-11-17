"""Phase 8a: a short check of an installed copy.   python -m openimplant.selfcheck

1. the versions found (Python, numpy, numba, scipy) against those the program was developed and validated with;
2. lunasrim: every file of the installed package against the list of sha256 hashes of lunasrim 1.0.0 (the frozen
   SRIM-2013 reference of this project; the list is a copy of third_party/lunasrim-1.0.0.files.sha256);
3. one short run of each engine (amorphous / TRIM physics; silicon crystal) against the numbers of the PC the program
   was validated on (openimplant/data/selfcheck.json): the hash of all ion end positions, and the mean depth so that
   the size of a difference can be seen.
A difference is reported as a difference.  "Same numbers" has only ever been shown on that one PC (Windows 11, Ryzen 7
7700): on another processor the last digits may differ, and that is not known until someone tries.
Exit code 0: everything as on the reference PC; 1: something differs (the program may still be usable; read the lines).
   python -m openimplant.selfcheck --write FILE     writes the numbers of THIS machine (used once, to make selfcheck.json)
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCE = os.path.join(HERE, 'data', 'selfcheck.json')
LUNASRIM_LIST = os.path.join(HERE, 'data', 'lunasrim-1.0.0.files.sha256')
VERSIONS = {'python': '3.13', 'numpy': '2.5.3', 'numba': '0.68.1', 'scipy': '1.18.1', 'lunasrim': '1.0.0'}


def versions():
    import numba
    import numpy
    import scipy
    from importlib.metadata import version
    return {'python': '%d.%d' % sys.version_info[:2], 'numpy': numpy.__version__, 'numba': numba.__version__, 'scipy': scipy.__version__,
            'lunasrim': version('lunasrim')}


def lunasrim_files():
    """-> (number of files listed, files that differ, files that are not there)"""
    import lunasrim
    base = os.path.dirname(os.path.dirname(os.path.abspath(lunasrim.__file__)))
    n, bad, missing = 0, [], []
    for line in open(LUNASRIM_LIST):
        h, name = line.split(None, 1)
        name = name.strip().lstrip('*')
        if not name.startswith('lunasrim/'):
            continue
        n += 1
        f = os.path.join(base, *name.split('/'))
        if not os.path.exists(f):
            missing.append(name)
        elif hashlib.sha256(open(f, 'rb').read()).hexdigest() != h:
            bad.append(name)
    return n, bad, missing


def runs():
    """two short runs with fixed seeds -> {name: {'sha256': of all ion end positions, 'mean_depth_A': ...}}"""
    import numpy as np
    from . import crystal, engine
    from .validation import cases
    out = {}
    r = engine.simulate(cases.trim_input('B', 15, [('SiO2', 100), 'Si'], 1, 7, 3000), n_ions=2000, seed=(1, 2))
    out['amorphous: B 15 keV, 100 A SiO2 on Si, 7 degrees, 2000 ions'] = r.FIN
    r = crystal.simulate_si('B', 15, tilt=0.0, twist=0.0, n_ions=640, thickness=20000, seed=(1, 2))
    out['crystal: B 15 keV along the <100> channel of silicon, 640 ions'] = r.FIN
    res = {}
    for k, F in out.items():
        F = np.ascontiguousarray(F, dtype=np.float64)
        x = F[F[:, 4] == 0, 0]
        res[k] = {'sha256': hashlib.sha256(F.tobytes()).hexdigest(), 'mean_depth_A': float(x.mean()), 'stopped': int(len(x))}
    return res


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ['--write']:
        json.dump({'made_with': versions(), 'runs': runs()}, open(argv[1], 'w', newline='\n'), indent=1)
        print('written', argv[1])
        return 0
    differs = False
    v = versions()
    for k, want in VERSIONS.items():
        ok = v[k] == want
        differs |= not ok
        print('%-9s %-8s %s' % (k, v[k], 'as validated' if ok else 'DIFFERENT from the validated %s' % want))
    n, bad, missing = lunasrim_files()
    # Found in Phase 8a: installed from PyPI, lunasrim comes without the three files of its own web page
    # (lunasrim/web/static/...), which this program does not use.  Their absence is said, and is not a difference;
    # any other missing file, and any file with another content, is.
    needed = [q for q in missing if not q.startswith('lunasrim/web/')]
    differs |= bool(bad) or bool(needed) or n == 0
    print('lunasrim files: %d of the %d files of lunasrim 1.0.0 are here and have the hashes of the reference: %s'
          % (n - len(bad) - len(missing), n, 'all the same' if not bad and not needed and n else 'DIFFERENT: %s; MISSING: %s' % (', '.join(bad) or 'none', ', '.join(needed) or 'none')))
    if missing and not needed:
        print('   not installed (files of lunasrim\'s own web page, not used by this program): ' + ', '.join(missing))
    ref = json.load(open(REFERENCE))['runs']
    print('two short runs (the first start compiles the program: this takes a minute or two) ...')
    got = runs()
    for k in ref:
        if got[k]['sha256'] == ref[k]['sha256']:
            print('  %s: same numbers as the reference PC (every ion end position)' % k)
        else:
            differs = True
            print('  %s: DIFFERENT from the reference PC: mean depth %.6f A here, %.6f A there; %d ions stopped here, %d there'
                  % (k, got[k]['mean_depth_A'], ref[k]['mean_depth_A'], got[k]['stopped'], ref[k]['stopped']))
    print('RESULT: ' + ('something DIFFERS from the reference PC (see the lines above; small differences in the last digits can come from '
                        'another processor, anything larger should not be trusted)' if differs else 'everything as on the reference PC'))
    return 1 if differs else 0


if __name__ == '__main__':
    sys.exit(main())
