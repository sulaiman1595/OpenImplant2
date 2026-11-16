# Phase 5ay - BF2 35 keV dose series at 0 / 0 and 8 / 30 (Gupta et al. 1992, Fig. 3a) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ay-gupta-bf2-dose; committed with the data, the digitiser and the comparison
script before any simulation of this phase. Continues the plan in CONTINUE.md (the user said to go on).

## Source and stated conditions
P. Gupta et al., Mat. Res. Soc. Symp. Proc. 235, 203-209 (1992), read in full (text) on 2026-11-16; supplied by the user.
STATED for these wafers: (100) Si, "bare (with a thin native oxide - 1 nm thick)"; Eaton NV6200; half-angle beam
divergence "approximately 0.5 deg"; wafer cooling temperature -20 C; SIMS (CAMECA IMS-3f, O2+ at 3 keV per O atom);
"The accuracy of the concentrations calculated is better than 50 %"; depth from a profilometer, "accurate to within 10 %".
The implanter scans electrostatically, so the angles vary across a wafer; the authors "used this variation of the implant
angles over the wafer to advantage by choosing the nominal tilt and rotation angles ... such that the practical range of
the angle space ... is covered" with six wafers per dose / energy: the angles in the figures are therefore the effective
angles at the place of the SIMS crater, as characterised by the authors (not checked further here).
Rotation 0 = {110} planes = this code's twist (Yang et al. 1992, same group).

## Data (digitise_gupta.py, digitise_gupta.log, data/gupta1992/fig3a_crossings.csv, runs/overlay_fig3a.png inspected)
Fig. 3(a): boron SIMS for BF2 35 keV at 1e13, 1e14, 8e15 cm^-2; solid = tilt 0 / rotation 0, dotted = 8 / 30.
Read: the depth at which a curve falls through half-decade levels, 19 crossings. The levels were chosen from the measured
figure alone, before any simulation: left out are levels inside the label circles, levels in the SIMS noise (below about
10^17.5-10^18 for 8e15, below 1e17 elsewhere) and 1e17 for the two 0 / 0 curves of 1e13 and 1e14 (they run together).
The 8e15 dotted curve lies under the solid one above about 10^18.6: there it is ONE curve (counted once, as 0 / 0).
One reading (1e14, 8 / 30, 10^17.5) is hidden under a solid curve: bracket of +-59 A. Assignment of crossings to curves by
eye on enlarged crops; overlay inspected: every mark on its curve. Depth origin uncertain by about 14 A (frame edge
against the tick fit). Maxima of the three 0 / 0 curves: 2.1e21, 1.6e19, 1.2e18 cm^-3.
| curve | levels (log10) and depths (A) |
|---|---|
| 8e15, 0 / 0 (and 8 / 30 above 10^18.6) | 20.5: 652; 20: 749; 19.5: 836; 19: 929; 18.5: 1051; 18: 1302 |
| 8e15, 8 / 30 | 18.5: 1025; 18: 1163 |
| 1e14, 0 / 0 | 18.5: 781; 18: 1061; 17.5: 1423 |
| 1e14, 8 / 30 | 18.5: 709; 18: 864; 17.5: 1057 (+-59); 17: 1385 |
| 1e13, 0 / 0 | 17.5: 1125 (+-43) |
| 1e13, 8 / 30 | 17.5: 755; 17: 970; 16.5: 1233 (+-44) |

## Runs (compare_gupta.py; own runs/ folder)
BF2 35 keV = boron at 7.87 keV. 102,400 ions, oxide 10 A (stated), divergence 0.25 deg (the conversion of Phase 5ax: Gaussian
with the variance of a cone of half angle 0.5 deg; a choice of this code), temperature 253 K (enters only the thermal
vibration amplitude: 0.0778 A instead of the 300 K value; the statistical dose model of this code has NO temperature
dependence), preset 'boron_imsil', 25 A bins, depth from the oxide surface, jackknife over 20 groups, 20-ion rule.
Three settings: (V) model A, implant_si('BF2', ..., bf2_damage='bohmayr'); (B) boron alone = plain boron at 7.87 keV with
boron's own damage numbers; (W) model A with the weak rule rho_dechannel = 2 N_Si (comparison row, as in Phase 5ar).
R5: the BF2 damage numbers (f_rec 1.2, N_sat 5e22; Bohmayr, Table 2.6) are a CALIBRATION of another simulator; the
conditions they were fitted for are not known to include -20 C wafers. A miss at 1e14 / 8e15 is then not the model's alone.

## Statements fixed beforehand
- A level is inside if |sim - SIMS| <= max(10 % of SIMS, half width of the reading); borderline if within two jackknife
  errors of that line. A curve is FITTED / UNDECIDED / MISSED as in Phase 5ax. A level the simulation does not reach is a miss.
- Second class, because the paper's own errors are 10 % in depth and up to 50 % in concentration (on the shallow 0 / 0
  tails, about 700-1000 A per decade, 50 % alone moves a fixed-level depth by more than 10 %): a curve that is not fitted
  but has every level within 20 % is "WITHIN THE DATA'S ERROR".
- VERDICT 1 (the BF2 damage option; setting V): the number fitted among the four curves at 1e14 and 8e15. Model A "is
  needed" on a curve V fits and B does not; "does harm" on the reverse (the definitions of Phase 5ar).
- VERDICT 2 (low-energy boron, channeled and off axis; the question of Phase 5av): the two 1e13 curves with setting V
  (damage does almost nothing there; B is reported beside it).
- Scale-free statement 1: the ratio depth(8 / 30) / depth(0 / 0) at the levels both curves have (1e13: 10^17.5; 1e14:
  10^18.5, 18, 17.5; 8e15: 10^18.5, 18; measured 0.67; 0.91, 0.81, 0.74; 0.97, 0.89): reproduced if within 10 % of the
  measured ratio (setting V).
- Scale-free statement 2: at 8e15 the measured 0 / 0 and 8 / 30 curves coincide from 10^20.5 to 10^19 (amorphised
  surface layer). Reproduced if the simulated depths of the two orientations differ by less than 5 % at all four levels.
- Maxima: simulated maximum (three-bin running mean) / measured maximum of the three 0 / 0 curves; "consistent" within
  a factor 1.5 (the stated concentration accuracy).
- Nothing is adopted or changed; no default, no preset. No other oxide, divergence, temperature, tilt offset or damage
  number will be tried after the result is seen.

## Disclosure (what is already known)
Phase 5ar, model A + preset: Tian's BF2 65 keV at 5e14 / 2e15 (1 / 0): 3-10 % too deep (boron alone 28-41 % too deep);
Bohmayr's BF2 40 keV 5e13 through 10 nm oxide: 12-15 % too shallow (boron alone fits); Tian's 1e13: no fit.
Phase 5as: BF2 amorphous layers at 35 keV 10-28 % too thin. Phase 5ap: boron 5 and 10 keV on a bare surface 13-30 % too
deep against one of two SIMS curves. Phase 5ax: boron 15 keV off axis within about 10 %.
Expected: the 1e13 curves near the 10 % line; at 8e15 the upper levels insensitive to the orientation; whether model A
fits the tails at 1e14 and 8e15 is not known. No simulation of this figure exists.
Not modelled, stated: SIMS beam mixing (O2+ at 3 keV per O atom) broadens steep profiles of 8 keV boron; the fluorine atoms.
