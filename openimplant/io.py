"""Output files of a run: every number is written with its standard error
(from the scatter of 20 batches of ions)."""
import csv
import json
import os

import numpy as np

SCALARS = ('range', 'straggling', 'lateral', 'lateral_straggling', 'radial', 'radial_straggling',
           'vacancies', 'displacements', 'replacements', 'interstitials', 'sputtered',
           'backscattered', 'transmitted')
UNITS = {'range': 'A', 'straggling': 'A', 'lateral': 'A', 'lateral_straggling': 'A', 'radial': 'A',
         'radial_straggling': 'A', 'vacancies': '/ion', 'displacements': '/ion', 'replacements': '/ion',
         'interstitials': '/ion', 'sputtered': 'atoms/ion', 'backscattered': 'fraction',
         'transmitted': 'fraction'}


def summary(res, nb=20):
    ti = res.target.ti
    out = {'engine': 'openimplant fast (TRIM/SRIM-2013 physics, port of lunasrim 1.0.0)',
           'ion_z': ti.ion_z, 'ion_mass': ti.ion_mass, 'energy_keV': ti.energy, 'angle_deg': ti.angle,
           'calculation_type': ti.cascade, 'ions': res.n_ions, 'threads': res.threads,
           'seconds': res.seconds, 'batches_for_errors': min(nb, res.T.shape[0]), 'results': {}}
    for k in SCALARS:
        v, e = res.scalar(k, nb)
        out['results'][k] = {'value': float(v), 'stderr': float(e), 'unit': UNITS[k]}
    out['energy_eV_per_ion'] = {k: float(v) for k, v in res.totals().items()}
    return out


def write(res, directory, nb=20):
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, 'summary.json'), 'w') as fh:
        json.dump(summary(res, nb), fh, indent=1)
    rows = res.rows()
    cols = [res.depth]
    head = ['depth_A']
    for name, row in rows.items():
        m, e = res.profile(row, nb)
        cols += [m, e]
        head += [name + '_per_A_ion', name + '_stderr']
    with open(os.path.join(directory, 'profiles.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(head)
        for r in np.array(cols).T:
            w.writerow(['%.6g' % v for v in r])
    np.savetxt(os.path.join(directory, 'ions.csv'), res.FIN, delimiter=',', fmt='%.6g',
               header='x_A,y_A,z_A,E_eV,status(0 stopped,1 backscattered,2 transmitted)', comments='')
