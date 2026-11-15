# Phase 5g - metric for the local electron-density stopping variants (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5g-density-stopping, committed before any of these variants is
compared with SIMS data. The data, quantity, levels, tolerance and decision rule are those of
validation/phase5f/METRIC.md, unchanged (data/cai1999: boron 1e13, 15 / 35 / 80 keV; DECISION = fig1
<100> on axis; VETO = fig3 7/30; a candidate FITS a curve if every used level is within +-10 % in
depth; chosen only if it alone fits all six curves and survives the sensitivity rows).

Candidates (stopping='density'; the silicon density is fixed: validation/phase5g step 1):
- the eight printed combinations: correction {cai_G, klein_F} x charge {mean with r_s0 = 1.109 A (the
  value fitted by Cai et al.), local} x bracket {squared, linear};
- two SRIM-normalised variants (a construction of this code): charge 'srim' with cai_G or klein_F;
- the default srim stopping as reference (Phase 5f result, re-run with the same ion number).
Runs: implant_si(oxide 16 A, no damage, 300 K), 51,200 ions, nominal row for every candidate.
Sensitivity rows (divergence 0.5 and 1.0 deg; tilt 0.5 deg on axis) only for candidates that fit all
six curves in the nominal row (the rule needs them only there). fig2 (<110>, emulated) is reported for
the same candidates.

Disclosure - already known when this was written (validation/phase5g/random_stopping.log and smoke
tests; no SIMS comparison yet):
- cell-averaged boron stopping of the eight printed variants is 0.44-0.76 (squared) or 1.6-2.1 (linear)
  times the SRIM stopping at 5-80 keV; Phase 5f showed the SRIM stopping is right off axis, so these
  are expected to fail the VETO curves;
- the proton part is right (cell average within 0-7 % of SRIM at 1-5 keV);
- SRIM-normalised variants: channel-centre stopping 0.88 (cai_G) or 0.94 (klein_F) of the SRIM value;
  B 15 keV mean depth on axis 1416 / 1393 A against 1382 A with the default (+2.5 % / +0.8 %), off
  axis unchanged. They are therefore expected to stay too shallow on axis.
Expected outcome: no candidate chosen. The purpose of the run is to put numbers on that.
