# Phase 5a - comparison metric and decision rule (fixed BEFORE any comparison)

Written 2026-11-14 on branch phase5a-sims, before any simulated profile was compared with
the digitised data in data/tian1998/. This file is committed first; any later change to it is
a visible commit and must be reported. STOP point: the user reviews this file before step 4
(simulations) starts.

## 0. Disclosure: what was already seen
- Gate 3a (Phase 3, before this phase) printed B 80 keV on-axis depth percentiles for the
  srim default and the four Hobler readings (column f / a x energy unit eV / keV), and they
  were compared by eye with the end of the Fig. 10(b) SIMS profile ("7000-7500 A"). That
  comparison suggested "f, eV" and "a, keV" as plausible. It rested on the 99.9 % depth, which
  has 4 ions beyond it ([4 FEW], VALIDATION.md, errors section): it carries almost no
  information, but it was seen. No other variant result has been compared with any data.
- The digitised curves were seen in full while digitising (overlays in validation/phase5a/overlays).

## 1. Data used, and for what
Digitised curves: data/tian1998/*.csv (depth in um, log10 concentration in cm^-3, with
per-point errors: calibration residual and half the dash thickness, in quadrature).

| Role | Curve(s) | Why |
|---|---|---|
| DECISION (fitting) | fig10b sims_1e13: B 80 keV, 0/0, 1e13 | the only damage-free channeling curve (dose 1e13); long channel tail |
| Random-stopping check (veto) | fig10a sims_5e14, sims_2e15, sims_8e15 (B 15 keV 7/30, to 0.125 um); fig1a sims_7_30 (As 50 keV 1e14); fig2a sims_1e14 (As 50 keV 7/30); fig4a sims_7_30 (P 80 keV 5e14); fig5a sims_7_30 (P 50 keV 2e15) | off-axis: mostly random stopping; Gate 3 shows Hobler's random stopping 15-60 % above SRIM, so a variant that lengthens channel tails may spoil these |
| Consistency (damaged channel tails) | fig1a sims_1_0 (As 1e14, 1/0); fig4a sims_0_0 (P 80 keV 5e14); fig5a sims_0_0 (P 50 keV 2e15); fig9a sims_15keV / 35keV / 80keV (B 8e15, 1/0); fig2a sims_5e14 (to 0.125 um) | channel tails mixed with damage; only place where Q3 (P, As tables) can show at all |
| Reported, not used for any decision | fig10b sims_hidose_upper / lower | the figure does not say which tail is 2e15 and which is 5e15; shown under both assignments |
| Not used | every *_peak_shared / *_peak_unattributed curve as a level reference only (section 2) | cannot be attributed to one implant condition beyond the peak height |

## 2. Quantity compared: depth at relative concentration levels on the falling edge
For a curve with maximum C_max (the largest digitised point of that implant; for the peak
curves that cannot be attributed, the shared peak's maximum is used for both conditions):
- levels L_k = C_max x 10^(-k/2), k = 1, 2, 3, ... (half-decade steps);
- d_k = the deepest depth at which the curve is still >= L_k, by linear interpolation of
  log10 C in depth between neighbouring points (digitised points; for the simulation, bin
  centres of its concentration histogram, bins of 0.005 um);
- a level is used only if (a) it is crossed on the falling edge inside the digitised range,
  (b) it lies at least 0.5 decade (factor 3.16) above the curve's noise floor (table below,
  this code's reading of where the SIMS curve flattens or the axis ends), and (c) the
  simulation has at least 20 ions at or beyond d_k.
- The simulation's C_max is its own maximum: the comparison is of shape, not of absolute
  scale (the SIMS concentration calibration is not stated). The dose integral of both is
  reported separately and not used for decisions.

| Curve | C_max (log10, from data) | Noise floor (log10), this code's reading | Levels k used |
|---|---|---|---|
| fig10b sims_1e13 | 17.32 | 15.0 (axis bottom; reached near 0.79 um) | 1, 2, 3 |
| fig1a sims_1_0 | 19.38 (shared peak) | not reached within 0.4 um; tail end 16.4 | 1-5 |
| fig1a sims_7_30 | 19.38 (shared peak) | not reached within the digitised 0.26 um; end 16.0 | 1-6 |
| fig2a sims_1e14 | 19.37 | 15.8 (end of axis, 0.3 um) | 1-6 |
| fig2a sims_5e14 | 20.10 | digitised to 0.125 um only | 1-4 |
| fig4a sims_0_0 | 19.64 (shared peak) | not reached within 0.6 um; end 17.15 | 1-4 |
| fig4a sims_7_30 | 19.64 (shared peak) | about 16.3 (flattens beyond 0.45 um) | 1-4 |
| fig5a sims_0_0 | 20.4 (shared peak) | not reached within 0.4 um; end 17.1 | 1-6 |
| fig5a sims_7_30 | 20.4 (shared peak) | about 16.5 (flattens beyond 0.25 um) | 1-6 |
| fig9a sims_15keV / 35keV / 80keV | 21.09 / 20.78 / 20.63 | 17.0 (axis bottom) | 1-6 |
| fig10a sims_5e14 / 2e15 / 8e15 | 19.84 / 20.47 / 21.07 | digitised to 0.125 um only | the levels crossed before 0.125 um |
(A level that fails (a)-(c) for a given variant's simulation is dropped for all variants of
that curve, so all variants are compared on the same levels.)

## 3. Errors of d_k
sigma_k^2 = (digitisation)^2 + (statistical)^2:
- digitisation: the point errors of the two digitised points around the crossing, depth error
  plus log10 error divided by the local slope |d log10 C / d depth|;
- statistical: delete-one-group jackknife of d_k over the error groups of the simulation
  (interleaved ions for simulate_si / implant_si; KADM windows for implant_kadm).
Not in sigma (stated in no source; handled by sensitivity rows, section 5, not by guessed
numbers): beam divergence, wafer miscut, SIMS depth-scale and concentration-scale errors,
SIMS depth resolution.

## 4. Variants
- default: stopping='srim';
- Hobler: column in {f, a} x energy unit in {eV, keV} x table in {wittmann, hoessinger}.
  For boron both tables agree, so on the decision curve there are 4 Hobler variants + the
  default = 5 candidates; Q3 (table) can only show on P and As curves, which are all damaged.
- DEVIATION from the phase prompt: Q4 (simultaneous collisions: non-local once / local per
  collision, as coded, versus the opposite in Hoessinger sect. 4.4.3) is NOT a variant.
  "Local part once" needs a choice of which partner's impact parameter enters eq. 3.18,
  and neither source states it (R4). The code keeps Wittmann's rule; MISSING.md records it.
  The user may override this.
- Damage model: decision curve: simulate_si (perfect crystal) and, as a check, implant_si at
  1e13 (must agree within errors, else stop and report). Damaged curves: both implant_si
  (statistical model) and implant_kadm; a statement about Q1-Q3 from a damaged curve counts
  only if it holds under both damage models.

## 5. Sensitivity rows (fixed now; run for every variant on every DECISION and veto curve)
- beam divergence 0 / 0.5 / 1.0 deg (this code's Gaussian divergence, labelled; the real one is
  NOT STATED);
- on-axis tilt 0 and 0.5 deg for fig10b (stands for an unstated wafer miscut);
- P figures 4 and 5: tilt 0/0 and 1/0 (the paper labels the same implant both ways).
The nominal row is divergence 0, tilt as printed (0/0 for P on-axis, as panel (a) says).

## 6. Score and decision rule
- z_k = (d_k,sim - d_k,data) / sigma_k for every used level; chi2 = sum z_k^2 per curve
  (levels of one curve are correlated; chi2 is used as a ranking number, not as a p-value).
- A variant V is CHOSEN for Q1-Q2 only if all of these hold in the nominal row:
  1. decision curve: every |z_k| < 3 for V;
  2. every other candidate (including the default) has chi2 larger than V's by more than 9
     on the decision curve (allowance for picking the best of 5);
  3. veto curves: for V, no |z_k| >= 3 at levels k = 1, 2 on any off-axis curve where the
     default srim has all |z_k| < 3 there (V must not spoil the random part);
  4. it stays the best candidate, with |z_k| < 3 on the decision curve, in every sensitivity row.
  Otherwise: "the data do not decide Q1-Q2". Given one decision curve, this is the expected
  outcome; it is a valid result and will be reported with all numbers.
- Q3 (table) is decided only if, on the P and As consistency curves, one table is better by
  chi2 > 9 summed over those curves under BOTH damage models and in every sensitivity row.
  Expected: undecidable.
- A chosen variant becomes a named preset, CALIBRATION (R5), valid only for B in (100) Si
  near 80 keV on axis, OFF by default. Changing any default is the user's decision.

## 7. Also reported (no decision)
- per curve and variant: d_k, z_k, chi2; the depth stretch factor that would bring each
  variant onto the data on the decision curve (what an unstated SIMS depth-scale error
  would have to be);
- dose integrals (simulation vs digitised data);
- fig10b high-dose tails under both dose assignments;
- KADM amorphisation (step 7) with Tian's thickness method: steepest descent on a linear
  plot extrapolated to 100 %.

## 8. Simulation sizes (first estimate; asked before any run > 1 hour)
Enough ions for >= 20 beyond the deepest used level: decision curve about 2e4-5e4 ions per
variant and row (level 10^-1.5 of the plateau holds about 0.1-1 % of the ions); 5 candidates x
(1 nominal + 3 sensitivity rows). Run times are measured on a small run first.
