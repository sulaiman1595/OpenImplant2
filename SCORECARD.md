# SCORECARD - what has been compared with measurements, and how well it fits

One page for the reader who wants the result, not the method. Every line points to its section in
VALIDATION.md, which has the numbers with their errors, the rule that was fixed before each
comparison, and the caveats. "Fits" means within 10 % in depth unless stated. Nothing here is a
default unless it says so. Last updated 2026-11-16 (after Phases 5bl-5bn; presets: boron_imsil, phosphorus_imsil, arsenic_weak, see README.md).
Phases 6a-9a (2026-11-17: splitting, the 2-D map, the page, packaging) added no comparison with measurements: their gates compare the code with itself, and Phase 6b with another simulation (Hobler and Poetzl 1991), VALIDATION.md. So nothing below changed.
Errors (Phase 5az): the scatter of a level depth at 102,400 ions is 0.6-2.3 % of the depth; a result within about 4 % of the 10 % line is not decided. No dependence on the ion number was found (bounded at about 2 %); six borderline results re-run with 16 times the ions kept their state.

## How to read the settings
- srim = the default stopping (SRIM-2013), right for amorphous targets and off axis.
- preset 'boron_imsil' = IMSIL's published boron channel stopping (the user's choice for boron).
- IMSIL P set = IMSIL's published phosphorus channel stopping (stopping='hobler', hobler_table='imsil').
- default rule / weak rule = how strongly accumulated damage knocks ions out of channels: the code's
  default (rho_a = 2e22 cm^-3) or five times weaker (rho_dechannel = 2 N_Si; the interstitial mode
  with vacant sites removed behaves the same).

## Amorphous targets (SRIM-2013 physics)
| Data | Setting | Result | Where |
|---|---|---|---|
| SRIM-2013 itself (lunasrim, 47 cases) | default | statistically the same; ion by ion in sequential mode | Phase 1 |
| As 180 keV into amorphous Si, SIMS (Cai Fig. 7) | default | range +4.9 %, straggling -4 %; profile about 60 A deeper around the maximum | Phase 5aa |
| B 35 keV into preamorphised Si, SIMS (Park 1991 Fig. 8) | default | +1 % at 1e18, -7 % at 1e17 | Phase 5ag |

## Boron in (100) silicon
| Data | Setting | Result | Where |
|---|---|---|---|
| 1e13, 15 / 35 / 80 keV, on axis and 7/30 (Cai Figs. 1, 3; oxide 16 A stated) | srim | off axis fits; on axis 11-22 % too shallow | Phase 5f |
| the same | preset | every level of all six curves within 10 % | Phase 5k |
| 1e13, 17-150 keV on axis (Hobler 1990) | preset | within 8 % at 45-150 keV; 12-14 % too shallow at 17 keV (oxide assumed 20 A) | Phase 5o |
| 1e13, 17-150 keV along <111> (Hobler 1990 Fig. 5; same source as the <100> edges) | preset | real (111) wafer (Phase 5bi): edges -5.6 to +3.2 % at all four energies (srim: 15-23 % too shallow); emulated then (Phase 5ac): within 5 % | Phases 5ac, 5bi |
| 150 keV, 0-1.2 deg off <111> (Hobler 1990 Fig. 4) | preset | peak-to-shoulder ratio within 0.1 decade up to 0.8 deg; 0.2 decades low at 1.2 deg at fixed depths (0.1 once the 3 % range deficit is allowed for) | Phase 5ad |
| 5 keV, on axis and 7/7 (Cai Fig. 4) | preset | within 7 % IF the oxide was 16 A (not stated for these samples) | Phase 5x |
| <110> direction, 15-80 keV (Cai Fig. 2) | preset, and the two Hobler-Poetzl 1991 sets | 31-66 % too deep with all three, by one factor close to sqrt 2: within about 10 % if those samples were (100) wafers tilted 45 deg (the caption says zero tilt). Since Phase 5bk: the independent <110> data of Hobler 1995 FIT the preset (two rows below), so this is a disagreement with this one figure, cause unknown | Phases 5l, 5ab, 5ac, 5bk |
| the same on a real (110) wafer (option of Phase 5bh) | preset | unchanged: +32 to +56 % too deep (times cos 45: -7 to +10 %); srim 11-25 % too shallow | Phase 5bj |
| 20 keV, 1e13 and 1e14, along [110], [100], a (111) plane and [211] on real (110) / (100) wafers (Hobler 1995; INDEPENDENT <110> data) | preset | every level within 8.5 % in all four directions (srim 8-46 % too shallow): the <110> excess above is a disagreement with Cai's Fig. 2 only | Phase 5bk |
| the same at 1e15 and 1e16 (on axis, dose rate below 0.1 uA/cm^2) | preset + dose model, default rule | NOT fitted: channeled part 2.4-3 times too small. With dechanneling='interstitial' (f_rec 1/8, N_sat 4e21): 16 of 17 level depths within 10 %; weak rule: 7 of 8 on two curves; the channeled share is then 1.2-1.7 times too large at 1e15. (Klein's 15 keV series, Phase 5bd: default mildly shallow, weak rule 8-27 % too deep: one rule does not fit both) | Phase 5bk |
| one de-channeling strength for both Klein 1991 (15 keV) and Hobler 1995 (20 keV), on axis, 1e15-8e15 | preset + dose model, strengths 2e22 (default), 4e22, 7e22, 1e23, and the paper's mechanism | NONE fits both: Klein at most 4e22 (only 4e22 fits both of its curves), Hobler at least 7e22 (the weak rule 1e23 comes closest). Not in the model: dose rate, implanter, wafer temperature | Phase 5bl |
| all of the <100> and off-axis boron data above, 5-150 keV | the two Hobler-Poetzl 1991 sets | same as the preset within about 4 points | Phase 5ab |
| 5e14-8e15, 15 keV at 7/30 and 15-80 keV at 1/0 (Tian Figs. 9, 10) | preset + dose model, default rule | 2-5 % RMS on every curve | Phases 5p, 5s |
| the same | preset + weak rule | off axis as good; near axis 9-31 % too deep on a bare surface (oxide not stated) | Phase 5v |
| the same | KADM (kinetic damage model) | 7-13 % too shallow near axis | Phases 5p, 5q |
| 80 keV on axis, 2e15 and 5e15 (Tian Fig. 10b; oxide 16 A assumed, as in Cai's simulations) | preset + default rule | every level within 7 % | Phase 5ae |
| the same | preset + weak rule | every level within 10 %, deep side at the upper levels | Phase 5ae |
| screen-oxide trends, 1e14 (Park 1991) | default | all five stated trends reproduced (signs, not magnitudes) | Phase 5i |
| 80 keV, 1e14, bare and through 10 / 20 / 40 nm of thermal oxide (stated), 0/0 and 7/30 (Park 1991 Figs. 2, 3) | preset | all eight curves within 6 %; oxide-induced shift 119 % (0/0) and 86 % (7/30) of the measured size (srim: one curve of eight, 30-35 % of the shift) | Phase 5af |
| 35 keV, 1e14: bare 0/0; through 40 nm oxide at 0/0 and 7/30 (Park 1991 Fig. 6) | preset | bare 0/0 within 5 %; through oxide within 3-9 % (srim: 9-24 % too shallow) | Phase 5ag |
| 35 keV, 1e14: bare at 7/30, two decades below the maximum (Park 1991 Fig. 6) | preset | 11-18 % too shallow (range: two figures of the paper label the curves in opposite ways) | Phase 5ag |
| 35 keV on axis, 2.3e13, HF-cleaned (Posselt 2005) | preset | level depths within 4 %, plateau within 8 % in concentration (srim: 16-23 % too shallow) | Phase 5aj |
| 35 keV on axis, 5.6e15 (Posselt 2005) | preset | default rule 13-21 % too shallow near the top whatever the oxide; weak rule 12-21 % too deep on a 0-5 A surface, within 8 % with 15 A | Phase 5aj |
| 15 keV on axis, 1e13 / 5e14 / 2e15 / 8e15 (Klein 1991 Fig. 3a; oxide not stated, 10 A inferred) | preset + default rule | 1e13, 5e14, 2e15 fit (within about 8 %); 8e15 9-13 % too shallow (fits on a bare surface); the change of depth with dose is reproduced. The 1e13 and 8e15 curves are the data of Klein 1990 and Tian Fig. 9a (same or sister measurements): new are 5e14 and 2e15 | Phase 5bd |
| the same | preset + weak rule | 2e15 and 8e15 8-27 % too deep (at 15 keV with a 10 A oxide) | Phase 5bd |

## Phosphorus in (100) silicon
| Data | Setting | Result | Where |
|---|---|---|---|
| 25 keV, 1e13, [100] / 7 deg / [110] (Herzog 1995) | IMSIL P set | channelled range right; fit depends on the unstated oxide (0 or 10 A); the 7 deg fit needs the wafer rotation assumed (tilt towards the flat; not stated; 18-32 % too shallow at the two other rotations tried); measured curves hold 0.92-1.04 of the stated dose | Phases 5n, 5ah |
| 25 keV, 1e13, (110) wafer: 7 deg from [100]; along a {111} plane; along [211] (Herzog 1995 b, e, f) | IMSIL P set | 7 deg: within 10 % with 10 A oxide and weak rule; plane and [211]: shape right, concentration on the channeled shoulder within about +-50 %: no fit by the 10 % rule | Phases 5ah, 5ai |
| 25 keV, 1e14 and 1e15 (Herzog) | default rule | tail 15-27 % too shallow | Phase 5r |
| the same | weak rule, 10 A oxide | 15 of 18 depth ratios fit; three misses of 10-13 % | Phases 5r, 5u |
| 140 keV, 5e13 and 5e15 at 300-350 C, no damage (Posselt 2003; oxide 15 A assumed by the authors) | IMSIL P set | all four curves fit | Phase 5w |
| the same | srim | 11-22 % too shallow on axis | Phase 5w |
| 140 keV, room temperature, on axis, 6e13 and 5e15 (Posselt) | default rule | 20-33 % too shallow; wrong sign of the temperature effect at low dose | Phase 5w |
| the same | IMSIL P set + weak rule, 15 A oxide | all 12 levels within 10.3 %; right sign | Phase 5w |
| 80 keV, 5e14 (Tian Fig. 4; oxide not stated) | IMSIL P set + weak rule | 7/30: 2 %; on axis: 35 % too deep on a bare surface | Phase 5v |
| second-hand SIMS, 15-100 keV (Cai phosphorus paper) | IMSIL P set | tail and off-axis right; first level off at 15 and 50 keV | Phase 5m |

## Implant sequences (one implant's damage acting on the next; option prior_damage, off by default)
| data | setting | result | phase |
|---|---|---|---|
| B 35 keV 5.6e15 then As 50 keV; As 50 keV then B 35 keV; on axis (Posselt 2005): change of depth caused by the first implant | weak rule, 5 A oxide | the change: 5 of 6 curves within 10 % (mean 4-5 %). The second profile itself: boron after arsenic within 9 %, arsenic after boron off by up to 11-22 % | Phase 5ak |
| the same | default rule | 0 of 6 (mean 13-28 %) | Phase 5ak |

## Stated 10 nm oxide, 7 deg tilt (Bohmayr 1995; Phase 5ap): all three ions
| Data | Setting | Result | Where |
|---|---|---|---|
| B 40 keV, 5e13 | boron_imsil | fits (within 6 %) with the twist read as 0; with twist 45 one level at -13 %; default up to 11 % too shallow | Phase 5ap |
| P 50 keV, 3e14 | phosphorus_imsil | five of six levels within 4 %, one at +14 +- 7 %; default 18-24 % too shallow in the tail | Phase 5ap |
| As 50 keV, 1e14 | arsenic_weak | fits (within 8 %); default 10-12 % too shallow at two levels: a gain of 2-5 points only | Phase 5ap |
| As 30 keV, 1e14, 30 deg tilt | any | 10-14 % too shallow, the same with every setting and with the amorphous engine; matches if run at 7 deg tilt; the dissertation's own simulation at 30 deg is within 3-6 %: open (geometry of the figure, simulator difference, or SIMS depth) | Phase 5ap |
| B 280 keV, 5e13 | default (the preset refuses above about 150 keV) | within 8 % | Phase 5ap |
| B 5 and 10 keV, bare | default / boron_imsil | 13-30 % too deep against one SIMS curve; a second SIMS of the same implant lies deeper: no verdict | Phase 5ap |

## BF2 in (100) silicon (opt-in: ion 'BF2' with bf2_damage='bohmayr'; boron atom only; Phase 5ar)
| Data | Setting | Result | Where |
|---|---|---|---|
| BF2 65 keV, 5e14 and 2e15, 1 / 0 (Tian Fig. 7a; two levels each) | model A + boron_imsil | 3-10 % too deep (one level at +9.6 %: a marginal fit; 3-7 % with 16 A oxide); without the fluorine damage 28-41 % too deep | Phase 5ar |
| the same, 8e15 (one level, 4 points) | model A + boron_imsil | +5 % | Phase 5ar |
| BF2 40 keV, 5e13, 7 / 63, 10 nm oxide (Bohmayr) | model A + boron_imsil | 12-15 % too shallow at three levels; boron alone, or model A with the weak rule, fits | Phase 5ar |
| BF2 65 keV, 1e13, 1 / 0 (Tian) | any | no fit: 26-33 % low at 60 nm bare, 27-37 % high with 16 A oxide | Phase 5ar |
| BF2 amorphous-layer thickness, 15-65 keV, 5e14-8e15 (Tian Fig. 8, 11 points) | model A + boron_imsil, default criterion | too thin: 25-49 % at 5e14, 10-28 % at 15 and 35 keV; within 4 % of RBS only at 65 keV, 2e15-8e15; 2 of 5 RBS and 0 of 6 reflectometry points fitted (one more of each but for 0.2 nm of rounding). With the criterion 0.1 N_Si instead (addition): 9 of 11 | Phase 5as |
| BF2 amorphous-layer thickness, 5 / 10 keV at 5e14 and 20 keV at 1e15 (values quoted in Tian 2004) | model A + boron_imsil, default criterion (boron below the validated energy range) | 20 keV 1e15: -8 % (fits); 5e14: 5 keV -46 %, 10 keV -93 % as fixed (a reading artefact: the layer is broken by one bin; its end is at 9.4 nm against 9.2 measured). At 5e14 the simulated damage in the measured layer lies at the threshold (median 0.17-0.23 N_Si at 5-65 keV), so the thickness depends strongly on the threshold | Phase 5bn |
| BF2 35 keV, 1e14 and 8e15, 0 / 0 and 8 / 30 (Gupta 1992 Fig. 3a; oxide 1 nm, divergence, -20 C stated; depth scale good to 10 %) | model A + boron_imsil | by the rule as fixed (102,400 ions): 0 of 4 fitted, two of them for lack of ions. Addition with 1.6 million ions: 8e15 on axis fitted (six levels within 6 %); both 8 / 30 curves inside 10 % but borderline (3-10 % shallow); 1e14 on axis 9-15 % too deep | Phase 5ay |
| the same | boron alone (no fluorine damage) | 1e14 at 8 / 30 fits (addition); the other three 14-59 % too deep | Phase 5ay |
| the same, errors redone (Phase 5az) | model A + boron_imsil | 1e14 at 8 / 30 and 8e15 on axis fitted; 8e15 at 8 / 30 on the line (-9.6 %); 1e14 on axis 9-15 % too deep; harm on no curve | Phase 5az |
| BF2 35 keV, 1e13 (boron at 7.9 keV, low dose), 0 / 0 and 8 / 30 (Gupta) | model A + boron_imsil | 8 / 30 fitted (5-7 % shallow); 0 / 0 12-15 % too deep | Phase 5ay |
| BF2 35 and 65 keV, 1e13: boron concentration at 1500 / 2000 A against tilt 0-10 deg at rotations 0 and 45 (Gupta Fig. 4, contour map; concentration good to 50 %, depth to 10 %) | model A + boron_imsil | 35 keV: on axis 1.2 times the map, beyond 4 deg 0.4-0.55 times (all within the depth-scale error); 65 keV: six of seven points within a factor 1.5; plateau at rotation 0 consistent. Trend verdict: mixed; at the nominal depth the fall with tilt is about twice too fast along rotation 45 at both energies, but a 10 % depth change removes it | Phase 5bb |

## Tilt angle, amorphous silicon (Claudio 2004; Phase 5aq)
| Data | Setting | Result | Where |
|---|---|---|---|
| Sb 70 keV, R_p at tilt 15 / 30 / 45 deg relative to tilt 0 | amorphous engine | within 2-5 % (measured slightly shallower): the measurement follows cos(tilt); at 60 deg 12 % off | Phase 5aq |
| B 10 keV, the same | amorphous engine | 15 deg within 1 %; 30 and 45 deg 5-8 % off, does not agree by the pre-set rule (measured falls faster than cos(tilt)); at 60 deg 28 % off | Phase 5aq |

## Amorphous-layer thickness by the opt-in energy criterion (Phase 5au)
| Data | Setting | Result | Where |
|---|---|---|---|
| As 15-180 keV, 1e14-8e15 (Tian Fig. 3, 13 points) | criterion='energy', 300 K | 10-54 % too thin, no layer at 1e14; 0 of 13 fitted (default criterion: 2 of 13, within 17 % at most points from 5e14 up) | Phase 5au |
| P 140 keV, about 5e15 (Posselt 2003: 280 nm) | criterion='energy' | 200-213 nm, 24-29 % too thin (default: 287-305 nm, fits) | Phase 5au |

## Boron 15 / 35 keV, 1e13, tilt 0 / 4 / 9 deg, rotation 0 / 30 deg (Klein, Park, Tasch 1990; Phase 5aw)
| Data | Setting | Result | Where |
|---|---|---|---|
| off axis (tilt 4, 9), eight curves | boron_imsil, bare | 4 of 8 within 10 %; the others 10.6-14 % off (too shallow at rotation 30) | Phase 5aw |
| the same | boron_imsil, 15 A oxide (oxide not stated) | 8 of 8 within 8 % | Phase 5aw |
| on axis, 15 and 35 keV | boron_imsil | 15 keV within 7 %; 35 keV +3 to +10 %; default 11-21 % too shallow | Phase 5aw |
| off axis, eight curves | boron_imsil, 10 A oxide (inferred from sister wafers) + divergence 0.5 deg half angle (stated) | 7 fitted, 1 undecided (15 keV 30/4: 9-10 % too shallow), 0 missed; 6 / 1 / 1 with the other reading of the divergence; by the plain rule of Phase 5aw 7 of 8 at either reading | Phase 5ax |
| on axis, 15 and 35 keV | the same | both within 6 % | Phase 5ax |

## Tilt angle 0-60 deg, junction depth at 1e18 (Claudio 2004; Phase 5at)
| Data | Setting | Result | Where |
|---|---|---|---|
| B 10 keV and Sb 70 keV, 5e14, amorphised Si, tilt 0-60 | amorphous engine | within 7 % (B) and 3 % (Sb) at all tilts; boron dose loss reproduced | Phase 5at |
| B 10 keV, 5e14, (100) Si, on axis | boron_imsil | -2 % bare, -10 % with 15 A oxide (default -19 / -23 %) | Phase 5at |
| the same, tilt 45 and 60 | boron_imsil | within 7 %, except along <110> (twist 45 at tilt 45: 2.3 times too deep; twist not stated) | Phase 5at |
| the same, tilt 15 and 30 | boron_imsil | 11-31 % too shallow at every twist and oxide (13-32 % without damage); the thesis's own simulator matches the measurement, so this leans towards too little channeling in this code at intermediate tilts; no setting of the code closes the gap (119-164 nm against 177), but Bohmayr's 10 keV profile at 7 deg (128 nm at the same concentration per dose) disagrees with these wafers and is matched within 6 % | Phases 5at, 5av |

## Arsenic in (100) silicon (channel stopping: opt-in since Phase 5ao, hobler_table='imsil'; rows say which stopping)
| Data | Setting | Result | Where |
|---|---|---|---|
| 1e12-1e13, 5 / 15 / 100 keV off axis (Cai Figs. 6, 8) | srim, no damage | fits (within 4-11 %) | Phases 5x, 5aa |
| 1e12-1e13, on axis, 5-180 keV (Cai Figs. 5, 8) | srim, no damage | does not fit: too shallow at 5 and 15 keV (to -26 %), +14 to +18 % at 180 keV | Phases 5x, 5aa |
| the same, 1e13 | srim + default rule | 34-47 % too shallow on axis; 12-22 % off axis at 15 keV | Phase 5x |
| 50 keV, 1e14-5e14 (Tian Figs. 1, 2) | srim + default rule | 10-25 % too shallow off axis, 32 % near axis | Phases 5a, 5s |
| the same | srim + weak rule | off axis 4-9 %; near axis 21 % too deep (bare) / 8 % too shallow (16 A oxide) | Phase 5v |
| 50 keV on axis, 8e10-1.2e12, HF-cleaned (Posselt 2005) | default (srim), 5 A oxide assumed | right down to a tenth of the maximum; deep tail 15-22 % short (maximum range too short); very sensitive to the oxide | Phase 5aj |
| 50 keV on axis, 1.2e13-1.3e14 (Posselt 2005) | default dose model | 18-45 % too shallow: de-channeling far too strong | Phase 5aj |
| the same | weak rule (rho_dechannel = 2 N_Si) | with the assumed 5 A oxide: fits 7.6e13 and 1.3e14, 1.2e13 within 12 %; without oxide up to 22 % too deep, with 15 A 10-23 % too shallow | Phase 5aj |
| 50 keV on axis, all five fluences 8e10-1.3e14 (Posselt 2005) | one unverified table reading (a_keV_H) + weak rule, 5 A oxide | four of five curves within 10 %, the fifth -10.4 % at one level (default stopping: three of five); not confirmed by Cai's arsenic curves (Phase 5am: 0 of 5 with the weak rule); not adopted | Phases 5al, 5am |
| 50 keV on axis, five fluences (Posselt 2005), 5 A oxide | IMSIL arsenic stopping (Bohmayr Table 2.5) + weak rule | 3 of 5 curves within 10 % (1.2e13, 7.6e13, 1.3e14); the two lowest fluences 12-13 % too shallow at the top level; deep tail within 1-3 % (srim + weak rule: also 3 of 5, tail 11-17 % short) | Phase 5ao |
| 1e13 (Cai 1999), 16 A oxide | IMSIL arsenic stopping | fits 15 keV 8/30, 50 keV on axis without damage, 180 keV on axis with the weak rule; 100 keV 8/30 7-13 % too shallow; 50 keV on axis with the weak rule 14-15 % too shallow below the top | Phase 5ao |
| 15-180 keV, 1e13, on axis and 8/30 (Cai 1999), 16 A oxide | default rule | fails every curve (on axis 5-47 % too shallow at 5, 10 and 16 A oxide), any stopping | Phase 5am |
| the same, on axis | weak rule | 180 keV: fits with a 10 A oxide (16 A: 8-10 % too shallow); 50 keV: no fit at 5, 10 or 16 A (profile too steep), there the table readings without damage fit at 16 A | Phase 5am |

### Arsenic against tilt and rotation, 15 / 50 / 180 keV, 1e14 (Yang 1992; oxide 1 nm and divergence stated; Phase 5ba)
| Data | Setting | Result | Where |
|---|---|---|---|
| twelve curves: three energies x tilt 0, tilt 2, tilt 10 at rotation 0, tilt 10 at rotations 22 / 45 | preset arsenic_weak | VERDICT AS FIXED: 5 fitted, 1 undecided, 3 missed within 20 %, 3 missed (tilt 0: none of 3; tilt 2: 1 + 1 undecided; tilt 10: 4 of 6) | Phase 5ba |
| the same | optional channel stopping + weak rule | 6 fitted, 2 undecided, 2 within 20 %, 2 missed | Phase 5ba |
| the same | default | none fits: up to 46 % too shallow | Phase 5ba |
| read by energy (after the result): 50 and 180 keV off axis (six curves) | preset | five fit (within 8 %), one on the line (-11 % at 1e16); the rotation effect at tilt 10 is reproduced | Phase 5ba |
| 50 and 180 keV on axis | preset / with channel stopping | 9-20 % too shallow below 1e17 / every level within 8 % | Phase 5ba |
| 15 keV, all four curves | preset, and with channel stopping | no fit (15-23 % too deep at the upper levels off axis; channel stopping worse); NOT CLEAN: that panel holds at most 75 % of the stated dose | Phase 5ba |

## Amorphous layers (dose model)
| Data | Setting | Result | Where |
|---|---|---|---|
| RBS damage edge (75 %), As 50 keV and P 80 keV at 5e14, 7 / 30 (Tian Figs. 2b, 4b) | presets, the code's criterion | about 3 % (default: 3-6 %) | Phase 5bg |
| the same, P 80 keV near axis (1 / 0) | preset / default | 13 % too deep / 1 % | Phase 5bg |
| RBS damage edge, As 50 keV 1e14 | any | 34-37 % too deep against a reading of 375 +- 70 A (too early in dose) | Phase 5bg |
| RBS damage profiles, B 15 / 35 / 80 keV at 8e15 (Tian Fig. 9b: 85-90 % damaged) | any | too low: the model's boron damage saturates at 40 % of the criterion; the RBS, allowing for its background, shows between 48 and 90 %. Kinetic model (single runs): 100 %, edges 21-61 % deeper | Phase 5bg |

| Data | Setting | Result | Where |
|---|---|---|---|
| P 140 keV, 5e15: 280 nm by RBS/C (Posselt) | default criterion | 284-304 nm | Phase 5y |
| As 15-180 keV, 5e14-8e15, RBS (Tian Fig. 3) | default criterion (0.2 of the atom density) | 11-17 % too thick | Phase 5z |
| the same | criterion 0.4 | within 6 % at five of six points | Phase 5z |
| As 50 keV, 1e14 (near threshold) | any criterion tested | too thick (22-65 % against RBS) | Phase 5z |
| the same points by differential reflectometry | - | the two techniques disagree with each other; no criterion fits both | Phase 5z |
| boron | default numbers | the model never reaches the criterion; Tian reports amorphisation near 7e15 | Phase 5y |

## What this adds up to
- Usable now, with stated limits: amorphous targets; boron at 15-150 keV on and off the <100> axis
  with the preset (<111>: checked with the (111) wafer option in Phase 5bi: edges within 6 %), low and high dose (statistical dose model); at 5 keV only if the surface oxide
  was about 16 A (not stated for that data set). BF2 with the opt-in damage numbers: within about 15 % at 35-65 keV from
  1e14 to 8e15 (Phases 5ar, 5ay). Arsenic with the preset off axis at 50 and 180 keV, 1e14 (Phase 5ba).
- Close, awaiting a decision: phosphorus with the IMSIL stopping and the weak rule (needs a thin
  oxide; never a complete pass).
- Not solved: arsenic on axis (the optional channel stopping repairs the tail at 50 and 180 keV, Phase 5ba, but leaves the
  top of low-dose profiles 11-13 % shallow, Phase 5ao; no setting fits all curves); arsenic at 15 keV, 1e14 (no fit; the one
  data set is not clean) and at 30 deg tilt; boron below about 15 keV off axis (two data sets lean towards "fades too
  fast with tilt", one fits; none decides: Phases 5ap, 5av, 5ay, 5bb); boron along <110> (a factor sqrt 2 against the
  one data set: geometry question); KADM for boron; the right
  strength of the de-channeling rule as ONE number for all species (boron wants the default,
  phosphorus and arsenic want less); the amorphisation criterion near threshold.
- Errors (Phase 5az): the statistical error of a level depth is 0.3-2.3 % of the depth; the error printed for a single
  run in the older logs is unreliable one by one. Six borderline verdicts re-run with 16 times the ions did not change.
- Blocked on papers: Hobler, J. Appl. Phys. 77, 3697 (1995); Simionescu et al., NIM B 100, 483 and
  B 106, 47 (1995); Tian's thesis.

## Two-dimensional profiles (Phase 6b): SIMULATION AGAINST SIMULATION, not a measurement
| what is compared | setting | how well | where |
|---|---|---|---|
| B 5 keV at a mask edge, four published simulated maps (Hobler and Poetzl 1991, Figs. 2, 3, 4, 6), outermost contour (four decades below the top) | their own stopping set (hobler1991), no damage, ideal mask | depth far from the edge within 1-2 nm (7 nm with the thick oxide); sideways reach under the mask about 30 % shorter to 7 % longer depending on bin size, mostly shorter, +- 10-20 nm; their three trends reproduced | Phase 6b |
| measured 2-D profiles | - | none exists for an ideal mask; nothing sideways is checked against an experiment | Phase 6b |
