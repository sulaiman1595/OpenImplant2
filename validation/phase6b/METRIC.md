# Phase 6b - two-dimensional profile at a mask edge on a flat wafer: fixed BEFORE any run

Written 2026-11-17 on branch phase6b-mask-edge, committed before the code is run. The user: "Ok do as you recommend"
(scope put to him: a mask edge on a flat wafer in 2-D first, not full shapes such as trenches).

## Sources (R2, R3), all read before this file was written
- G. Hobler, H. Poetzl, IEDM 1991, pp. 693-696 (refs/IEEE; read in full, Figs. 2-7 looked at on the page image). States:
  the 2-D results "have been obtained by convolution of point responses assuming an impenetrable mask"; limits named by
  the authors: ions that pass through or are scattered out of the mask are neglected, and implantation damage is
  neglected ("reduction of the lateral tails is likely to be smaller, as the crystal is less damaged below the mask").
  Figs. 2-7: contours of log10(concentration [cm^-3] / dose [cm^-2]), boron, (100) silicon with 1.5 nm native oxide.
- K. M. Klein et al., IEDM 1991, pp. 697-700; Mat. Res. Soc. Symp. Proc. 235, 217 (1992); Nucl. Instr. Meth. B 79, 651
  (1993) (refs/uploaded_2026-11-16; all three READ IN FULL 2026-11-17, text layer; the file names still say NOT_READ).
  UT-MARLOWE: the ion positions of one small entry area are repeated over the open window and projected on the plane
  of the cross-section; mask impenetrable with a vertical edge; the shadow of a mask of finite thickness "is easily
  accounted for"; lateral functions taken at 1e13 cm^-2 "where the effect of cumulative damage may be neglected".
  All three state that no measurement of 2-D profiles with the needed resolution existed.
- Simionescu, Hobler, von Criegern (ESSDERC; read earlier, re-read 2026-11-17): one lateral-SIMS curve (As 160 keV,
  1e16), dominated by ions scattered out of the mask side wall (mask contour from TEM, not given as numbers).
So: there is NO measured two-dimensional profile to compare with under an ideal mask. The check against publications
is code against code (Hobler-Poetzl Figs. 2, 3, 4, 6), reported without a pass mark.

## What is built (new module openimplant/mask2d.py; no existing code is changed, so the default path is untouched)
mask_edge(result, opening=(a, b), edge_angle=..., mask_thickness=..., lateral_edges=..., depth_edges=...):
the 2-D concentration in the cross-section perpendicular to a straight mask edge, from the ion list of a finished
one-dimensional run, by summing the point responses over the entry positions in the open region (Hobler and Poetzl
1991). The sum over entry positions is done exactly (for every ion the length of overlap between the open region,
shifted by the ion's sideways displacement, and each lateral bin): no random entry points, no added noise.
  u = lateral coordinate perpendicular to the mask edge (A); the open region is a <= u <= b (either may be infinite).
  edge_angle (deg, REQUIRED) = angle between the mask edge and the primary flat; u = y cos(edge_angle) + z sin(edge_angle)
  with y, z the lateral axes of the engines (y perpendicular to the flat, z along it): a beam with twist = edge_angle
  is tilted towards +u. (100) wafer, flat along [011]: edge_angle 0 = edge along <110>, 45 = edge along <100>.
Labelled choices of this code (R4):
 (i) the mask is ideal: every ion that meets it is removed (as in all four papers); no ion passes through it or is
     scattered out of its side wall;
 (ii) mask_thickness (A) is a REQUIRED input (0 allowed). With a thickness the walls are vertical and the shadow is the
     geometric one of the beam AXIS (tilt, twist must then be given): the open region at the surface is cut by
     thickness x tan(tilt) x cos(twist - edge_angle) on the side the beam comes from. The spread of the shadow by the
     beam divergence is not modelled;
 (iii) damage: summing point responses is exact only if the target is the same everywhere sideways. A run with damage
     accumulation is REFUSED unless lateral_damage='uniform' is given: then the damage profile of the 1-D run (full dose
     everywhere) is used for every ion, which over-states the damage near and under the mask edge (Hobler and Poetzl:
     the lateral tails are then reduced too much). Not validated in that mode;
 (iv) dopant that stops in the oxide is in the map at its depth; the map shows atoms under the mask too (the wafer
     surface, with its oxide, continues under the mask);
 (v) errors from the same interleaved groups of ions as the 1-D profile (R7).
Accepted: results of implant_si, simulate_si (dose given) and of the amorphous engine (simulate; dose given).
Refused: trajectory-splitting results and implant_kadm results (not built). No command line in this phase.

## Gate (validation/phase6b/gate6b.py), criteria fixed here
A. IDENTITIES (exact arithmetic; tolerance 1e-10 relative to the largest value of the profile), on a crystal run
   (B 15 keV 1e13, tilt 4 / twist 30, oxide 10 A, preset boron_imsil, damage off, 102,400 ions) and an amorphous run
   (As 50 keV into Si, tilt 7, 100,000 ions), edge_angle 0 and 37:
   A1. two complementary half-plane masks add up to the 1-D profile in every bin;
   A2. the map of an opening summed over all lateral bins (range wider than every ion's displacement) x bin width
       = 1-D profile x width of the opening;
   A3. a column 2 um inside a half-plane opening = the 1-D profile.
B. KNOWN ANSWER: 1,000,000 synthetic ions with Gaussian sideways displacement (sigma 300 A) at one depth: the lateral
   dose at a half-plane edge against dose x 0.5 erfc(u / (sqrt 2 sigma)), 40 bins of 50 A: chi-square over the bins
   (errors from the groups), PASS if p > 0.001. Also exact: ions displaced by +d along y only shift the edge by d at
   edge_angle 0, by d cos(60 deg) at 60, by 0 at 90, and by -d at 180.
C. DIRECTIONS (frame and sign), B 15 keV, tilt 7, no damage, oxide 10 A, preset boron_imsil, 51,200 ions, on the (100)
   wafer and on wafer='110', flat=(0, 0, 1), twist 0 and 90: mean displacement of the stopped ions along the beam's
   azimuth positive by more than 5 errors; across it zero within 3.5 errors (the plane of tilt is a mirror plane of
   the lattice in all four cases).
   C2 (trend of Klein et al., IEDM 1991, Fig. 4: B 15 keV, tilt 7, 1e13, edge along <110>; beam towards the mask against
   away from it): dose under the mask larger with the beam towards the mask, by more than 5 errors.
   C3: a mask of thickness t with the beam towards the open side: the whole map is the thin-mask map with the opening
   cut by t tan(tilt) (exact, 1e-10).
D. SRIM: amorphous case KP_As50_Si_7deg of Gate 1: lateral dose at a half-plane edge (edge_angle 0, beam towards the
   mask) built from the ions of the fast engine against the same built from the cached run of the untouched lunasrim
   engine (validation/phase1/refs), 30 bins of 50 A about the edge; two-sample chi-square with group errors, PASS if
   p > 0.001; and the dose under the mask, |z| < 3.
E. CODE AGAINST CODE, no pass mark: Hobler and Poetzl 1991, Figs. 2, 3, 4, 6 (B 5 keV; 7 / 45 with the edge along [001]
   = edge_angle 45; 7 / 45 with the edge along [011] = edge_angle 0; tilt 0 with the edge along [001]; and Fig. 2 with
   an 11.6 nm oxide). Settings: their own stopping set of that paper (stopping='hobler', hobler_table='hobler1991'),
   oxide 15 A (116 A for Fig. 6), damage off, mask thickness 0, beam tilted TOWARDS the mask (the paper gives the
   axis of the projection, [010], not its sense: a reading; the other sense is run as well and printed);
   our Debye temperature and vibration amplitude (theirs are not in that paper). Bins 100 A x 100 A (theirs are not
   stated). Quantity: the reach under the mask (largest lateral distance from the edge, at any depth) of the contours
   log10(C / dose [cm^-1]) = 1, 2, 3, 4, with errors from 8 groups; from the figure only the OUTERMOST contour (label
   1) is read (pixel reading against the 100 nm scale bar, validation/phase6b/read_hp91.py; reading error stated
   there; their contours are visibly noisy). Printed: our reach, their reach, the ratio; and whether the three
   statements of their text hold in our runs (edge along [001] reaches further than along [011]; tilt 0 reaches less
   than tilt 7; the 11.6 nm oxide increases the reach). Also printed with preset boron_imsil. Fig. 7 (140 keV) not run.
DEFAULT PATH (R6): no existing module is edited; pytest (101 + the new tests) and `git diff master --stat` showing no
   change under openimplant/ other than new files is the regression of this phase.

## Not claimed
No comparison with a measurement (none exists for an ideal mask). Nothing about real mask shapes, side-wall
scattering, transmission through the mask corner, or the lower damage under the mask at high dose.

## Amendment before the gate was run (2026-11-17)
Done before this amendment: one trial of 204,800 ions with the settings of Fig. 2 to see that the function runs and how
long a run takes (6 s; it printed a reach of 115 +- 13 nm for the outermost contour), and the figure reading
(read_hp91.py: 147, 114, 139, 162 nm for Figs. 2, 3, 4, 6). No gate part was run.
1. Tests B and D: the lateral dose at a mask edge is a running sum over the ions (an ion displaced by d counts in every
   bin up to d), so neighbouring bins are strongly correlated and a chi-square over the bins is not valid. Replaced by:
   in every bin z = difference / error (errors from 50 groups of ions; in D both runs' errors combined); PASS if the
   largest |z| over the bins is below 3.5 (with correlated bins this bound is on the safe side). D also keeps the dose
   under the mask, |z| < 3. The expected value in B is the average of dose x 0.5 erfc over each bin.
2. Test E, added reading: the depth of the same outermost contour far from the mask edge (the 1-D profile), read by
   the same script, so that a difference of the one-dimensional range can be told from a difference of the sideways
   spread. Printed for our runs as well (level 10 cm^-1 on the 1-D profile, 100 A bins).
3. Test E, the sense of the beam for Fig. 3: the edge is along [011], the beam projection along [010] is at 45 deg to
   the lateral axis; both senses (towards / away from the mask) are printed, as for Fig. 2.
