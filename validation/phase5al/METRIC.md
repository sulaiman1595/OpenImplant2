# Phase 5al - the arsenic stopping-table readings against the low-dose on-axis arsenic curves of Posselt et al. 2005 (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5al-arsenic-tables and committed with the script before any run.

## Why
Phase 5aj: with the srim stopping, arsenic 50 keV along [001] is right down to about a tenth of the
maximum, but the simulated profile ends near 450 nm while the SIMS (and the paper's own simulation)
runs beyond 500 nm. The code holds eight UNVERIFIED readings of the TU Wien "Hobler" parameter table
for arsenic (column f / a, unit eV / keV, table Wittmann / Hoessinger; MISSING.md; names as in Phase
5a). Phase 5x tested them against Cai's curves (1e13, 16 A oxide, levels relative to the maximum):
none passed. The Posselt curves are a sharper test of the deep tail: fluences where the data show no
dose effect (8.1e10 and 1.2e12 coincide), beam aligned by channeling RBS, points read exactly.
A web search on 2026-11-16 for a published arsenic channel stopping found only paywalled papers
(MISSING.md); nothing new is used here.

## Runs
implant_si('As', 50, fluence, tilt 0, twist 0, damage OFF), 102,400 ions, crystal 12,000 A, 100 A bins,
deepest crossing, jackknife over 20 groups, 20-ion rule. Candidates: srim and the eight readings.
Rows: oxide 5 A (NOMINAL, the authors' assumption), 0, 15 A.
Levels (C / fluence, cm^-1), SIMS depths from Phase 5aj: 8.1e10: 10^4.5, 4.25, 4.0 (137, 236, 335 nm);
1.2e12: 10^4.5, 4.25, 4.0, 3.75, 3.5 (134, 225, 322, 383, 455 nm). Reported besides: simulated / measured
concentration at 300, 400 and 450 nm (+-10 nm).

## Statements fixed beforehand
- a candidate FITS a curve if every level is within 10 %; it PASSES if it fits both curves in the
  nominal row;
- reported: whether a passing candidate also fits with 0 and 15 A, and what Phase 5x found for it;
- IF a candidate passes: Part 2, the same candidate with the weak de-channeling rule (rho_dechannel =
  2 N_Si) and with the default rule at 1.2e13, 7.6e13 and 1.3e14 (levels of Phase 5aj, 409,600 ions at
  the two higher fluences), reported as in Phase 5aj; no rule.
Nothing is adopted: a reading that passes here and failed against Cai is not a verified parameter
set, and which reading of the table is right stays an open question of MISSING.md.

## Disclosure
Known: Phase 5aj (srim, no damage, 5 A: 8.1e10 +2, +4, -8 %; 1.2e12 +5, +9, -4, -7, -18 %; strong oxide
sensitivity: 0 A up to +35 %, 15 A down to -27 % with the default dose model). Phase 5x, As 50 keV on
axis against Cai (levels relative to the maximum, 16 A): every candidate 11-25 % too deep at the two
upper levels; at the deepest level f_eV_W +2 %, f_keV_W +5 %, f_keV_H +19 %, the others -6 to -20 %
(srim -12 %). So the f readings are expected to reach deeper than srim; whether any fits is not
known. No run of this phase exists.

## Addition after the result was seen (2026-11-16; addition.py)
Part 1 ran 8.1e10 and 1.2e12 with damage off only. Added: the passing reading and srim with the
default and the weak rule at those two fluences (VALIDATION.md). Also checked on the primary source:
the open PDF of Wittmann's dissertation (reposiTUm) has the same Table 3.3 (column heads k_corr, a_U,
y_nl, q; arsenic 1.1316, 0.3056, 0.2991, 0.0243) and eq. 3.21 (a = f a_U / 0.3) as the HTML version:
the column / unit ambiguity is in the source, not in the extraction.
