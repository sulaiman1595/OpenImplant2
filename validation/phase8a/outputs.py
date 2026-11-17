"""Phase 8a: one fixed set of runs, made with whatever copy of openimplant the Python that runs this script finds.

It is run (1) from the repository before the change, (2) from the repository after it, (3) from a fresh install of the
small zip, (4) from a fresh pip install of the wheel, each time into its own folder; same.py then compares the folders.
usage: PYTHON validation/phase8a/outputs.py OUT_FOLDER TRIM_IN_FILE      (run it from the folder the copy is used from)
"""
import json
import os
import subprocess
import sys

out, trim_in = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
RUNS = {'run': ['run', trim_in, '-n', '2000'],
        'crystal': ['crystal', 'B', '15', '5e14', '--depth', '3000', '--tilt', '7', '--twist', '30', '--oxide', '10', '-n', '6400', '--preset', 'boron_imsil'],
        'crystal_as': ['crystal', 'As', '30', '1e13', '--depth', '2000', '--tilt', '0', '--twist', '0', '--oxide', '5', '-n', '3200', '--preset', 'arsenic_weak',
                       '--no-damage', '--save-ions'],
        'amorphous': ['amorphous', 'BF2', '30', '1e14', '--substrate', 'Si', '--layer', 'SiO2,50', '--tilt', '7', '-n', '4000', '--seed', '3', '4']}
for name, args in RUNS.items():
    p = subprocess.run([sys.executable, '-m', 'openimplant'] + args + ['-o', os.path.join(out, name)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    open(os.path.join(out, name + '.txt'), 'w', newline='\n').write(p.stdout)
    if p.returncode:
        print('FAILED:', name, p.stdout[-400:])
p = subprocess.run([sys.executable, '-m', 'openimplant', 'mask-edge', os.path.join(out, 'crystal_as'), '--opening=-500,500', '--edge-angle', '30', '--mask-thickness', '2000',
                    '--lateral=-1500,1500,50', '--depth=0,2000,50'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
open(os.path.join(out, 'mask.txt'), 'w', newline='\n').write(p.stdout)

# the only path that reads the silicon electron-density table (Phase 5g; Python only)
sys.path.insert(0, os.getcwd())                     # as "python -m" does: the copy in the current folder first, if there is one
import numpy as np                                  # noqa: E402
import openimplant                                  # noqa: E402
from openimplant import crystal as C                # noqa: E402
r = C.simulate_si('B', 15, n_ions=640, thickness=2000, stopping='density', density_correction='cai_G', density_charge='srim', seed=(1, 2))
np.save(os.path.join(out, 'density_FIN.npy'), r.FIN)
import lunasrim                                     # noqa: E402
import numba                                        # noqa: E402
import scipy                                        # noqa: E402
json.dump({'executable': sys.executable, 'openimplant': os.path.dirname(os.path.abspath(openimplant.__file__)), 'python': sys.version.split()[0], 'numpy': np.__version__, 'numba': numba.__version__,
           'scipy': scipy.__version__, 'lunasrim': os.path.dirname(os.path.abspath(lunasrim.__file__)), 'density_table': os.path.abspath(C.DENSITY_TABLE)},
          open(os.path.join(out, 'where.json'), 'w'), indent=1)
print(open(os.path.join(out, 'where.json')).read())
