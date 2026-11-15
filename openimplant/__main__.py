"""python -m openimplant run TRIM.IN [-n IONS] [-t THREADS] [-o DIR] [--sequential]"""
import argparse
import json

from . import simulate, io


def main(argv=None):
    p = argparse.ArgumentParser(prog='openimplant')
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run', help='run a TRIM.IN file with the fast engine')
    r.add_argument('trim_in')
    r.add_argument('-n', '--ions', type=int, default=None, help='number of ions (default: from TRIM.IN)')
    r.add_argument('-t', '--threads', type=int, default=None)
    r.add_argument('-o', '--out', default='openimplant_out')
    r.add_argument('--chunk', type=int, default=64)
    r.add_argument('--sequential', action='store_true',
                   help='one thread, random numbers used exactly as TRIM does')
    a = p.parse_args(argv)
    res = simulate(a.trim_in, n_ions=a.ions, threads=a.threads, chunk=a.chunk, sequential=a.sequential)
    io.write(res, a.out)
    s = io.summary(res)
    print('%d ions in %.2f s on %d thread(s)' % (res.n_ions, res.seconds, res.threads))
    for k, v in s['results'].items():
        print('  %-20s %12.5g +- %-10.2g %s' % (k, v['value'], v['stderr'], v['unit']))
    print('written to', a.out)


if __name__ == '__main__':
    main()
