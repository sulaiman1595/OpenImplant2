# Phase 5ac - boron along <111>: Hobler et al. ESSDERC 90, Fig. 5 (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5ac-hobler90-111 and committed, with the digitised edges, the
digitiser and the script, before any simulation of this project is compared with them.

## Why
Along <110> this engine is 31-66 % deeper than Cai's boron SIMS with three published parameter sets
(Phases 5l, 5ab), while <100> and off-axis fit. Is the engine (or its emulation of a wafer of another
orientation on the (100) crystal) wrong for boron on a non-normal axis, or are Cai's <110> curves the
odd ones? Hobler et al. (ESSDERC 90, read in full) implanted boron at 17-150 keV, 1e13 cm^-2, into
<111> silicon in channeling direction, with the incidence angle known to about 0.1 deg, on the same
equipment and with the same SIMS as their <100> series (Fig. 6, Phase 5o: preset within 8 % at
45-150 keV). <111> is a narrower channel than <110>, so this is not the same test; it is the only
boron data on a non-normal axis that is held besides Cai's.

## Data
Fig. 5, falling edge of the SIMS line behind the channeling peak, digitised exactly as Fig. 6 in Phase
5o (digitise_fig5.py: right-most dark pixel per image row; frame lines give the axes: 1.5 um and 3
decades per panel; overlays inspected: at the two levels used the red points lie on the SIMS line in
all four panels; the tick check of the top frame is spoilt by the printed axis labels and is not
used). Edge depth where concentration / dose = 1e4 and 1e3 cm^-1:
17 keV 2753 / 3024 A; 45 keV 4734 / 5034 A; 100 keV 7748 / 8169 A; 150 keV 9530 / 10,010 A.
(For comparison, Fig. 6, <100>: 3003 / 3393, 5060 / 5538, 8017 / 8707, 9806 / 10,582 A.)

## Simulation
The (111) wafer is emulated on the (100) crystal as <110> was (Phase 5f): the beam enters along [111]
(tilt 54.7356 deg, twist 90 deg in this code's convention, checked: direction (1, 1, 1) / sqrt 3), the
oxide thickness is multiplied by cos(tilt) so that the path through it is the stated one, and depth
is taken along the beam (x / cos(tilt)). The emulation differs from a real (111) wafer in how
the surface cuts the lattice and in taking x / cos(tilt) for the depth, which is exact only for an ion on
the beam axis (checked afterwards, VALIDATION.md: the exact projection changes the edges by 6-19 A). implant_si, 1e13, damage off, 300 K, 102,400 ions, 100 A bins along the
beam; concentration / dose = counts / (ions x bin width).
Rows: oxide 20 A (nominal: the paper's own assumption in MARLOWE) and 10 A.
Candidates: srim; K1 = preset 'boron_imsil'; H91 = hobler_table 'hobler1991'.
Rule: a candidate FITS if both levels are within 10 % at all four energies (nominal row); each
candidate is judged on its own ion count (a level with fewer than 20 ions beyond it: not fitted).
Reading fixed beforehand:
- if K1 (or H91) fits <111> as it fits <100>: this engine handles boron on a non-normal axis with
  the emulation, and the <110> excess is specific to <110> (the widest channel) or to Cai's <110>
  data;
- if it is too deep by tens of per cent as on <110>: the engine or the emulation is at fault for
  boron off the normal axis.
Nothing is adopted or changed.

## Disclosure
Known: Phase 5o (same paper, <100>): srim 21-27 % too shallow, K1 within 8 % at 45-150 keV and 12-14 %
too shallow at 17 keV with 20 A oxide; Phase 5n: the phosphorus [110] range of Herzog et al. is
reproduced within 3 % in this emulation. The figure and overlays were looked at, including the
paper's MARLOWE histograms. No simulation of this project has been compared with Fig. 5. Expected
outcome: not known.
