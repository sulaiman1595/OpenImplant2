# Phase 5ao - arsenic from the figures of Hobler and Murthy 2000: what the paper gives, what it does not, and a sensitivity table (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ao-arsenic-hobler-murthy and committed with the scripts before any run.

## What was read (validation/phase5ao/read_figs.py, read_figs.log)
Hobler and Murthy, Proc. IIT 2000, pp. 209-212 (held; read in full again, text and page images).
Marker centroids measured in pixels on the page images (432 dpi render, frames from the axis lines):
- check against printed numbers: boron k/k_L 1.502 (printed 1.5); f boron 0.806 (0.8), f phosphorus
  0.550 (0.55, Herzog et al.): the reading is good to about 0.01;
- arsenic (Z1 = 33): k/k_L = 0.994 -> 1.0; (k/k_L) x_nl = 0.295 -> x_nl = 0.30; f (Fig. 3 point) = 0.398 ->
  0.40; eq. 6 gives 1.37 / 33^(1/3) = 0.427;
- Fig. 2 has NO measured point at Z1 = 33, neither for c nor for x_nl at the stopping maximum
  (markers end at Z1 = 17; only the interpolated lines continue).

## What the paper does not state (the outcome fixed in CONTINUE.md: refuse)
- the energy E1 at which x_nl = 0.30 holds for arsenic ("a value for As determined in [56]",
  Simionescu et al., NIM B 100, 483 (1995), not held);
- the exponent q for arsenic (the Discussion says q derived from x_nl at low energy and at the
  maximum "seem too high"; for arsenic the value at the maximum is not even measured);
- which f belongs to the 0.30: the point of Fig. 3 (0.40, from [56]) or eq. 6 (0.427, the model the
  paper adopts "for all elements").
So there is NO sourced arsenic set. The code gets hobler_table='hobler_murthy_fig' (arsenic only), which
REFUSES to run unless hobler_q, hobler_e_ref (if q > 0) and hobler_f ('point' or 'eq6') are given. It is
not put into the 'imsil' table, no preset uses it, nothing is adopted. S_e = S_L only, with the same
1 % Bethe-Bloch guard as 'imsil' (c = 0.8, the lower bound of Fig. 2, since c is not measured).

## Sensitivity table (compare_fig.py): how much do the unstated inputs matter?
Sets (all k/k_L = 1.0, x_nl(E1) = 0.30):
| name | f | q | E1 |
|---|---|---|---|
| e0 | eq6 | 0 | - |
| p0 | point | 0 | - |
| e05 | eq6 | 0.05 | 100 keV |
| e11 | eq6 | 0.11 | 100 keV |
| e11lo | eq6 | 0.11 | 10 keV |
| e11hi | eq6 | 0.11 | 873 keV |
0.05 and 0.11 are the exponents the IMSIL sets print for phosphorus and boron: used ONLY to span
a range, they are not arsenic values. 873 keV is arsenic at v = 1.5e8 cm/s, the velocity of the Eisen
data used for the other elements of Fig. 1; 10 and 100 keV bracket the implant energies. Reference: srim.
Curves (102,400 ions, 300 K, jackknife over 20 groups, 20-ion rule, deepest crossing):
- A: Posselt 2005, As 50 keV [001], 8.1e10 and 1.2e12, damage off, oxide 5 A, levels and bins of Phase 5al;
- B: Cai 1999, As 1e13 at 8/30, 15 and 100 keV, damage off, oxide 16 A, levels 3e17, 1e17, 3e16 of
  Phase 5am (this tests the RANDOM stopping, which 'hobler' replaces by k sqrt(E) with k/k_L = 1.0);
- C: Cai 1999, As 1e13 on axis, 50 and 180 keV, oxide 16 A, damage off and weak rule (rho_dechannel =
  2 N_Si), levels of Phase 5am.

## Statements fixed beforehand
- reported per set and curve: deviation in depth at each level with its error, and whether every
  level is within 10 %; per level the SPREAD over the six sets (smallest and largest deviation);
- "the unstated inputs matter" if the spread exceeds 10 points at any level of any curve;
- NO winner is named and nothing is adopted, whatever the table shows: a set chosen from this
  table would be a fit of this code to the same data (as in Phases 5al / 5am), not a source.

## Disclosure
Known for srim: A: +2, +4, -8 % and +5, +9, -4, -7, -18 % (5al); B: 15 keV +3, +1, -4 %, 100 keV -4, -5,
-11 %; C: 50 keV off +13, +6, -5 %, W +8, -12, -17 %; 180 keV off +14, +18 %, W -10, -8 % (5am). The
TU Wien table readings with f (k 1.13, f 0.306, x_nl near 0.3-0.4) are of the same family: f_eV_W and
f_keV_W reached deeper than srim in the tail. Expected: deeper tails than srim on axis, and off-axis
profiles somewhat different from srim because k/k_L = 1.0 is not the SRIM stopping; sizes not known.
No run of this phase exists.
