# Phase 5aj - boron 35 keV and arsenic 50 keV along [001], HF-cleaned surface (Posselt et al., FZR-448, 2005) (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5aj-fzr448 and committed, with the extracted curves, the extraction
script and the comparison script, before any simulation is compared with them.

## Source (read in full: pp. 29-32 of refs/HZDR-Publications-1013.pdf)
M. Posselt, M. Maeder, A. Lebedev, R. Groetzschel, "Multiple implantations into Si: influence of the
implantation sequence on ion range profiles", Annual Report IIM 2005, FZR-448, pp. 29-32 (the report
says the results were published as Appl. Phys. Lett. 87, 043109 (2005): not held, not read).
Stated: p-type (001) Si cleaned in HF before implantation; beam aligned to [001] "by the standard
procedure employed in channeling RBS"; room temperature; SIMS at Evans East, depth calibration
accurate to 5 %, detection limits 1e15 (B) and 1e14 (As) cm^-3. Not stated: beam divergence, flux,
time between HF clean and implantation. The oxide of 0.5 nm is what the authors SET in their
simulation ("justified due to the HF cleaning"), not a measurement.
Single implants used here (the sequences B then As, As then B are not: this code has no sequence
of crystal implants): Fig. 1(a) B 35 keV 2.3e13 and 5.6e15; Fig. 1(c) As 50 keV 8.1e10, 1.2e12, 1.2e13;
Fig. 2(a) As 50 keV 7.6e13, 1.3e14 (its third curve, "1.1e13", is the 1.2e13 curve of Fig. 1(c) again:
the two agree within 0.02 decade everywhere; used once, as 1.2e13).

## Data (extract.py; no digitising)
The figures are vector drawings; the plotted points of each SIMS line were read from the PDF and
converted with the tick marks of the frame (data/posselt2005/*_sims.csv; the paper's Crystal-TRIM
histograms in *_ctrim.csv). Overlays overlay_fig1a / fig1c inspected (fig2a after the comparison) (the points lie on the SIMS
lines). Check without simulation: each curve integrates to 0.96-1.05 of its stated fluence over
0-500 nm (extract.log). Maxima included.
Boron levels (half decades on the falling side, deepest crossing; first and deepest crossing within
5 nm): 2.3e13: 10^17.5, 17.0, 16.5 (423, 458, 479 nm); 5.6e15: 10^20.0 ... 17.0, seven levels (273 ... 481 nm).
Arsenic levels: fixed values of C / fluence, the same for all five curves, so that the dose
dependence can be read directly: 10^4.5, 4.25, 4.0, 3.75, 3.5 cm^-1 (8.1e10: the first three only; below
that it is in the noise). SIMS depths (nm), data only:
| fluence | 10^4.5 | 10^4.25 | 10^4.0 | 10^3.75 | 10^3.5 |
|---|---|---|---|---|---|
| 8.1e10 | 137 | 236 | 335 | (466, noise) | - |
| 1.2e12 | 134 | 225 | 322 | 383 | 455 |
| 1.2e13 | 131 | 184 | 247 | 311 | 376 |
| 7.6e13 | 98 | 115 | 137 | 168 | 207 |
| 1.3e14 | 89 | 102 | 118 | 142 | 172 |
So the measured arsenic profile is the same (within 5 %) at 8.1e10 and 1.2e12 and already shallower
at 1.2e13: the dose effect of arsenic on axis starts between 1.2e12 and 1.2e13 cm^-2.

## Simulations
implant_si(ion, energy, fluence, tilt 0, twist 0, oxide), 400 dose steps, crystal 12,000 A, 100 A bins,
deepest crossing, jackknife over 20 groups, 20-ion rule. Ions: 102,400; 409,600 for As 7.6e13 and
1.3e14; 1,638,400 for B 5.6e15 (so that the lowest level holds some 30 ions per bin or more).
Stopping: boron: srim and the preset 'boron_imsil'; arsenic: srim (this code has no other arsenic
stopping that survived Phases 5x / 5aa).
Damage: REF = default dose model; W = weak rule (rho_dechannel = 2 N_Si) at 1e13 and above; no damage
at 2.3e13 and below.
Rows: oxide 5 A (NOMINAL: the authors' value), 0 and 15 A (their code's default); with oxide 5 A also
beam divergence 0.5 deg (sensitivity).
Quantities: depth of each level relative to SIMS; and, reported, the concentration ratio simulation /
SIMS at 100, 200, 300, 400 nm (window +-10 nm; SIMS: mean of log10 of the points in the window).
The 10 % tolerance stands against a stated depth accuracy of the SIMS of 5 %.
Statements fixed beforehand (all on the nominal row):
- a run FITS a curve if every level is within 10 %; of two runs the CLOSER is the one with the smaller
  largest absolute deviation;
- BORON stopping: judged on the 2.3e13 curve with REF: which of srim / preset fits, which is closer;
- BORON dose effect: 5.6e15 with the closer stopping: which of REF / W fits, which is closer;
- ARSENIC stopping: srim with REF REPRODUCES on-axis arsenic at 50 keV if it fits the 8.1e10 and the
  1.2e12 curve (the two that coincide in the data; 8.1e10 rests on three levels of a noisy curve);
- ARSENIC dose effect: 1.2e13, 7.6e13, 1.3e14: which of REF / W (and at 1.2e13 no damage) fits each,
  which is closer; reported besides: the simulated depth at C / fluence = 10^4.0 against the
  measured 335 / 322 / 247 / 137 / 118 nm.
Nothing is adopted or changed.

## Disclosure
Known: Phase 5ag / 5af (boron 35 and 80 keV on axis at 1e14, Park: preset within 5 %, srim 9-24 % too
shallow); Phase 5ae (boron 80 keV on axis, 2e15 / 5e15: both rules compatible); Phases 5x / 5aa (arsenic
on axis against Cai at 1e13, srim: 5 and 15 keV too shallow, 50 keV +13 to -5 %, 180 keV too deep; the
default dose model over-de-channels arsenic already at 1e13). The figures were looked at, including
the paper's own simulation histograms. The level depths of the SIMS curves, their integrals and the
table above were computed (data only). A first draft of this file took a sentence of the paper
("for the three fluences considered the shape of the As depth distributions is similar") as being
about Fig. 1(c); it is about Fig. 1(b) (arsenic after the boron implant), and the table above shows
that Fig. 1(c) is not dose-independent. No simulation has been compared with these curves.
Expected: not known.
