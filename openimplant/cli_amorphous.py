"""Phase 7c: the command `python -m openimplant amorphous ...` (criteria: validation/phase7c/METRIC.md).

A thin wrapper around openimplant.tcad.run (Phase 2): amorphous layers, TRIM / SRIM-2013 physics, a dose, one implant.
It adds no physics and no parameter: the target is built by validation/cases.trim_input exactly as in Gate 1 and in
tcad.run, and every value in use (densities, the three energies per element, the substrate width) is written out.
"""
import json
import os

import numpy as np

GATE1_MATERIALS = ('Si', 'Ge', 'SiO2', 'Si3N4', 'W')        # the targets compared with lunasrim in Gate 1 (validation/cases.py)
OTHER_ENGINE_FILES = ('damage.csv', 'damage.npz', 'ions.npz', 'mask2d.json', 'mask2d.csv', 'mask2d_lateral.csv', 'mask2d.npz')


def structure_of(a):
    """--layer M,A ... --substrate M  ->  the structure list of tcad.run; refusals as plain sentences"""
    st = []
    for text in a.layer or []:
        p = text.split(',')
        if len(p) != 2 or not p[0].strip():
            raise SystemExit('--layer: MATERIAL,THICKNESS in A, e.g. --layer SiO2,100 (got %r)' % text)
        try:
            w = float(p[1])
        except ValueError:
            raise SystemExit('--layer %s: the thickness must be a number (A)' % text)
        if not (np.isfinite(w) and w > 0):
            raise SystemExit('--layer %s: the thickness must be larger than 0' % text)
        st.append((p[0].strip(), w))
    return st + [a.substrate.strip()]


def amorphous(a):
    import lunasrim
    from . import tcad
    from .validation import cases
    st = structure_of(a)
    if a.width is not None and not (np.isfinite(a.width) and a.width > 0):
        raise SystemExit('--width: larger than 0 (A)')
    if not (np.isfinite(a.kev) and a.kev > 0 and np.isfinite(a.dose) and a.dose > 0):
        raise SystemExit('energy and dose must be larger than 0')
    if a.ions < 20 or a.bins < 1:
        raise SystemExit('-n: at least 20 ions (the errors come from 20 groups); --bins: at least 1')
    try:                                                  # the sentences of lunasrim / tcad for an unknown ion or material
        for l in st:
            cases._layer(l[0] if isinstance(l, tuple) else l, 1.0)
        for sym in tcad.parse_species(a.ion):
            lunasrim.resolve_ion(sym)
    except (ValueError, KeyError) as e:
        raise SystemExit('amorphous: %s' % (e.args[0] if e.args else e))
    imp = tcad.Implant(a.ion, a.kev, a.dose, tilt=a.tilt, twist=a.twist, divergence=a.divergence)
    from . import progress as _progress
    r = tcad.run(st, imp, n_ions=a.ions, calc=a.calc, width=a.width, threads=a.threads, seed=tuple(a.seed), progress=_progress.stage_writer())
    ti = r.components[0].result.target.ti                 # the target description that was actually used
    edges = r.edges(a.bins)
    notes = ['amorphous target, TRIM / SRIM-2013 physics: no channeling and no dose (damage build-up) effect; in crystalline silicon real '
             'profiles reach deeper (use the crystal command)',
             'target atom energies in use are those of lunasrim.api (its values for the TRIM set-up window), not read from a SRIM file: '
             + '; '.join('%s: displacement %g eV, lattice binding %g eV, surface binding %g eV' % (e.symbol, d, la, s)
                         for e, d, la, s in zip(ti.elements, ti.ed, ti.lattice, ti.surface))
             + '. A surface binding of 0 eV is replaced by 4 eV in the engine (the rule of TRIM for a missing value). These energies do '
             'not change where the ions stop (checked: identical end positions). They differ from an example file of SRIM (silicon: lattice '
             'binding 2 eV; oxygen: surface binding 2 eV); in the test case (As 50 keV, SiO2 on Si, full cascades) that file gave 2.4 % more '
             'vacancies and 45 % more sputtering (validation/phase7c/binding_energies_split.log): do not take sputtering yields from here',
             'densities in use (g/cm3): ' + ', '.join('%s %.4g' % (l.name, l.density) for l in ti.layers)
             + ' (elements and dictionary compounds: lunasrim\'s tables; SiO2: 2.32, the choice of openimplant/validation/cases.py)',
             'substrate thickness %g A: %s' % (r.width, 'as given' if a.width is not None else
                                               'chosen by the program from a pilot run of 2000 ions (tcad.run)')]
    other = sorted({(l[0] if isinstance(l, tuple) else l) for l in st} - set(GATE1_MATERIALS))
    if other:
        notes.append('not compared with the reference in Gate 1: %s (compared there: %s); the same code runs, the comparison was not made'
                     % (', '.join(other), ', '.join(GATE1_MATERIALS)))
    comps = []
    for c in r.components:
        m = c.moments()
        comps.append({'symbol': c.symbol, 'atoms_per_ion': int(c.atoms), 'energy_keV_per_atom': float(c.energy_kev), 'dose_cm2': float(c.dose),
                      'ions': int(len(c.result.FIN)), 'seconds': float(c.result.seconds),
                      'moments': {k: {'value': float(v[0]), 'stderr': float(v[1])} for k, v in m.items()}})
    worst = max(q['moments']['transmitted_fraction']['value'] for q in comps)
    if worst > 0.001:
        notes.append('WARNING: %.2f %% of the ions left through the back: increase --width' % (100 * worst))
    summ = {'engine': 'openimplant amorphous (TRIM / SRIM-2013 physics; tcad.run)', 'kind': 'amorphous',
            'ion': a.ion, 'energy_keV': a.kev, 'dose_cm2': a.dose, 'tilt_deg': a.tilt, 'twist_deg': a.twist, 'divergence_deg': a.divergence,
            'calculation_type': a.calc, 'structure': [[l[0], l[1]] if isinstance(l, tuple) else [l, float(r.width)] for l in st],
            'substrate_width_A': float(r.width), 'substrate_width_given': a.width is not None,
            'seed': [int(a.seed[0]), int(a.seed[1])], 'ions': int(a.ions), 'seconds': float(sum(q['seconds'] for q in comps)),
            'species': comps, 'batches_for_errors': 20,
            'target_atoms': [{'symbol': e.symbol, 'displacement_eV': float(d), 'lattice_binding_eV': float(la), 'surface_binding_eV': float(s)}
                             for e, d, la, s in zip(ti.elements, ti.ed, ti.lattice, ti.surface)],
            'layers': [{'name': l.name, 'width_A': float(l.width), 'density_g_cm3': float(l.density)} for l in ti.layers],
            'errors': 'standard errors from 20 groups of ions (moments: delete-one-group jackknife)', 'notes': notes}
    os.makedirs(a.out, exist_ok=True)
    for name in OTHER_ENGINE_FILES:                       # files of a crystal run in this folder would not belong to this run
        if os.path.exists(os.path.join(a.out, name)):
            os.remove(os.path.join(a.out, name))
    with open(os.path.join(a.out, 'summary.json'), 'w', newline='\n') as fh:
        json.dump(summ, fh, indent=1)
    cols, head = [0.5 * (edges[1:] + edges[:-1])], ['depth_A']
    for s in r.species():
        _, c, e = r.concentration(s, edges)
        cols += [c, e]
        head += ['%s_cm3' % s, '%s_stderr_cm3' % s]
    with open(os.path.join(a.out, 'profile.csv'), 'w', newline='\n') as fh:
        fh.write(','.join(head) + '\n')
        for row in np.array(cols).T:
            fh.write(','.join('%.6g' % q for q in row) + '\n')
    d, v, e = r.vacancies()
    with open(os.path.join(a.out, 'vacancies.csv'), 'w', newline='\n') as fh:
        fh.write('depth_A,vacancies_cm3,stderr_cm3\n')
        for row in zip(d, v, e):
            fh.write('%.6g,%.6g,%.6g\n' % row)
    print('%d ions per species in %.1f s' % (a.ions, summ['seconds']))
    for q in comps:
        m = q['moments']
        print('  %s (%.4g keV per atom, %.3g atoms per cm^2): mean depth %.1f +- %.1f A, straggling %.1f +- %.1f A; stopped %.4f, '
              'backscattered %.4f, transmitted %.4f' % (q['symbol'], q['energy_keV_per_atom'], q['dose_cm2'], m['Rp_A']['value'], m['Rp_A']['stderr'],
                                                         m['sigma_A']['value'], m['sigma_A']['stderr'], m['stopped_fraction']['value'],
                                                         m['backscattered_fraction']['value'], m['transmitted_fraction']['value']))
    for t in notes:
        print('  note: ' + t)
    print('written to', a.out, '(summary.json, profile.csv, vacancies.csv)')
