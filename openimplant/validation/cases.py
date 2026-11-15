"""Gate 1 test matrix: implant cases as lunasrim TrimInput objects.

Materials and default energies are the ones of the reference package:
element data and Si3N4 from SRIM's tables (lunasrim.material), SiO2 at
2.32 g/cm3 (the 'SiO2 - quartz (ICRU-245)' entry of SRIM's compound
dictionary), displacement energies of the TRIM user interface
(lunasrim.api._DISPLACEMENT, 25 eV otherwise), lattice binding 3 eV,
surface binding = heat of sublimation.
"""
import lunasrim
from lunasrim import data_files
from lunasrim.api import _DISPLACEMENT, _LATTICE
from lunasrim.srim import Element, Ion, Layer, Target, TRIM

DENSITY = {'SiO2': 2.32}

# name: (ion, keV, [(material, width A or None = sized by a pilot run)], type, angle, window)
# type 1 = Kinchin-Pease, 2 = full cascades, 3 = monolayer steps
MATRIX = [
    # ---- Kinchin-Pease, silicon, all ions, 1 keV - 2 MeV
    ('KP_B1_Si', 'B', 1, ['Si'], 1, 0), ('KP_B10_Si', 'B', 10, ['Si'], 1, 0),
    ('KP_B100_Si', 'B', 100, ['Si'], 1, 0), ('KP_B2000_Si', 'B', 2000, ['Si'], 1, 0),
    ('KP_P30_Si', 'P', 30, ['Si'], 1, 0), ('KP_P300_Si', 'P', 300, ['Si'], 1, 0),
    ('KP_As2_Si', 'As', 2, ['Si'], 1, 0), ('KP_As50_Si_7deg', 'As', 50, ['Si'], 1, 7),
    ('KP_As500_Si', 'As', 500, ['Si'], 1, 0), ('KP_Sb100_Si', 'Sb', 100, ['Si'], 1, 0),
    ('KP_In150_Si', 'In', 150, ['Si'], 1, 0), ('KP_Ge20_Si', 'Ge', 20, ['Si'], 1, 0),
    ('KP_Si60_Si', 'Si', 60, ['Si'], 1, 0), ('KP_H5_Si', 'H', 5, ['Si'], 1, 0),
    ('KP_H200_Si', 'H', 200, ['Si'], 1, 0), ('KP_He50_Si', 'He', 50, ['Si'], 1, 0),
    ('KP_He2000_Si', 'He', 2000, ['Si'], 1, 0), ('KP_Ar100_Si', 'Ar', 100, ['Si'], 1, 0),
    ('KP_Xe300_Si', 'Xe', 300, ['Si'], 1, 0), ('KP_B30_Si_45deg', 'B', 30, ['Si'], 1, 45),
    # ---- Kinchin-Pease, other targets and layer stacks
    ('KP_As80_Ge', 'As', 80, ['Ge'], 1, 0), ('KP_B40_Ge_7deg', 'B', 40, ['Ge'], 1, 7),
    ('KP_B20_SiO2', 'B', 20, ['SiO2'], 1, 0), ('KP_As40_SiO2', 'As', 40, ['SiO2'], 1, 0),
    ('KP_P50_Si3N4', 'P', 50, ['Si3N4'], 1, 0),
    ('KP_B15_SiO2_Si', 'B', 15, [('SiO2', 100), 'Si'], 1, 0),
    ('KP_P100_SiO2_Si_7deg', 'P', 100, [('SiO2', 200), 'Si'], 1, 7),
    ('KP_B100_W_SiO2_Si', 'B', 100, [('W', 300), ('SiO2', 100), 'Si'], 1, 0),
    ('KP_As150_W_SiO2_Si', 'As', 150, [('W', 100), ('SiO2', 100), 'Si'], 1, 0),
    # ---- full cascades
    ('FC_B5_Si', 'B', 5, ['Si'], 2, 0), ('FC_As10_Si_7deg', 'As', 10, ['Si'], 2, 7),
    ('FC_P20_Si', 'P', 20, ['Si'], 2, 0), ('FC_Sb30_Si', 'Sb', 30, ['Si'], 2, 0),
    ('FC_He10_Si', 'He', 10, ['Si'], 2, 0), ('FC_Xe50_Si', 'Xe', 50, ['Si'], 2, 0),
    ('FC_B200_Si', 'B', 200, ['Si'], 2, 0), ('FC_Ar20_Ge', 'Ar', 20, ['Ge'], 2, 0),
    ('FC_B30_SiO2', 'B', 30, ['SiO2'], 2, 0), ('FC_Si15_Si3N4', 'Si', 15, ['Si3N4'], 2, 0),
    ('FC_As40_SiO2_Si_45deg', 'As', 40, [('SiO2', 100), 'Si'], 2, 45),
    ('FC_As100_W_SiO2_Si', 'As', 100, [('W', 100), ('SiO2', 100), 'Si'], 2, 0),
    # ---- monolayer collision steps (sputtering)
    ('ML_Ar1_Si', 'Ar', 1, ['Si'], 3, 0), ('ML_Ar2_Si_45deg', 'Ar', 2, ['Si'], 3, 45),
    ('ML_As3_Si_7deg', 'As', 3, ['Si'], 3, 7), ('ML_Xe5_Ge', 'Xe', 5, ['Ge'], 3, 0),
    ('ML_B1_SiO2', 'B', 1, ['SiO2'], 3, 0), ('ML_Ar0p5_W', 'Ar', 0.5, ['W'], 3, 0),
]


def _layer(name, width):
    mat = lunasrim.material(name, DENSITY.get(name))
    els = {}
    for z, st, m in mat.elements:
        els[Element(z, m)] = {'stoich': st, 'E_d': _DISPLACEMENT.get(z, 25), 'lattice': _LATTICE,
                              'surface': data_files.atomdata(z).heat_sublimation}
    return Layer(els, density=mat.density, width=width, phase=mat.phase, name=name,
                 bragg_correction=mat.correction)


def trim_input(ion, kev, layers, calc, angle, last_width, n_ions=1000, seed=0):
    """layers: list of 'name' or ('name', width); the last (open) one gets last_width"""
    ls = []
    for i, l in enumerate(layers):
        if isinstance(l, tuple):
            ls.append(_layer(l[0], l[1]))
        else:
            ls.append(_layer(l, last_width))
    z1, m1 = lunasrim.resolve_ion(ion)
    t = TRIM(Target(ls), Ion(z1, energy=kev * 1000.0, mass=m1), number_ions=n_ions, calculation=calc,
             angle_ions=angle, random_seed=seed, description='%s %g keV' % (ion, kev))
    return t.trim_input()


def nice_width(x):
    """round up to 2 significant digits"""
    import math
    if x <= 0:
        return 100.0
    p = 10 ** (math.floor(math.log10(x)) - 1)
    return float(math.ceil(x / p) * p)
