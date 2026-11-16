# Phase 5bd - boron 15 keV on axis, dose series 1e13 to 8e15 (Klein, Park, Tasch 1991, Fig. 3a) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bd-klein91-boron-dose; committed with the data, the digitiser and the comparison script
before any run of this phase. The user was asked for the next milestone after the close of the validation phase and
answered "pick what makes more sense": this is the recommendation given to him (a high-dose test of the boron preset).

## Source and conditions
K. M. Klein, C. Park, A. F. Tasch, Nucl. Instr. Meth. B 59/60, 60-64 (1991), read in full (text) on 2026-11-16; supplied by
the user. (100) Si implanted "at room temperature using an Eaton NV6200", SIMS on a CAMECA IMS-3f; "measured
concentrations and depths ... accurate to +-10 % and within 5 %". Native oxide and beam divergence are "included in the
simulation runs" without numbers. Beam divergence 0.5 deg is stated for this implanter in the journal paper of the same
authors (IEEE TED 39, 1614). The native oxide of the boron wafers is NOT stated (10 A is inferred from the arsenic and BF2
wafers of the same implanter, as in Phase 5ax: a choice of this comparison).
Is it new? Checked against what was used before: Tian 1998 has boron 15 keV at 7 / 30 (5e14, 2e15, 8e15; Fig. 10a) and 15 keV
at 8e15 "1 / 0" (Fig. 9a); the 1e13 on-axis curve is in Klein 1990 (Phases 5aw, 5ax). So the 15 keV ON-AXIS curves at 5e14 and
2e15 are new; 1e13 and 8e15 repeat known conditions (possibly the same wafers).

## Data (digitise_klein91.py, digitise_klein91.log, data/klein1991/fig3a_crossings.csv; overlay inspected before this commit)
Fig. 3(a): SIMS of boron 15 keV, tilt 0 / rotation 0, at 1e13, 5e14, 2e15, 8e15, each NORMALISED by the authors to 5e14.
The diamonds of the SIMS chains are found by their enclosed holes. Read: the depth at which each chain falls through the
normalised levels 10^18.5, 1e18, 10^17.5: 11 readings (9 automatic; 2 by eye where a label circle or a line hides the
holes: 5e14 at 10^18.5 and 10^17.5; left out: 1e13 at 10^17.5, at the frame and below the SIMS floor in absolute terms).
| dose | 10^18.5 | 1e18 | 10^17.5 (nm) |
|---|---|---|---|
| 1e13 | 267.4 | 288.4 | - |
| 5e14 | 236.9 (eye, +-3) | 264.6 | 279.5 (eye, +-2) |
| 2e15 | 183.6 | 232.6 | 254.4 |
| 8e15 | 152.2 | 186.7 | 231.3 |
Fig. 3(b) (35 keV at 7 / 30, four doses) is NOT digitised: its four chains lie on top of each other. Fig. 2 shows three of
the same curves in absolute units (not read).

## Runs (compare_klein91.py; own runs/ folder)
implant_si('B', 15, dose, tilt 0, twist 0, 300 K, preset 'boron_imsil'), 819,200 ions (at the lowest level of the 8e15 curve
about 130 ions per 25 A bin; more elsewhere), 25 A bins; the simulated profile is normalised the same way (x 5e14 / dose).
Errors: 8 disjoint subsets / sqrt 8 (Phase 5az).
VERDICT SETTING: oxide 10 A (inferred), divergence 0.25 deg (conversion of Phase 5ax), default de-channeling rule.
Rows fixed now, no verdict: bare surface; tilt 1 instead of 0 (Tian's figures label the same kind of implant "1 / 0");
the weak rule rho_dechannel = 2 N_Si with the verdict geometry (the question behind the user's decision 2).

## Statements fixed beforehand
- A level is inside if |sim - SIMS| <= max(10 % of SIMS, half width); borderline if within two honest errors of that
  line. Curve: FITTED / UNDECIDED / MISSED; a level not reached is a miss.
- THE VERDICT: the number of the four curves fitted at the verdict setting; and separately the two NEW curves (5e14, 2e15).
- Dose effect, free of the depth origin: the ratio depth(dose) / depth(1e13) at the shared levels (10^18.5 and 1e18):
  measured 0.886 / 0.917 (5e14), 0.687 / 0.807 (2e15), 0.569 / 0.647 (8e15). Same sample series and one figure, but four
  craters: about 7 % on a ratio. Reproduced for a dose if both ratios are within 10 % of the measured ones.
- Nothing is adopted or changed; no other oxide, divergence, tilt or rule strength will be tried after the result.

## Disclosure
Known: Tian's boron 15 keV at 7 / 30, 5e14-8e15, preset + default rule: 2-5 % RMS (Phases 5p, 5s); with the weak rule near
axis 9-31 % too deep on a bare surface (Phase 5v); Posselt 2005, boron 35 keV on axis at 5.6e15: default rule 13-21 % too
shallow near the top whatever the oxide, weak rule within 8 % with 15 A (Phase 5aj); Tian's 80 keV on axis at 2e15 / 5e15:
default rule within 7 % (Phase 5ae); Klein's 15 keV on axis at 1e13 with 10 A and divergence 0.25: -0.3, -3.4, -4.8 % at
1e17, 10^16.5, 1e16 (Phase 5ax). Expected: 1e13 close; at 2e15 and 8e15 the default rule possibly too shallow (the Posselt
sign) or right (the Tian sign): not known. No run of this phase exists.
