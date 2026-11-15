"""PC re-run of Phase 0: run the installed lunasrim on the TRIM.IN of each cached TRIM.exe
case (validation/phase0/trimexe_runs) and compare its output files with the TRIM.exe files,
line by line, with the same rule as validation/phase0/compare.py (date/time lines ignored).
Outputs go to validation/pc_run/phase0/<case>/out; the cloud runs in phase0/lunasrim_runs
are not touched.  usage: python validation/pc_run/phase0_rerun.py [CASE ...]  (default: all 8)
"""
import os, sys, re, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
P0 = os.path.join(HERE, '..', 'phase0')
OUT = os.path.join(HERE, 'phase0')
DATE = re.compile(rb'(Calc|Date|Time|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|[A-Z][a-z]{2} [A-Z][a-z]{2} +\d)', re.I)


def lines(p):
    return open(p, 'rb').read().split(b'\r\n')


def ref_path(case, f):
    for p in (os.path.join(P0, 'trimexe_runs', case, f), os.path.join(P0, 'trimexe_runs', case, 'SRIM Outputs', f)):
        if os.path.exists(p):
            return p


def run(case):
    d = os.path.join(OUT, case)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    shutil.copy(os.path.join(P0, 'trimexe_runs', case, 'TRIM.IN'), d)
    t = time.time()
    p = subprocess.run([sys.executable, '-I', '-m', 'lunasrim', 'run', 'TRIM.IN', '-o', 'out', '-q'],
                       cwd=d, capture_output=True)
    return case, p.returncode, time.time() - t, p.stderr.decode(errors='replace')[-500:]


def compare(case):
    out = os.path.join(OUT, case, 'out')
    tot_same = tot_lines = 0; report = []
    for f in sorted(os.listdir(out)):
        rp = ref_path(case, f)
        if not rp:
            report.append(f'  {f}: no TRIM.exe file to compare'); continue
        a, b = lines(os.path.join(out, f)), lines(rp)
        diffs = [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y and not (DATE.search(x) and DATE.search(y))]
        n = max(len(a), len(b)); tot_lines += n; tot_same += n - len(diffs) - abs(len(a) - len(b))
        status = 'IDENTICAL' if not diffs and len(a) == len(b) else f'{len(diffs)} lines differ (lengths {len(a)} vs {len(b)})'
        report.append(f'  {f:14s} {n:6d} lines  {status}')
        for i, x, y in diffs[:2]:
            report.append(f'      line {i+1}\n        lunasrim: {x[:110]!r}\n        TRIM.exe: {y[:110]!r}')
    return tot_same, tot_lines, report


if __name__ == '__main__':
    cases = sys.argv[1:] or sorted(os.listdir(os.path.join(P0, 'trimexe_runs')))
    from lunasrim import vbmath
    print('lunasrim native x87 math:', vbmath.NATIVE, flush=True)
    with ThreadPoolExecutor(len(cases)) as ex:
        for case, rc, sec, err in ex.map(run, cases):
            print(f'run {case:14s} exit={rc} seconds={sec:.0f}' + (f'\n{err}' if rc else ''), flush=True)
    S = L = 0
    for case in cases:
        s, n, rep = compare(case); S += s; L += n
        print(f'== {case}: {s}/{n} lines identical'); print('\n'.join(rep))
    print(f'TOTAL {S}/{L} lines identical')
