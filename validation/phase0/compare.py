"""Compare lunasrim output files with TRIM.exe output files, line by line (byte strings),
ignoring lines that hold the calculation date/time.  usage: compare.py CASE [CASE ...]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
def lines(p):
    return open(p, 'rb').read().split(b'\r\n')
DATE = re.compile(rb'(Calc|Date|Time|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|[A-Z][a-z]{2} [A-Z][a-z]{2} +\d)', re.I)
def ref_path(case, f):
    for p in (os.path.join(HERE, 'trimexe_runs', case, f), os.path.join(HERE, 'trimexe_runs', case, 'SRIM Outputs', f)):
        if os.path.exists(p): return p
for case in sys.argv[1:]:
    out = os.path.join(HERE, 'lunasrim_runs', case, 'out')
    tot_same = tot_lines = 0; report = []
    for f in sorted(os.listdir(out)):
        rp = ref_path(case, f)
        if not rp: report.append(f'  {f}: no TRIM.exe file to compare'); continue
        a, b = lines(os.path.join(out, f)), lines(rp)
        diffs = [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y and not (DATE.search(x) and DATE.search(y))]
        n = max(len(a), len(b)); tot_lines += n; tot_same += n - len(diffs) - abs(len(a) - len(b))
        status = 'IDENTICAL' if not diffs and len(a) == len(b) else f'{len(diffs)} lines differ (lengths {len(a)} vs {len(b)})'
        report.append(f'  {f:14s} {n:6d} lines  {status}')
        for i, x, y in diffs[:2]:
            report.append(f'      line {i+1}\n        lunasrim: {x[:110]!r}\n        TRIM.exe: {y[:110]!r}')
    print(f'== {case}: {tot_same}/{tot_lines} lines identical'); print('\n'.join(report))
