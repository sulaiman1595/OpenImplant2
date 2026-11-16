"""Phase 5ar: digitise the four SIMS (dashed) curves of Tian et al. 1998, Fig. 7(a): BF2 65 keV, tilt / rotation 1 / 0,
1e13, 5e14, 2e15, 8e15 cm^-2 (boron concentration).  Uses the digitiser of Phase 5a (validation/phase5a/digitise.py)
with the configuration below; guides read by eye on a gridded view, used only to attribute dash fragments.
Beyond about 0.13 um the three high-dose curves run together inside the noise of the simulated histograms: masked.
usage: python validation/phase5ar/digitise_tian7a.py     (writes data/tian1998/fig7a_*.csv, fig7a.json, overlays/fig7a.png here)
"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import digitise as D
D.OVL = os.path.join(here, 'overlays')
CFG = dict(page=10, box=(350, 1200, 240, 910), x=(0.0, 0.25, 0.05), y=(15.0, 22.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
           cond='BF2 65 keV, tilt/rot 1/0; doses 1e13, 5e14, 2e15, 8e15 cm^-2 (boron)', edge=22, tol=10,
           masks=[(0.115, 0.25, 20.3, 22.0),        # legend
                  (0.0, 0.10, 15.0, 16.9),          # text block
                  (0.0, 0.075, 20.9, 22.0), (0.135, 0.25, 19.5, 20.3), (0.0, 0.06, 17.95, 18.6), (0.06, 0.125, 18.0, 19.0),   # labels and arrows
                  (0.132, 0.25, 17.9, 19.3)],       # the three high-dose tails merge inside the histogram noise
           guides={'sims_8e15': [(0.004, 20.35), (0.0095, 20.53), (0.03, 20.95), (0.051, 21.14), (0.073, 21.04), (0.089, 20.81), (0.105, 20.35),
                                 (0.114, 19.95), (0.124, 19.43), (0.133, 19.03)],
                   'sims_2e15': [(0.004, 19.8), (0.0095, 20.01), (0.03, 20.38), (0.051, 20.53), (0.073, 20.41), (0.089, 20.18), (0.105, 19.81),
                                 (0.118, 19.43), (0.130, 19.09)],
                   'sims_5e14': [(0.004, 19.0), (0.0095, 19.26), (0.03, 19.60), (0.051, 19.78), (0.073, 19.81), (0.089, 19.61), (0.105, 19.38),
                                 (0.121, 19.09), (0.133, 18.86)],
                   'sims_1e13': [(0.008, 16.95), (0.0095, 17.07), (0.025, 17.54), (0.051, 17.82), (0.073, 17.88), (0.105, 17.77), (0.136, 17.67),
                                 (0.168, 17.54), (0.200, 17.31), (0.232, 17.19), (0.248, 17.1)]},
           notes='Guides estimated by eye. The SIMS curves largely coincide with the UT-MARLOWE histograms near the maxima; flat parts have gaps.')
if __name__ == '__main__':
    D.run('fig7a', CFG)
