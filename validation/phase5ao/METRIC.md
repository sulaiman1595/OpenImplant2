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

## Addition after the web search (2026-11-16, the user asked for one; written BEFORE any result of this phase was read)
Found, open, on the TU Wien site: the IMSIL manual (G. Hobler, "IMSIL 2021-09", release version, printed
2021-11-02; sect. 3.5 and 5.9 read in full). It states:
- FACSCR (the factor f): "Default: 1.37/Z1^(1/3)". So IMSIL's default f for arsenic is eq. 6 (0.427), not
  the plotted point: hobler_f='eq6' is the sourced choice; 'point' stays as a sensitivity row.
- XNL defaults: "0.15, 0.32 at 1eV, 1keV for Z1=5, 0.25, 0.50 at 1eV, 1MeV for Z1=15, according to [58]
  for ions specified there, 0.5 otherwise" ([58] = Hobler and Murthy 2000). These confirm the boron
  and phosphorus sets in the code (q = 0.110 and 0.050). For arsenic no number is printed.
- the exponent "q is determined by the program from x_nl values at two energies"; "ENL=0 means the
  energy at the stopping power maximum"; x_nl ~ E^q (models 1, 2) or ~ S_e(E)^2q (models 3, 4).
So IMSIL's default for arsenic is: x_nl = 0.30 at E1 (Fig. 1) and the value of the interpolated line of
Fig. 2 at the stopping maximum (read: 0.95; c line: 1.06), q from the two. E1 is still not printed.
With E_max = 2.3-2.5e8 eV (eq. 1 with k/k_L = 1, c = 0.8-1.06, this code's Bethe-Bloch of Phase 5k):
  E1 = 150 keV -> q = 0.15-0.19;  E1 = 873 keV -> q = 0.20-0.27.
(150 keV: a search-engine summary of the ABSTRACT of Simionescu et al. 1995 says its arsenic profiles
are at 150 keV. Not verified, not a source (R3): an input of this study only.)
These exponents are larger than the pre-set grid (0-0.11), so two sets are ADDED (addition.py, same
curves and analysis): i15 = eq6, q 0.18, E1 150 keV; i87 = eq6, q 0.245, E1 873 keV. They bracket what
IMSIL's default rule would give if E1 lies between those energies; they are NOT IMSIL's arsenic set
(E1 unknown; Hobler and Murthy themselves say q found this way "seem too high"). The statements
above are unchanged: no winner, nothing adopted.

## Addition 2: the arsenic set IS printed in an open source (found 2026-11-16; written BEFORE any result of this phase was read)
W. Bohmayr, "Simulation der Ionenimplantation in kristalline Siliziumstrukturen", dissertation, TU Wien
1995, section "Electronic stopping power Modell" (https://www.iue.tuwien.ac.at/phd/bohmayr/node37.html;
text, eqs. 2.41-2.47 and Table 2.5 read in full, equations and table on the page images):
- eqs. 2.42-2.47 are the model already coded (a_OR = a_I / 0.3, a = f a_OR, the p_max term of eq. 2.44,
  x_nl = y_nl E^q limited to 1; the page prints "max" for the limit, a misprint, and "q > 0");
- Table 2.5, "parameters of the electronic stopping power model after Hobler" (k_corr, f, q, y_nl [eV^-q]):
  B, BF2: 1.50, 0.60, 0.12, 0.16;  P: 1.30, 0.55, 0.05, 0.25;  As: 1.00, 0.40, 0.00, 0.30.
The phosphorus row is the set already in the code from Herzog et al. (y_nl 0.25 -> 0.26 there). The
arsenic row agrees with the three values measured on the figures of Hobler and Murthy (1.0, 0.40,
0.30) and supplies what was missing: q = 0, so no reference energy is needed. (The boron row is the
1995 set; the code uses the later one printed by Hobler and Murthy.) The primary paper (Simionescu
et al. 1995) is still not held; this is its set as tabulated in a dissertation of the same university
and year. Against it: the IMSIL manual of 2021 gives f = 1.37 / Z1^(1/3) = 0.427 and an energy-dependent
x_nl as today's defaults, so today's IMSIL does not use exactly this set.
Consequence: the arsenic set (1.00, 0.40, 0.30, q = 0) goes into the 'imsil' table (CALIBRATION, R5,
opt-in: stopping='hobler', hobler_table='imsil'). It is identical to set p0 of the table above.
Statements added for it (and only for it):
- on the curves A, B, C it is compared with srim: curves with every level within 10 %, largest deviation;
- Part D (compare_dose.py): Posselt 2005, As 50 keV [001], 1.2e13 (102,400 ions), 7.6e13 and 1.3e14 (409,600),
  oxide 5 A, default rule and weak rule, levels C / fluence = 10^4.5 ... 10^3.5 as in Phase 5al, srim and
  the sourced set: reported the same way;
- no preset and no default is changed by this phase: whether 'arsenic_weak' should use this stopping
  is the user's decision, to be put to him with the numbers.
