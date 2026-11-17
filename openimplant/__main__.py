"""Command line.

  python -m openimplant run TRIM.IN [-n IONS] [-t THREADS] [-o DIR] [--sequential]
      amorphous targets, TRIM (SRIM-2013) physics

  python -m openimplant amorphous ION KEV DOSE --substrate Si [--layer SiO2,100 ...] [--tilt 0 --twist 0 ...] [-o DIR]
      amorphous layers with a dose (concentration in cm^-3): a wrapper around openimplant.tcad.run (Phase 2)

  python -m openimplant ui
      a page in the browser (this computer only) for the crystal command below

  python -m openimplant crystal ION KEV DOSE --depth A [--tilt 7 --twist 30 --oxide A ...] [-o DIR]
      (100) silicon crystal with channeling and the statistical dose model (crystal.implant_si)
      a second implant into the same wafer: add --prior-damage DIR_OF_THE_FIRST --prior-rule continue|sum --seed 1 2
      --save-ions keeps the end position of every ion (ions.npz), for the mask-edge command

  python -m openimplant mask-edge RUN_DIR --opening=A,B --edge-angle D --mask-thickness T --lateral=LO,HI,STEP --depth=LO,HI,STEP
      two-dimensional map at a straight mask edge from a finished crystal run that kept its ions (mask2d.mask_edge, Phase 6b)
"""
import argparse
import json
import os

import numpy as np

from . import simulate, io


def _crystal(a):
    from . import crystal as C
    from . import progress as _progress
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
                     seed=tuple(a.seed), progress=_progress.step_writer(), **kw)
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
    fi = os.path.join(a.out, 'ions.npz')
    if a.save_ions:                                      # Phase 7b: what mask2d.mask_edge reads from a run, and enough to recognise the run
        np.savez_compressed(fi, FIN=np.asarray(F, dtype=np.float64), dose=float(r.dose), generated=np.asarray(r.generated, dtype=np.float64),
                            ion=a.ion, energy_keV=a.kev, dose_cm2=a.dose, seed=np.array(a.seed, dtype=np.int64), tilt_deg=a.tilt, twist_deg=a.twist)
        print('ion positions written to', fi, '(for the mask-edge command)')
    elif os.path.exists(fi):
        os.remove(fi)                                    # left by an earlier run into this folder: it would not belong to this run
    for name in ('mask2d.json', 'mask2d.csv', 'mask2d_lateral.csv', 'mask2d.npz'):   # a map of an earlier run in this folder: the same
        if os.path.exists(os.path.join(a.out, name)):
            os.remove(os.path.join(a.out, name))


def grid_edges(name, text):
    '''"LO,HI,STEP" (A) -> bin edges LO, LO + STEP, ..., HI; refuses anything else'''
    try:
        lo, hi, step = [float(q) for q in text.split(',')]
    except ValueError:
        raise SystemExit('%s: three numbers LO,HI,STEP in A, e.g. %s=-1000,1000,50' % (name, name))
    if not (np.isfinite(lo) and np.isfinite(hi) and np.isfinite(step)) or step <= 0 or hi <= lo:
        raise SystemExit('%s: LO,HI,STEP with LO < HI and STEP > 0, all finite' % name)
    n = (hi - lo) / step
    if abs(n - round(n)) > 1e-9 * max(1.0, n):
        raise SystemExit('%s: HI - LO must be a whole number of steps' % name)
    return lo + step * np.arange(int(round(n)) + 1)


MASK_NOTES = ['ideal mask: every ion that meets it is removed; none passes through it or is scattered out of its side wall; vertical walls; '
              'a thick mask throws the geometric shadow of the beam axis (openimplant/mask2d.py)',
              'the sideways spread of this code is checked against other simulations only (Hobler and Poetzl 1991: reach about 30 % shorter to '
              '7 % longer than theirs, mostly shorter); no measured two-dimensional profile exists for an ideal mask (VALIDATION.md, Phase 6b)']
REACH_CAUTION = ('the reach is a largest value over all depths; its error is trustworthy only where the bins at the contour hold hundreds of '
                 'ions; at the edge of the statistics the value moved by 10-20 nm with the bin size (VALIDATION.md, Phase 6b)')
MAX_CELLS = 400000        # limit of this command (memory: 20 groups of ions x cells), not physics


def _mask_edge(a):
    import types
    from . import mask2d
    fs, fi = os.path.join(a.run, 'summary.json'), os.path.join(a.run, 'ions.npz')
    if not os.path.exists(fs):
        raise SystemExit('mask-edge: no summary.json in %s (give the output folder of a crystal run)' % a.run)
    if not os.path.exists(fi):
        raise SystemExit('mask-edge: this run did not keep its ion positions (no ions.npz in %s): run the crystal command again with --save-ions' % a.run)
    with open(fs) as fh:
        s = json.load(fh)
    z = np.load(fi)
    same = (str(z['ion']) == s.get('ion') and float(z['energy_keV']) == s.get('energy_keV') and float(z['dose_cm2']) == s.get('dose_cm2')
            and [int(q) for q in z['seed']] == s.get('seed') and len(z['FIN']) == s.get('ions')
            and float(z['tilt_deg']) == s.get('tilt_deg') and float(z['twist_deg']) == s.get('twist_deg'))
    if not same:
        raise SystemExit('mask-edge: ions.npz and summary.json in %s are not from the same run' % a.run)
    try:
        op = [float(q) for q in a.opening.split(',')]
    except ValueError:
        op = []
    if len(op) != 2 or np.isnan(op[0]) or np.isnan(op[1]):
        raise SystemExit('--opening: two numbers A,B in A (the region NOT covered by the mask); -inf or inf for no mask on that side, e.g. --opening=-inf,0')
    ue, xe = grid_edges('--lateral', a.lateral), grid_edges('--depth', a.depth)
    if (len(ue) - 1) * (len(xe) - 1) > MAX_CELLS:
        raise SystemExit('mask-edge: %d x %d bins; at most %d in all (a limit of this command)' % (len(ue) - 1, len(xe) - 1, MAX_CELLS))
    if not (np.isfinite(a.edge_angle) and np.isfinite(a.mask_thickness)):
        raise SystemExit('--edge-angle and --mask-thickness: finite numbers')
    if a.level is not None and not (np.isfinite(a.level) and a.level > 0):
        raise SystemExit('--level: a concentration in cm^-3, above 0')
    res = types.SimpleNamespace(FIN=z['FIN'], dose=float(z['dose']), generated=z['generated'])
    try:
        m = mask2d.mask_edge(res, opening=(op[0], op[1]), edge_angle=a.edge_angle, mask_thickness=a.mask_thickness, lateral_edges=ue,
                             depth_edges=xe, tilt=s['tilt_deg'], twist=s['twist_deg'], lateral_damage=a.lateral_damage)
    except ValueError as e:
        raise SystemExit(str(e))
    out = a.out or a.run
    os.makedirs(out, exist_ok=True)
    fin = lambda v: None if not np.isfinite(v) else float(v)
    notes = list(MASK_NOTES)
    if m.lateral_damage == 'uniform':
        notes.append("lateral_damage 'uniform' in use: the run accumulated damage and its 1-D damage profile is taken to hold everywhere, which "
                     'over-states the damage near and under the mask edge; this mode is not validated (openimplant/mask2d.py)')
    reach = None
    if a.level is not None:
        reach = {'level_cm3': a.level, 'caution': REACH_CAUTION}
        for key, edge, side in (('under_the_mask_below_A', op[0], -1), ('under_the_mask_above_B', op[1], 1)):
            if np.isfinite(edge):
                v, e = m.reach(a.level, edge, side)
                reach[key] = {'mask_edge_A': edge, 'reach_A': fin(v), 'stderr_A': fin(e)}
    js = {'what': 'two-dimensional concentration in the cross-section perpendicular to a straight mask edge (openimplant.mask2d.mask_edge)',
          'run': a.run, 'ion': s.get('ion'), 'energy_keV': s.get('energy_keV'), 'dose_cm2': float(m.dose), 'ions': int(m.n_ions),
          'tilt_deg': s['tilt_deg'], 'twist_deg': s['twist_deg'], 'wafer': s.get('wafer'),
          'opening_A': [fin(op[0]), fin(op[1])], 'opening_after_shadow_A': [fin(m.opening[0]), fin(m.opening[1])],
          'opening_note': 'null = no mask on that side',
          'edge_angle_deg': float(a.edge_angle), 'mask_thickness_A': float(a.mask_thickness), 'lateral_damage': m.lateral_damage,
          'lateral': a.lateral, 'depth': a.depth, 'lateral_bins': len(ue) - 1, 'depth_bins': len(xe) - 1,
          'peak_concentration_cm3': float(m.conc.max()), 'reach': reach,
          'errors': 'standard errors from 20 interleaved groups of ions', 'notes': notes}
    np.savez_compressed(os.path.join(out, 'mask2d.npz'), conc=m.conc, err=m.err, lateral_dose=m.lateral_dose, lateral_dose_err=m.lateral_dose_err,
                        lateral_edges=m.lateral_edges, depth_edges=m.depth_edges, opening=np.array(m.opening, dtype=np.float64))
    with open(os.path.join(out, 'mask2d.json'), 'w', newline='\n') as fh:
        json.dump(js, fh, indent=1)
    with open(os.path.join(out, 'mask2d.csv'), 'w', newline='\n') as fh:
        fh.write('lateral_A,depth_A,concentration_cm3,stderr_cm3\n')
        for i, u in enumerate(m.u):
            for k, x in enumerate(m.x):
                fh.write('%.1f,%.1f,%.6g,%.3g\n' % (u, x, m.conc[i, k], m.err[i, k]))
    with open(os.path.join(out, 'mask2d_lateral.csv'), 'w', newline='\n') as fh:
        fh.write('lateral_A,dose_cm2,stderr_cm2\n')
        for u, d, e in zip(m.u, m.lateral_dose, m.lateral_dose_err):
            fh.write('%.1f,%.6g,%.3g\n' % (u, d, e))
    txt = lambda v: 'none' if v is None else '%.0f' % v
    print('map of %d x %d bins from %d ions' % (len(ue) - 1, len(xe) - 1, m.n_ions))
    print('  open region after the shadow of the mask (A): %s to %s' % (txt(fin(m.opening[0])), txt(fin(m.opening[1]))))
    print('  peak concentration %.3g cm^-3' % m.conc.max())
    if reach:
        for key in ('under_the_mask_below_A', 'under_the_mask_above_B'):
            if key in reach:
                q = reach[key]
                if q['reach_A'] is None:
                    print('  %.3g cm^-3 is not reached beyond the mask edge at %.0f A' % (a.level, q['mask_edge_A']))
                else:
                    print('  %.3g cm^-3 reaches %.0f A beyond the mask edge at %.0f A (error %s A)'
                          % (a.level, q['reach_A'], q['mask_edge_A'], 'not available' if q['stderr_A'] is None else '%.0f' % q['stderr_A']))
        print('  caution: ' + REACH_CAUTION)
    for t_ in notes:
        print('  note: ' + t_)
    print('written to', out, '(mask2d.json, mask2d.csv, mask2d_lateral.csv, mask2d.npz)')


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
    c.add_argument('--save-ions', dest='save_ions', action='store_true', help='also write ions.npz (end position of every ion), for the mask-edge command')
    m = sub.add_parser('mask-edge', help='two-dimensional map at a straight mask edge, from a crystal run made with --save-ions')
    m.add_argument('run', help='output folder of the crystal run (tilt, twist and dose are taken from it)')
    m.add_argument('--opening', required=True, help='A,B in A: the region NOT covered by the mask along the lateral axis; -inf / inf for no mask on that side (write --opening=-inf,0)')
    m.add_argument('--edge-angle', dest='edge_angle', type=float, required=True, help='angle between the mask edge and the primary flat, degrees ((100) wafer: 0 = edge along <110>, 45 = along <100>); a beam with twist = this angle is tilted towards increasing lateral position')
    m.add_argument('--mask-thickness', dest='mask_thickness', type=float, required=True, help='A; 0 = no shadow')
    m.add_argument('--lateral', required=True, help='LO,HI,STEP in A: lateral bins of the map (write --lateral=-1000,1000,50)')
    m.add_argument('--depth', required=True, help='LO,HI,STEP in A: depth bins of the map, from the top surface')
    m.add_argument('--lateral-damage', dest='lateral_damage', default=None, choices=('uniform',), help='needed for a run with damage: its 1-D damage profile is taken to hold everywhere (over-states the damage at the edge; not validated)')
    m.add_argument('--level', type=float, default=None, help='cm^-3: also report how far this concentration reaches under the mask')
    m.add_argument('-o', '--out', default=None, help='folder for the map (default: the run folder)')
    am = sub.add_parser('amorphous', help='implant into amorphous layers (SRIM-type physics, no channeling) with a dose: concentration in cm^-3')
    am.add_argument('ion', help='element symbol, or a molecule such as BF2 (each atom is followed with its share of the energy)')
    am.add_argument('kev', type=float, help='energy in keV')
    am.add_argument('dose', type=float, help='dose in cm^-2, e.g. 1e13')
    am.add_argument('--substrate', required=True, help='material of the bottom layer: an element (Si), a formula or a compound name of the SRIM dictionary (Si3N4, quartz)')
    am.add_argument('--layer', action='append', default=None, metavar='MATERIAL,A', help='a layer on top of the substrate, thickness in A; repeat from the surface down (--layer SiO2,100)')
    am.add_argument('--width', type=float, default=None, help='thickness of the substrate in A (default: chosen by the program from a pilot run so that all ions stop inside)')
    am.add_argument('--tilt', type=float, default=0.0)
    am.add_argument('--twist', type=float, default=0.0)
    am.add_argument('--divergence', type=float, default=0.0, help='beam divergence, degrees (standard deviation)')
    am.add_argument('--calc', type=int, default=1, choices=(1, 2, 3), help='1 = quick damage estimate (Kinchin-Pease), 2 = full cascades, 3 = monolayer steps (sputtering)')
    am.add_argument('-n', '--ions', type=int, default=20000, help='ions per atomic species')
    am.add_argument('--seed', type=int, nargs=2, default=[0, 0], metavar=('A', 'B'))
    am.add_argument('--bins', type=int, default=200, help='number of depth bins of profile.csv')
    am.add_argument('-t', '--threads', type=int, default=None)
    am.add_argument('-o', '--out', default='openimplant_out')
    u = sub.add_parser('ui', help='open the page in the browser (this computer only): fill in a crystal implant, run it, see the profile')
    u.add_argument('--port', type=int, default=8765)
    u.add_argument('--no-browser', dest='no_browser', action='store_true', help='do not open the browser; the address is printed')
    u.add_argument('--runs', default=None, help='folder for the runs started from the page (default: ui_runs)')
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.cmd == 'crystal':
        return _crystal(a)
    if a.cmd == 'amorphous':
        from .cli_amorphous import amorphous
        return amorphous(a)
    if a.cmd == 'mask-edge':
        return _mask_edge(a)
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


def entry():
    """the command `openimplant` of an installed copy (pyproject.toml): the same as python -m openimplant"""
    main()


if __name__ == '__main__':
    main()
