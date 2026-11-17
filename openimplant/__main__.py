"""Command line.

  python -m openimplant run TRIM.IN [-n IONS] [-t THREADS] [-o DIR] [--sequential]
      amorphous targets, TRIM (SRIM-2013) physics

  python -m openimplant ui
      a page in the browser (this computer only) for the crystal command below

  python -m openimplant crystal ION KEV DOSE --depth A [--tilt 7 --twist 30 --oxide A ...] [-o DIR]
      (100) silicon crystal with channeling and the statistical dose model (crystal.implant_si)
      a second implant into the same wafer: add --prior-damage DIR_OF_THE_FIRST --prior-rule continue|sum --seed 1 2
"""
import argparse
import json
import os

import numpy as np

from . import simulate, io


def _crystal(a):
    from . import crystal as C
    kw = {}
    if a.preset:
        kw['preset'] = a.preset
    if a.stopping:
        kw['stopping'] = a.stopping
    if a.hobler_table:
        kw['hobler_table'] = a.hobler_table
    if a.temperature is not None:
        kw['temperature'] = a.temperature
    for name in ('f_rec', 'n_sat', 'rho_dechannel', 'amorphous_density', 'vacancy_sites'):
        v = getattr(a, name)
        if v is not None:
            kw[name] = v
    if a.dechanneling != 'partner':
        kw['dechanneling'] = a.dechanneling
    if a.bf2_damage:
        kw['bf2_damage'] = a.bf2_damage
    if a.wafer or a.flat:
        if not (a.wafer and a.flat):
            raise SystemExit('--wafer and --flat belong together (e.g. --wafer 110 --flat 0,0,1)')
        try:
            kw['wafer'] = a.wafer if a.wafer in ('100', '110', '111') else tuple(float(q) for q in a.wafer.split(','))
            kw['flat'] = tuple(float(q) for q in a.flat.split(','))
        except ValueError:
            raise SystemExit('--wafer: 100, 110, 111 or h,k,l; --flat: u,v,w (numbers separated by commas)')
    prior = None
    if a.prior_damage:                                   # an earlier run of this command: its damage.npz (Phase 5bf)
        import types
        if a.no_damage:
            raise SystemExit('--prior-damage cannot be combined with --no-damage')
        if not a.prior_rule:
            raise SystemExit("--prior-damage needs --prior-rule continue or --prior-rule sum")
        fz = os.path.join(a.prior_damage, 'damage.npz')
        if not os.path.exists(fz):
            raise SystemExit('--prior-damage: no damage.npz in %s (it is written by a crystal run with damage, since Phase 5bf)' % a.prior_damage)
        z = np.load(fz)
        prior_of = {'ion': str(z['ion']), 'energy_keV': float(z['energy_keV']), 'dose_cm2': float(z['dose_cm2'])}
        prior = types.SimpleNamespace(frenkel=z['frenkel'], binw=float(z['binw']), oxide=float(z['oxide']), damage_model=str(z['damage_model']))
        kw['prior_damage'] = prior
        kw['prior_rule'] = a.prior_rule
    elif a.prior_rule:
        raise SystemExit('--prior-rule belongs to --prior-damage')
    n = int(a.ions)
    if n % a.steps:
        n += a.steps - n % a.steps                      # n_ions must be a multiple of the dose steps
    r = C.implant_si(a.ion, a.kev, a.dose, tilt=a.tilt, twist=a.twist, n_ions=n, depth=a.depth, oxide=a.oxide,
                     damage=not a.no_damage, n_batches=a.steps, threads=a.threads, divergence=a.divergence, divergence_model=a.divergence_model,
                     seed=tuple(a.seed), **kw)
    F = r.FIN
    stopped = F[:, 4] == 0
    x = F[stopped, 0]
    edges = np.arange(0.0, a.oxide + a.depth + a.bin, a.bin)
    conc, err, deeper = r.concentration(edges)
    grp = np.arange(len(F)) % 20
    means = np.array([F[stopped & (grp == g), 0].mean() for g in range(20)])
    os.makedirs(a.out, exist_ok=True)
    notes = []
    if a.preset:
        notes.append('preset %s in use: an opt-in CALIBRATION, valid for its ion and the conditions it was checked for (README.md, VALIDATION.md)' % a.preset)
    elif a.stopping or a.hobler_table:
        notes.append('channel stopping option in use: a published CALIBRATION, valid for the ion and energies it was fitted for (VALIDATION.md)')
    else:
        notes.append('default srim stopping: channelled tails of on-axis implants come out too shallow (boron about 20 %; VALIDATION.md); '
                     "presets: boron_imsil, phosphorus_imsil, arsenic_weak")
    if getattr(r, 'molecule', None) == 'BF2':
        notes.append('BF2: only the boron atom is followed, at %.2f keV (%.1f %% of the energy); the dose counts boron atoms; NO fluorine profile; '
                     'the damage numbers are a CALIBRATION of another simulator; amorphous layers for BF2 come out mostly too thin with the default '
                     'criterion, by up to 49 %% (VALIDATION.md, Phases 5ar, 5as)' % (r.atom_kev, 100 * r.atom_kev / r.molecule_kev))
    if prior is not None:
        notes.append("implant sequence: starts from the damage of %s (rule '%s'); the presets as they are do not reproduce the measured "
                     'sequences (README.md, Phases 5ak, 5an); the two runs should have different --seed' % (a.prior_damage, a.prior_rule))
    if a.dechanneling != 'partner' or a.rho_dechannel is not None:
        notes.append('de-channeling option in use: not an adopted default (VALIDATION.md, Phases 5r-5x)')
    summ = {'engine': 'openimplant crystal (silicon, statistical dose model)',
            'ion': a.ion, 'energy_keV': a.kev, 'dose_cm2': a.dose, 'tilt_deg': a.tilt, 'twist_deg': a.twist, 'oxide_A': a.oxide,
            'crystal_depth_A': a.depth, 'wafer': r.info.get('wafer'), 'divergence_deg': a.divergence, 'divergence_model': a.divergence_model, 'damage': not a.no_damage, 'dose_steps': a.steps,
            'seed': [int(a.seed[0]), int(a.seed[1])], 'prior_damage': a.prior_damage, 'prior_rule': a.prior_rule,
            'prior_implant': prior_of if prior is not None else None,
            'options': {k: (v if not isinstance(v, float) else float(v)) for k, v in kw.items() if k != 'prior_damage'},
            'ions': int(len(F)), 'seconds': float(r.seconds),
            'fraction_stopped': float(stopped.mean()), 'fraction_backscattered': float((F[:, 4] == 1).mean()),
            'fraction_transmitted': float((F[:, 4] == 2).mean()),
            'mean_depth_A': {'value': float(x.mean()), 'stderr': float(means.std(ddof=1) / np.sqrt(20))},
            'depth_99_percent_A': float(np.percentile(x, 99)),
            'f_rec': r.f_rec, 'n_sat_cm3': r.n_sat,
            'amorphous_layers_A': [[float(u), float(v)] for u, v in r.amorphous_layers()] if not a.no_damage else [],
            'errors': 'standard errors from 20 interleaved groups of ions', 'notes': notes}
    with open(os.path.join(a.out, 'summary.json'), 'w', newline='\n') as fh:
        json.dump(summ, fh, indent=1)
    with open(os.path.join(a.out, 'profile.csv'), 'w', newline='\n') as fh:
        fh.write('depth_A,concentration_cm3,stderr_cm3,ions_in_or_beyond_bin\n')
        for d, c, e, k in zip(0.5 * (edges[:-1] + edges[1:]), conc, err, deeper):
            fh.write('%.1f,%.6g,%.3g,%d\n' % (d, c, e, k))
    with open(os.path.join(a.out, 'damage.csv'), 'w', newline='\n') as fh:
        fh.write('depth_A,stable_frenkel_pairs_cm3,generated_pairs_cm3\n')
        for d, c, g in zip(r.depth_grid, r.frenkel, r.generated):
            fh.write('%.1f,%.6g,%.6g\n' % (d, c, g))
    if not a.no_damage:                                  # exact damage grid, for --prior-damage of a later run
        np.savez(os.path.join(a.out, 'damage.npz'), frenkel=np.asarray(r.frenkel, dtype=float), binw=r.binw, oxide=r.oxide, damage_model=r.damage_model,
                 ion=a.ion, energy_keV=a.kev, dose_cm2=a.dose)
    elif os.path.exists(os.path.join(a.out, 'damage.npz')):
        os.remove(os.path.join(a.out, 'damage.npz'))     # a file left by an earlier run into this folder would not belong to this run
    print('%d ions in %.1f s' % (len(F), r.seconds))
    print('  stopped %.4f, backscattered %.4f, transmitted %.4f' % (summ['fraction_stopped'], summ['fraction_backscattered'], summ['fraction_transmitted']))
    print('  mean depth %.1f +- %.1f A; 99 %% of the ions shallower than %.0f A' % (x.mean(), summ['mean_depth_A']['stderr'], summ['depth_99_percent_A']))
    print('  peak concentration %.3g cm^-3 at %.0f A' % (conc.max(), 0.5 * (edges[:-1] + edges[1:])[int(np.argmax(conc))]))
    if summ['amorphous_layers_A']:
        print('  amorphous layer(s) (A): ' + ', '.join('%.0f - %.0f' % (u, v) for u, v in summ['amorphous_layers_A']))
    if summ['fraction_transmitted'] > 0.001:
        print('  WARNING: %.2f %% of the ions left through the back: increase --depth' % (100 * summ['fraction_transmitted']))
    for t in notes:
        print('  note: ' + t)
    print('written to', a.out, '(summary.json, profile.csv, damage.csv)')


def build_parser():
    """the command-line parser (also read by the browser page, webui.py, for the defaults it shows)"""
    p = argparse.ArgumentParser(prog='openimplant')
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run', help='run a TRIM.IN file with the fast engine (amorphous targets)')
    r.add_argument('trim_in')
    r.add_argument('-n', '--ions', type=int, default=None, help='number of ions (default: from TRIM.IN)')
    r.add_argument('-t', '--threads', type=int, default=None)
    r.add_argument('-o', '--out', default='openimplant_out')
    r.add_argument('--chunk', type=int, default=64)
    r.add_argument('--sequential', action='store_true',
                   help='one thread, random numbers used exactly as TRIM does')
    c = sub.add_parser('crystal', help='implant into (100) silicon: channeling and dose effects')
    c.add_argument('ion', help='B, P or As (others: give --f-rec and --n-sat, or --no-damage); BF2 with --bf2-damage bohmayr')
    c.add_argument('kev', type=float, help='energy in keV')
    c.add_argument('dose', type=float, help='dose in cm^-2, e.g. 1e13')
    c.add_argument('--depth', type=float, required=True, help='thickness of the simulated crystal in A (deeper than the deepest ion)')
    c.add_argument('--tilt', type=float, default=7.0)
    c.add_argument('--twist', type=float, default=30.0)
    c.add_argument('--oxide', type=float, default=0.0, help='amorphous SiO2 on top, A')
    c.add_argument('--divergence', type=float, default=0.0, help='beam divergence, degrees')
    c.add_argument('--divergence-model', default='gaussian', choices=['gaussian', 'cone'], help="'gaussian' (default: --divergence is a standard deviation) or 'cone' (--divergence is the half angle)")
    c.add_argument('--temperature', type=float, default=None, help='K (default 300)')
    c.add_argument('-n', '--ions', type=int, default=102400)
    c.add_argument('-t', '--threads', type=int, default=None)
    c.add_argument('-o', '--out', default='openimplant_out')
    c.add_argument('--bin', type=float, default=50.0, help='bin width of profile.csv, A')
    c.add_argument('--steps', type=int, default=400, help='dose steps of the damage model')
    c.add_argument('--no-damage', action='store_true', help='perfect crystal for every ion (low dose)')
    c.add_argument('--preset', default=None, help="named calibration: boron_imsil (boron), phosphorus_imsil (phosphorus), arsenic_weak (arsenic); see README.md for what each was checked against")
    c.add_argument('--stopping', default=None, help="srim (default), hobler, hobler_srim")
    c.add_argument('--hobler-table', dest='hobler_table', default=None, help='imsil (boron, phosphorus, arsenic); hobler1991, hobler1991_const (boron)')
    c.add_argument('--bf2-damage', dest='bf2_damage', default=None, help="for ion BF2: source of the damage numbers ('bohmayr'); only the boron atom is followed")
    c.add_argument('--f-rec', dest='f_rec', type=float, default=None)
    c.add_argument('--n-sat', dest='n_sat', type=float, default=None, help='cm^-3')
    c.add_argument('--rho-dechannel', dest='rho_dechannel', type=float, default=None, help='cm^-3 (default 2e22)')
    c.add_argument('--dechanneling', default='partner', choices=('partner', 'interstitial'))
    c.add_argument('--vacancy-sites', dest='vacancy_sites', default=None, choices=('keep', 'remove'))
    c.add_argument('--seed', type=int, nargs=2, default=[0, 0], metavar=('A', 'B'), help='random seed, two integers (default 0 0); use another one for a second implant')
    c.add_argument('--prior-damage', dest='prior_damage', default=None, help='output folder of an EARLIER crystal run into the same wafer (same --depth and --oxide): this implant starts from its damage (Phase 5ak; experimental)')
    c.add_argument('--prior-rule', dest='prior_rule', default=None, choices=('continue', 'sum'), help='how the earlier damage and the new damage combine; required with --prior-damage')
    c.add_argument('--wafer', default=None, help="wafer orientation other than the default (100): 110, 111 or a normal h,k,l (Phase 5bh); needs --flat")
    c.add_argument('--flat', default=None, help='direction parallel to the primary flat in cubic axes, u,v,w, perpendicular to the wafer normal (e.g. 0,0,1); twist is measured from it and its sign matters: at twist 0 the beam tilts towards flat x normal')
    c.add_argument('--amorphous-density', dest='amorphous_density', type=float, default=None, help='cm^-3: criterion for the amorphous layers')
    u = sub.add_parser('ui', help='open the page in the browser (this computer only): fill in a crystal implant, run it, see the profile')
    u.add_argument('--port', type=int, default=8765)
    u.add_argument('--no-browser', dest='no_browser', action='store_true', help='do not open the browser; the address is printed')
    u.add_argument('--runs', default=None, help='folder for the runs started from the page (default: ui_runs)')
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.cmd == 'crystal':
        return _crystal(a)
    if a.cmd == 'ui':
        from . import webui
        return webui.main(port=a.port, runs_dir=a.runs, open_browser=not a.no_browser)
    res = simulate(a.trim_in, n_ions=a.ions, threads=a.threads, chunk=a.chunk, sequential=a.sequential)
    io.write(res, a.out)
    s = io.summary(res)
    print('%d ions in %.2f s on %d thread(s)' % (res.n_ions, res.seconds, res.threads))
    for k, v in s['results'].items():
        print('  %-20s %12.5g +- %-10.2g %s' % (k, v['value'], v['stderr'], v['unit']))
    print('written to', a.out)


if __name__ == '__main__':
    main()
