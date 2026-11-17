# Phase 5bn - BF2 amorphous-layer thickness at 5, 10 and 20 keV (Tian 2004, Table 2) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bl-boron-rule (the three short phases of the plan given to the user share it);
committed with the data file and the script before any run.

## Data (data/tian2004/table2_bf2_thickness.csv)
S. Tian, Nucl. Instr. Meth. B 215, 403 (2004), Table 2, column "Experiments": values QUOTED there from other papers (not
held): 5 keV 5e14 at (4, 30): 7.8 nm and 10 keV 5e14 at (4, 30): 9.2 nm (XTEM, Tamura et al.); 20 keV 1e15 at (0, 0):
30.0 nm (XTEM, Walker et al.); 35 keV 5e14 at (0, 0): 40.0 nm and 65 keV 5e14 at (1, 0): 75.0 nm (RBS, Tian et al. 1998).
Read from the text layer and checked on the page image. NEW are the three points at 5, 10, 20 keV. The 35 keV point is the
one Phase 5as had (40 nm); the 65 keV point is a second quoted value of a point Phase 5as read from a figure as 80 +- 3 nm.
Not stated: the oxide, the uncertainty of the XTEM values, the temperature.
LIMIT known beforehand: the boron atom of a 5 / 10 / 20 keV BF2 ion has 1.1 / 2.2 / 4.5 keV. The boron preset is validated
from 5 keV up (Phase 5x), so these runs are BELOW the validated range of the stopping, and model A (boron alone, with the
damage numbers of the molecule) leaves out the fluorine atoms' own range.

## Runs (thickness_low.py), as Phase 5as for comparability
implant_si('BF2', E, dose, tilt, rotation as stated, bf2_damage='bohmayr', preset 'boron_imsil', no oxide), 25,600 ions,
400 dose steps, 3 seeds; crystal depth 5 x the measured thickness (the damage profile has 100 bins over it: 4 to 38 A
per bin, i.e. about 5 % of the thickness). Thickness = deeper edge of the first region from the surface where the
defect density is at least f N_Si, for f = 0.2 (the code's criterion) and f = 0.1 (the value the ADDITION of Phase 5as
found to fit 9 of Tian's 11 points; not a published value, not the code's).
Sensitivity row, no verdict: 10 A oxide (a choice; the oxide is not stated).

## Statements fixed beforehand
- A point is FITTED if the model is within 10 % or 1 nm, whichever is larger (1 nm: a choice of this phase for the
  unstated XTEM uncertainty; at 7.8 and 9.2 nm it is the larger one).
- Count over the three NEW points for f = 0.2 (the verdict) and for f = 0.1 (reported). The two known points are listed.
- Tian's own simulator has 6.9, 12.7, 30.8 nm at the three new points (-12 %, +38 %, +3 %): listed beside ours.
- Nothing is adopted or changed.

## Disclosure
Phase 5as: with f = 0.2 the 5e14 layers at 15-65 keV were 25-49 % too thin (35 keV 5e14: 30.2 nm against 40; 65 keV
5e14: 52.5 against 80), and f = 0.1 fitted 9 of 11. So f = 0.2 is EXPECTED to be too thin here as well. No BF2 run below
15 keV exists.
