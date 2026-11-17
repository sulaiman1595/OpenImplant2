# Phase 5bm - arsenic on axis, dose series (Yang et al. 1996, Fig. 7): NOT DIGITISABLE, no comparison made

2026-11-16. Step 3 of the plan given to the user after Phase 5bk. No METRIC, no simulation: the data could not be read.

Yang, Morris, Tian, Parab, Tasch, IEEE Trans. Semicond. Manuf. 9, 49 (1996), Fig. 7: SIMS (dotted) and UT-MARLOWE
(solid) for arsenic at tilt 0 / rotation 0: (a) 15 keV at 1e13, 3e13, 5e14, 8e15; (b) 50 keV at 1e13, 1e14, 5e14, 8e15;
(c) 180 keV at 1e13 ... 8e15 (six doses). Looked at on the scan at full resolution (2752 px across the page).
- The dotted SIMS curves cannot be read curve by curve. In the channeling tails the four to six dotted curves lie on top
  of each other and under the solid lines; near the peaks the solid lines hide the dots. (Same situation as Fig. 3(b)
  of Klein 1991, Phase 5bd.)
- Tried (read_bands.py, read_bands.log, overlay_fig7b.png, overlay_fig7c.png): the band of the free dots at fixed depths
  in panels (b) and (c). Axes calibrate well (decade ticks within 0.05 decades). But only 1 to 9 free dots fall in a
  window, and some windows catch the dotted sample line of the legend: not a measurement. No data file was kept.
- What the figure does show to the eye, and is NOT quantified here: at 50 and 180 keV the tails of all doses from 1e14
  up coincide (the tail no longer grows with dose), and the 1e13 tail lies below them.
- Is anything in it new? The 1e13 on-axis curves at 15, 50, 180 keV are conditions of Yang 1992 (Phase 5ba); on-axis
  arsenic at 50 keV up to 1.3e14 is in Posselt 2005 (Phases 5aj, 5al). New would have been 5e14 and 8e15 on axis.
Result: no comparison. Arsenic on axis at high dose stays without data in this project.
To get these curves one needs the numbers: the UT-MARLOWE manual / Yang's thesis, or the authors.
