# Phase 5m - metric for phosphorus with the IMSIL set (fixed BEFORE the comparison with SIMS)

Written 2026-11-16 on branch phase5m-phosphorus and committed, with the code, the extracted curves
(data/cai1999p) and predisclosure.log, before any simulation of this project is compared with them.

Data: Cai, Snell, Beardmore, Groenbech-Jensen, arXiv physics/9901057 (read in full), SIMS curves read
from the PDF vector paths (validation/phase5m/extract_cai_p.py; log-axis check 0.0005-0.0012 decades).
WEAKER than the boron data of Phase 5f: the SIMS curves were digitised by Cai et al. from Wilson,
J. Appl. Phys. 60, 2797 (1986) and Schreutelkamp et al., NIM B 55, 615 (1991) (10-14 points per curve
except Figs. 1 and 2); beam divergence, native oxide and wafer temperature of the experiments are NOT
known (Cai et al. assume 1 deg, 16 A, 300 K and note that the on-axis profiles are sensitive to the
divergence).

Roles:
| Role | Curves |
|---|---|
| DECISION | on axis <100> 0/0, 1e13 cm^-2: Fig. 1 (15 keV), Fig. 2 (50 keV), Fig. 3 (100 keV) |
| VETO | Fig. 6: 100 keV, tilt 10 / rotation 15, 1e13 cm^-2 |
| Reported only | 3e13 cm^-2 curves (damage not negligible, simulated without damage): Fig. 4 (200 keV on axis), Fig. 7 (200 keV, 8/18), and the 3e13 curves of Figs. 2, 3 |

Quantity and tolerance as Phase 5f: depth where the profile falls to C_max x 10^(-k/2) (deepest
crossing; k = 1, 2, ...; a level is used only if the SIMS curve crosses it and every candidate has at
least 20 ions beyond it); a candidate FITS a curve if every used level is within +-10 % in depth.
Runs: implant_si(oxide 16 A, no damage, 300 K), 51,200 ions; crystal depth 8000 / 16000 / 26000 /
40000 A at 15 / 50 / 100 / 200 keV; rotation = twist.
Because the divergence is unknown, three rows are run for every candidate: divergence 0, 0.5 and
1.0 deg. Rule: a candidate PASSES if in at least one row it fits all three DECISION curves and the
VETO curve (the same row for all four). The row(s) are reported. A pass is a consistency statement
(there is a plausible divergence at which the calibration reproduces the data), weaker than the
boron result; nothing becomes a preset or default without the user.

Candidates:
- P1: stopping='hobler', hobler_table='imsil' for phosphorus: Herzog, Simionescu, Hobler et al.,
  ESSDERC 95 (read in full; numbers on the page image): k = 1.3 k_L, a = 0.55 a_OR (f = 0.55),
  y_nl = 0.26 eV^-0.05, q = 0.05. CALIBRATION of IMSIL (R5), fitted by its authors to their own 25 keV
  data and to published data at higher energies. S_e = k sqrt(E); the Bethe-Bloch term is < 0.2 % up
  to 200 keV for any c in the range of Hobler and Murthy's Fig. 2 (predisclosure.log).
- P2: stopping='hobler_srim', hobler_table='imsil': the same partition on the SRIM-2013 stopping (a
  construction of this code; parameters used outside the stopping they were fitted with).
- srim (default) as reference.

Disclosure (predisclosure.log; no SIMS comparison of this project's phosphorus runs yet):
- P1 random stopping against SRIM-2013: 1.26 / 1.26 / 1.13 / 1.15 at 15 / 50 / 100 / 200 keV, so P1 is
  expected SHALLOWER than srim off axis; (k/k_L) x_nl = 0.55-0.62; <100> axis / random 0.49-0.54.
- Cai et al. report for their own model: on axis good with 1 deg divergence; off axis about 25 % too
  deep (peak), attributed by them to the interatomic potential and missing inelastic loss.
- The extracted SIMS curves have been looked at (peaks and end points in extract_cai_p.log).
- For boron (Phase 5k) the same model fitted all six curves; along <110> it is 30-40 % too deep
  against Cai's data (Phase 5l, open). No <110> phosphorus data are used here.
Expected outcome: not known.
