"""Phase 5a, step 2: digitise the measured (dashed) curves of Tian et al. 1998.

usage:  python validation/phase5a/digitise.py [FIG ...]        (default: every figure in FIGS)

Per figure (configuration in FIGS below):
1. Frame: the four frame lines are found as the longest dark rows / columns inside a rough
   box given by hand (pixels of the 300 dpi page image).
2. Axis calibration: the frame edges carry the first and last axis values (read from the tick
   labels and written into FIGS). Major tick marks are detected on all four sides (dark runs
   of 15-30 px pointing into the plot). The calibration uses 3 points per axis (both frame
   edges and the major tick nearest the middle, averaged over the two opposite sides); every
   other detected major tick is a check point, and its residual (detected - predicted) is
   reported: depth axes in % of the axis range, log axes as a concentration factor. Ticks
   that differ from the regular spacing by more than 6 px (a curve crossing the tick) are
   not used.
3. Measured curves are dashed; the simulated (UT-MARLOWE) curves are histograms made of
   horizontal and vertical lines. Every dark run longer than 10 px along a row or a column is
   removed (with a 1 px margin); what remains after a 2x2 opening are dash fragments (and
   text, ticks, arrows, which are masked: a margin of `edge` px inside the frame and the
   rectangles in `masks`, in data units). Each fragment of >= 12 px contributes its centroid.
4. A fragment belongs to a curve if its distance to that curve's guide polyline (`guides`,
   data units, read by eye from a gridded image; only used for this assignment) is below
   `tol` px and smaller than to any other guide. Assigned points are written in data units.
   Dashes nearly parallel to the axes (flat or vertical parts of a curve) are removed with
   the histograms: those parts of a curve have gaps.
5. Error of a point: calibration residual (largest check-point residual of that axis) and
   half the dash thickness (2.5 px) in data units, in quadrature (column err_* in the CSV).

Outputs: data/tian1998/<fig>_<curve>.csv (depth_um, value, err_depth_um, err_log10 or
err_value), data/tian1998/<fig>.json (calibration, residuals, settings, image sha256) and
validation/phase5a/overlays/<fig>.png (assigned points in colour on the original).
"""
import hashlib, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
PAGES = os.path.join(HERE, 'pages')
OUT = os.path.join(ROOT, 'data', 'tian1998')
OVL = os.path.join(HERE, 'overlays')
DASH_HALF_PX = 2.5

# x, y: (value at the first frame edge, value at the last frame edge, major tick step); ylog: y is log10
FIGS = {
    'fig10b': dict(
        page=11, box=(1440, 2290, 1090, 1750),
        x=(0.0, 0.8, 0.2), y=(15.0, 21.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
        cond='B 80 keV, 0/0, (100) Si; doses 1e13, 2e15, 5e15 cm^-2',
        edge=22, tol=12,
        masks=[(0.53, 0.80, 19.4, 21.0),     # legend
               (0.29, 0.50, 15.0, 16.95),    # condition text
               (0.04, 0.28, 17.25, 17.65),   # "1e13" label
               (0.15, 0.50, 17.6, 18.5),     # "2e15", "5e15" labels
               (0.20, 0.36, 18.5, 20.25)],   # arrows to the peaks
        guides={
            'sims_1e13': [(0.0, 15.6), (0.10, 16.2), (0.20, 16.85), (0.30, 17.3), (0.45, 17.32), (0.58, 17.25),
                          (0.643, 17.08), (0.689, 16.68), (0.720, 16.21), (0.731, 15.98), (0.766, 15.70), (0.784, 15.19), (0.80, 15.0)],
            'sims_hidose_upper': [(0.0, 18.3), (0.05, 18.6), (0.10, 19.0), (0.15, 19.4), (0.20, 19.8), (0.25, 20.15), (0.30, 20.38),
                                  (0.35, 20.32), (0.40, 20.0), (0.452, 19.49), (0.504, 19.21), (0.602, 18.63), (0.651, 18.37),
                                  (0.692, 18.03), (0.727, 17.64), (0.751, 17.24), (0.783, 16.78), (0.80, 16.6)],
            'sims_hidose_lower': [(0.0, 18.0), (0.05, 18.15), (0.10, 18.5), (0.15, 18.95), (0.20, 19.3), (0.25, 19.65), (0.30, 19.9),
                                  (0.35, 19.9), (0.40, 19.8), (0.452, 19.49), (0.504, 19.21), (0.560, 18.80), (0.615, 18.26),
                                  (0.657, 17.89), (0.690, 17.42), (0.712, 16.96), (0.743, 16.25), (0.77, 15.6)]},
        notes='The two high-dose SIMS curves (2e15, 5e15) touch near 0.45-0.55 um; the figure does not say '
              'which tail beyond that belongs to which dose. Named upper / lower, not by dose.'),
    'fig1a': dict(page=7, box=(340, 1210, 240, 920), x=(0.0, 0.4, 0.1), y=(16.0, 20.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
                  cond='As 50 keV, 1e14 cm^-2; tilt/rot 1/0 and 7/30', edge=22, tol=12,
                  masks=[(0.17, 0.40, 19.3, 20.0), (0.17, 0.40, 17.75, 18.85), (0.33, 0.40, 18.7, 19.15),
                         (0.095, 0.13, 18.15, 19.7), (0.0, 0.075, 16.85, 17.15), (0.03, 0.08, 17.1, 17.75),
                         (0.066, 0.088, 17.9, 18.7)],   # last: zone where the two curves separate; dashes not attributable
                  guides={'sims_peak_shared': [(0.0, 17.0), (0.012, 18.8), (0.02, 19.19), (0.039, 19.38), (0.054, 19.12), (0.065, 18.8)],
                          'sims_1_0': [(0.072, 18.55), (0.080, 18.12), (0.107, 18.09), (0.128, 17.84), (0.150, 17.63), (0.184, 17.39),
                                       (0.214, 17.23), (0.245, 17.08), (0.27, 17.0), (0.30, 16.84), (0.343, 16.66), (0.376, 16.62), (0.40, 16.4)],
                          'sims_7_30': [(0.075, 18.3), (0.093, 17.77), (0.101, 17.6), (0.118, 17.3), (0.136, 17.02), (0.153, 16.85),
                                        (0.160, 16.70), (0.190, 16.47), (0.217, 16.28), (0.229, 16.2), (0.241, 16.17), (0.26, 16.0)]},
                  notes='Both SIMS curves coincide up to about 0.065 um (rising edge and peak): digitised once as sims_peak_shared. Between 0.066 and 0.088 um they separate and the dashes cannot be attributed: masked.'),
    'fig2a': dict(page=7, box=(1420, 2300, 240, 920), x=(0.0, 0.3, 0.1), y=(15.0, 21.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
                  cond='As 50 keV, 7/30; doses 1e14 and 5e14 cm^-2', edge=22, tol=12,
                  masks=[(0.13, 0.30, 19.4, 20.6), (0.24, 0.30, 18.9, 19.4), (0.0, 0.13, 15.4, 16.95), (0.093, 0.26, 18.6, 18.95),
                         (0.015, 0.083, 17.45, 17.8), (0.035, 0.062, 17.8, 18.55)],
                  guides={'sims_5e14': [(0.0, 18.6), (0.0085, 19.24), (0.0298, 20.10), (0.0363, 20.07), (0.0531, 19.90), (0.0647, 19.63), (0.0713, 19.40),
                                        (0.0773, 19.16), (0.0829, 18.90), (0.0890, 18.66), (0.0942, 18.44), (0.1020, 18.19), (0.1093, 17.95), (0.125, 17.64)],
                          'sims_1e14': [(0.0, 18.3), (0.0093, 18.66), (0.0337, 19.37), (0.0472, 19.24), (0.0539, 19.07), (0.0597, 18.88), (0.0661, 18.64),
                                        (0.0736, 18.37), (0.0801, 18.14), (0.0874, 17.75), (0.0951, 17.72), (0.1034, 17.54), (0.1127, 17.39), (0.1214, 17.23),
                                        (0.1314, 17.10), (0.1405, 16.99), (0.1489, 16.91), (0.1581, 16.76), (0.1719, 16.68), (0.1826, 16.62), (0.1907, 16.47),
                                        (0.1986, 16.38), (0.2071, 16.42), (0.2134, 16.33), (0.2209, 16.16), (0.2359, 16.13), (0.2497, 16.07), (0.2548, 15.92),
                                        (0.2713, 15.90), (0.2891, 15.82), (0.30, 15.8)]},
                  notes='The 5e14 SIMS tail beyond 0.125 um runs inside the UT-MARLOWE histograms: digitised up to 0.125 um only.'),
    'fig4a': dict(page=8, box=(1430, 2290, 240, 910), x=(0.0, 0.6, 0.2), y=(16.0, 20.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
                  cond='P 80 keV, 5e14 cm^-2, (100) Si; tilt/rot 0/0 (1/0 in panel b) and 7/30', edge=22, tol=12,
                  masks=[(0.27, 0.56, 18.85, 19.7), (0.0, 0.25, 16.0, 17.3), (0.02, 0.11, 17.55, 17.85), (0.12, 0.20, 17.75, 18.48),
                         (0.43, 0.52, 18.35, 18.7), (0.345, 0.46, 17.97, 18.6)],
                  guides={'sims_peak_unattributed': [(0.0, 18.4), (0.03, 19.0), (0.056, 19.45), (0.086, 19.64), (0.105, 19.6), (0.15, 19.3)],
                          'sims_0_0': [(0.168, 19.36), (0.1925, 19.08), (0.23, 18.7), (0.258, 18.36), (0.271, 18.25), (0.281, 18.18), (0.299, 18.06),
                                       (0.315, 18.0), (0.328, 17.9), (0.334, 17.83), (0.363, 17.76), (0.374, 17.69), (0.3925, 17.65), (0.416, 17.585),
                                       (0.429, 17.45), (0.4527, 17.50), (0.4835, 17.39), (0.5175, 17.26), (0.548, 17.17), (0.577, 17.21), (0.6, 17.15)],
                          'sims_7_30': [(0.1847, 18.85), (0.1933, 18.68), (0.215, 18.25), (0.2555, 17.62), (0.2806, 17.40), (0.30, 17.15),
                                        (0.3355, 16.95), (0.3743, 16.86), (0.3895, 16.80), (0.4036, 16.6), (0.43, 16.45), (0.47, 16.3), (0.5, 16.25)]},
                  notes='Rising edge and peak: the two SIMS curves are about 0.3 decade apart on the rising edge but cannot be told apart: '
                        'sims_peak_unattributed. The 7/30 curve reaches its noise floor near 2e16 cm^-3 beyond about 0.45 um.'),
    'fig5a': dict(page=9, box=(350, 1200, 240, 910), x=(0.0, 0.4, 0.1), y=(16.0, 21.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
                  cond='P 50 keV, 2e15 cm^-2, (100) Si; tilt/rot 0/0 (1/0 in panel b) and 7/30', edge=22, tol=10,
                  masks=[(0.2, 0.40, 19.75, 20.5), (0.0, 0.21, 16.3, 17.7), (0.05, 0.12, 18.7, 19.0), (0.27, 0.33, 18.85, 19.05),
                         (0.245, 0.31, 18.08, 18.75)],
                  guides={'sims_peak_unattributed': [(0.0, 19.5), (0.02, 20.0), (0.05, 20.35), (0.07, 20.4), (0.09, 20.3), (0.11, 19.9),
                                                     (0.1238, 19.5), (0.1307, 19.3), (0.1377, 19.1), (0.145, 18.95)],
                          'sims_0_0': [(0.150, 18.92), (0.1582, 18.75), (0.1664, 18.62), (0.1874, 18.29), (0.2142, 18.02), (0.2237, 17.97), (0.2608, 17.73),
                                       (0.2738, 17.63), (0.2881, 17.62), (0.3055, 17.47), (0.3169, 17.49), (0.3287, 17.43), (0.3452, 17.39), (0.3560, 17.39),
                                       (0.3695, 17.27), (0.3851, 17.15), (0.40, 17.1)],
                          'sims_7_30': [(0.1512, 18.67), (0.1596, 18.43), (0.1665, 18.24), (0.1807, 17.90), (0.2060, 17.55), (0.2221, 17.30), (0.2286, 17.29),
                                        (0.25, 17.0), (0.2729, 16.79), (0.3003, 16.52), (0.32, 16.4), (0.35, 16.3)]},
                  notes='Peak and start of the falling edge (to 0.145 um): the two curves cannot be told apart (sims_peak_unattributed). The 7/30 curve '
                        'reaches its noise floor (about 2e16 to 6e16 cm^-3) beyond about 0.25 um.'),
    'fig9a': dict(page=11, box=(350, 1210, 240, 920), x=(0.0, 0.7, 0.2), y=(17.0, 22.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
                  cond='B 8e15 cm^-2, 1/0; energies 15, 35, 80 keV', edge=22, tol=12,
                  masks=[(0.0, 0.70, 21.25, 22.0), (0.42, 0.70, 20.4, 21.25), (0.05, 0.20, 20.95, 21.3), (0.0, 0.235, 17.0, 18.85),
                         (0.235, 0.31, 18.05, 18.3), (0.52, 0.62, 19.75, 20.1), (0.495, 0.55, 19.12, 19.75)],
                  guides={'sims_15keV': [(0.0, 20.2), (0.0376, 20.93), (0.0674, 21.09), (0.0817, 20.93), (0.10, 20.6), (0.12, 20.0), (0.1609, 19.42),
                                         (0.1839, 19.13), (0.2068, 18.82), (0.24, 18.4), (0.2512, 17.99), (0.2616, 17.61), (0.2696, 17.45), (0.2735, 17.27), (0.28, 17.0)],
                          'sims_35keV': [(0.03, 19.6), (0.0634, 20.25), (0.08, 20.44), (0.12, 20.7), (0.169, 20.78), (0.2048, 20.44), (0.2228, 20.17),
                                         (0.2455, 19.78), (0.2563, 19.6), (0.272, 19.38), (0.2842, 19.21), (0.3006, 19.01), (0.3214, 18.84), (0.3309, 18.76),
                                         (0.3960, 18.18), (0.4066, 17.99), (0.4290, 17.68), (0.4346, 17.55), (0.45, 17.2)],
                          'sims_80keV': [(0.0, 18.9), (0.0317, 18.98), (0.0522, 19.16), (0.0878, 19.42), (0.1073, 19.56), (0.15, 19.9), (0.2344, 20.45),
                                         (0.2635, 20.60), (0.3271, 20.63), (0.3876, 20.22), (0.4029, 20.03), (0.4239, 19.77), (0.4603, 19.33), (0.4753, 19.16),
                                         (0.4870, 19.01), (0.52, 18.7), (0.5972, 18.18), (0.6096, 18.10), (0.6282, 18.08), (0.6347, 17.94), (0.6468, 17.83),
                                         (0.68, 17.5), (0.70, 17.3)]},
                  notes='SIMS dashes lie mostly on the UT-MARLOWE histograms: fewer points survive; the condition text overlaps the 15 keV tail near 0.24-0.3 um.'),
    'fig10a': dict(page=11, box=(1430, 2290, 240, 910), x=(0.0, 0.3, 0.1), y=(16.0, 22.0, 1.0), ylog=True, xunit='um', yunit='cm^-3',
                   cond='B 15 keV, 7/30; doses 5e14, 2e15, 8e15 cm^-2', edge=22, tol=10,
                   masks=[(0.15, 0.30, 20.6, 21.5), (0.02, 0.19, 18.55, 18.95), (0.045, 0.07, 18.95, 19.75), (0.0, 0.16, 16.3, 18.1),
                          (0.17, 0.27, 19.25, 20.1)],
                   guides={'sims_8e15': [(0.0, 20.0), (0.0105, 20.15), (0.0224, 20.70), (0.0279, 20.82), (0.0501, 20.99), (0.0525, 21.07), (0.0715, 20.98),
                                         (0.0935, 20.74), (0.0972, 20.69), (0.1038, 20.50), (0.1158, 20.21), (0.125, 20.0)],
                           'sims_2e15': [(0.0, 19.5), (0.0098, 19.91), (0.0155, 19.98), (0.0283, 20.18), (0.0418, 20.34), (0.0538, 20.47), (0.0616, 20.40),
                                         (0.0839, 20.28), (0.0927, 20.08), (0.1071, 19.83), (0.1203, 19.51), (0.125, 19.4)],
                           'sims_5e14': [(0.0, 18.8), (0.0104, 19.28), (0.0214, 19.56), (0.0305, 19.70), (0.0523, 19.84), (0.0637, 19.83), (0.0940, 19.46),
                                         (0.1089, 19.25), (0.1131, 19.12), (0.125, 18.95)]},
                   notes='Digitised up to 0.125 um only: beyond it the three SIMS tails run close together among noisy histogram bins and the '
                         'dashes cannot be attributed to a dose. Tails NOT digitised.'),
    # ---- RBS amorphisation panels (Phase 5c): linear y axis, amorphisation percentage
    'fig1b': dict(page=7, box=(300, 1200, 1080, 1780), x=(0.0, 1200.0, 200.0), y=(0.0, 100.0, 20.0), ylog=False, yticks=[20.0, 40.0, 60.0, 80.0, 100.0], maxsize=110, xunit='A', yunit='percent',
                  cond='As 50 keV, 1e14 cm^-2; tilt/rot 1/0 and 7/30 (RBS)', edge=14, tol=12, masks=[], guides={}),
    'fig2b': dict(page=7, box=(1400, 2290, 1080, 1780), x=(0.0, 1500.0, 250.0), y=(0.0, 100.0, 20.0), ylog=False, yticks=[20.0, 40.0, 60.0, 80.0, 100.0], maxsize=110, xunit='A', yunit='percent',
                  cond='As 50 keV, 7/30; doses 1e14 and 5e14 cm^-2 (RBS)', edge=14, tol=9,
                  masks=[(780, 1500, 60, 105), (0, 470, 0, 55), (170, 340, 52, 70), (760, 1250, 46, 72)],
                  guides={'rbs_1e14': [(300, 92), (350, 80), (400, 73), (450, 62), (480, 50), (510, 38), (540, 30), (575, 24), (610, 20),
                                       (650, 15), (700, 13), (740, 10)],
                          'rbs_5e14': [(480, 92), (560, 88), (600, 84), (640, 78), (670, 72), (700, 62), (730, 50), (760, 44), (790, 34),
                                       (830, 27), (880, 20), (920, 14), (960, 12), (1000, 10)]},
                  notes='Falling edges only (the plateau is noise around 100 %). The simulated curves are slanted solid lines here; where a '
                        'dash lies on the solid line the two cannot be told apart (they coincide within the line width there).'),
    'fig4b': dict(page=8, box=(1400, 2290, 1070, 1770), x=(0.0, 3000.0, 500.0), y=(0.0, 100.0, 20.0), ylog=False, yticks=[20.0, 40.0, 60.0, 80.0, 100.0], maxsize=110, xunit='A', yunit='percent',
                  cond='P 80 keV, 5e14 cm^-2; tilt/rot 1/0 and 7/30 (RBS)', edge=14, tol=12, masks=[], guides={}),
    'fig9b': dict(page=11, box=(300, 1200, 1100, 1800), x=(0.0, 6000.0, 1000.0), y=(0.0, 100.0, 20.0), ylog=False, yticks=[20.0, 40.0, 60.0, 80.0, 100.0], maxsize=110, xunit='A', yunit='percent',
                  cond='B 8e15 cm^-2, 1/0; energies 15, 35, 80 keV (RBS)', edge=14, tol=12, masks=[], guides={}),
}


def calibrate_ticks(e0, first, values, ticks_a, ticks_b):
    """axis whose far frame edge is not a labelled value (the RBS panels end above 100 %): the
    frame edge at pixel e0 carries `first`; `values` are the labelled major ticks in order away
    from that edge.  Their pixel positions are the detected ticks of the side that shows exactly
    len(values) ticks; ticks of the other side within 6 px are averaged in.  Fit pixel = a + b v
    through the edge, the middle and the last labelled tick; the other ticks are check points."""
    sides = [np.sort(t)[::(1 if len(t) and abs(np.sort(t)[0] - e0) < abs(np.sort(t)[-1] - e0) else -1)] for t in (ticks_a, ticks_b)]
    ref = [t for t in sides if len(t) == len(values)]
    if not ref:
        raise RuntimeError('no side with exactly %d major ticks' % len(values))
    det = {}
    for v, px in zip(values, ref[0]):
        det[v] = [t for side in sides for t in side if abs(t - px) <= 6]
    vmid = values[len(values) // 2 - (1 if len(values) % 2 == 0 else 0)]
    b, a = np.polyfit([first, vmid, values[-1]], [e0, np.mean(det[vmid]), np.mean(det[values[-1]])], 1)
    res = [(v, t, t - (a + b * v)) for v in det if v not in (vmid, values[-1]) for t in det[v]]
    return a, b, res, det


def frame(dark, box):
    x0, x1, y0, y1 = box
    sub = dark[y0:y1, x0:x1]
    rows = np.where(sub.sum(1) > 0.6 * sub.shape[1])[0] + y0
    cols = np.where(sub.sum(0) > 0.6 * sub.shape[0])[0] + x0
    groups = lambda v: [g.mean() for g in np.split(v, np.where(np.diff(v) > 3)[0] + 1)]
    r, c = groups(rows), groups(cols)
    return c[0], c[-1], r[0], r[-1]          # left, right, top, bottom (line centres)


def tick_positions(dark, start, along, inward, lo, hi, minlen=15, maxlen=30):
    """centres of tick marks: dark runs perpendicular to the frame side.  along: 'x' or 'y';
    start: coordinate just inside the frame line; inward: +1 / -1"""
    lens = []
    for p in range(int(lo), int(hi)):
        n = 0
        while n < 60:
            q = int(start + inward * n)
            if not (dark[q, p] if along == 'x' else dark[p, q]):
                break
            n += 1
        lens.append(n)
    lens = np.array(lens); out = []; i = 0
    while i < len(lens):
        if lens[i] >= minlen:
            j = i
            while j < len(lens) and lens[j] >= minlen:
                j += 1
            if lens[i:j].max() <= maxlen:
                out.append(lo + i + (j - i - 1) / 2.0)
            i = j
        else:
            i += 1
    return np.array(out)


def calibrate_axis(e0, e1, first, last, step, ticks_a, ticks_b):
    """frame edges at pixels e0, e1 carry the values first, last; major ticks every `step`.
    Fit pixel = a + b * value through the two edges and the detected major tick nearest the
    middle; every other detected major tick is a check point.  Returns a, b, residuals."""
    vals = [v for v in np.arange(np.ceil(first / step - 1e-9) * step, last, step) if first + 1e-9 < v < last - 1e-9]
    exp = {v: e0 + (v - first) / (last - first) * (e1 - e0) for v in vals}
    det = {}
    for t in list(ticks_a) + list(ticks_b):
        v = min(exp, key=lambda w: abs(exp[w] - t))
        if abs(exp[v] - t) <= 6:
            det.setdefault(v, []).append(t)
    if not det:
        raise RuntimeError('no major ticks found')
    vmid = min(det, key=lambda v: abs(v - (first + last) / 2))
    b, a = np.polyfit([first, vmid, last], [e0, np.mean(det[vmid]), e1], 1)
    res = [(v, t, t - (a + b * v)) for v in det if v != vmid for t in det[v]]
    return a, b, res, det


def dash_points(dark, L, R, T, B, edge, maxsize=None):
    """maxsize (px): drop larger fragments; used where the simulated curve is a slanted solid line (RBS
    panels), which survives the removal of axis-aligned runs as large connected pieces"""
    sub = dark[int(T) + 2:int(B) - 1, int(L) + 2:int(R) - 1].copy()
    oy, ox = int(T) + 2, int(L) + 2

    def runs(m, minlen):
        """(row, start, end) of dark runs longer than minlen along the rows of m"""
        out = []
        for i, row in enumerate(m):
            d = np.diff(np.r_[0, row.astype(np.int8), 0]); s = np.where(d == 1)[0]; e = np.where(d == -1)[0]
            out += [(i, a0, b0) for a0, b0 in zip(s, e) if b0 - a0 > minlen]
        return out

    def removal(m, other_long, minlen=10, dashmax=30):
        """mask of runs to remove: every run longer than minlen, except a run of at most dashmax px
        that touches no long perpendicular line at either end (a flat dash; histogram steps
        always end on a perpendicular line)"""
        out = np.zeros_like(m)
        for i, a0, b0 in runs(m, minlen):
            if b0 - a0 <= dashmax:
                ends = other_long[max(i - 3, 0):i + 4, max(a0 - 3, 0):a0 + 3].any() or other_long[max(i - 3, 0):i + 4, max(b0 - 3, 0):b0 + 3].any()
                if not ends:
                    continue
            out[i, a0:b0] = True
        return out
    long_h = np.zeros_like(sub); long_v = np.zeros_like(sub)
    for i, a0, b0 in runs(sub, 10):
        long_h[i, a0:b0] = True
    for i, a0, b0 in runs(sub.T, 10):
        long_v[a0:b0, i] = True
    rm = removal(sub, long_v) | removal(sub.T, long_h.T).T
    rm = ndi.binary_dilation(rm, structure=np.ones((3, 3)))
    rest = ndi.binary_opening(sub & ~rm, structure=np.ones((2, 2)))
    lab, n = ndi.label(rest, structure=np.ones((3, 3)))
    sizes = ndi.sum(rest, lab, range(1, n + 1)); cents = ndi.center_of_mass(rest, lab, range(1, n + 1))
    pts = [(cx + ox, cy + oy) for (cy, cx), s in zip(cents, sizes) if s >= 12 and (maxsize is None or s <= maxsize)]
    return [(x, y) for x, y in pts if L + edge < x < R - edge and T + edge < y < B - edge]


def seg_dist(p, poly):
    p = np.asarray(p); best = 1e9
    for a, b in zip(poly[:-1], poly[1:]):
        a, b = np.asarray(a), np.asarray(b); ab = b - a
        t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-12), 0, 1)
        best = min(best, np.linalg.norm(p - (a + t * ab)))
    return best


def run(name, cfg):
    img_path = os.path.join(PAGES, 'page%02d.png' % cfg['page'])
    gray = Image.open(img_path).convert('L'); dark = np.asarray(gray) < 128
    L, R, T, B = frame(dark, cfg['box'])
    # ticks: bottom (pointing up), top (down), left (right), right (left); start just inside the 3 px line
    tb = tick_positions(dark, B - 3, 'x', -1, L + 5, R - 5); tt = tick_positions(dark, T + 3, 'x', +1, L + 5, R - 5)
    tl = tick_positions(dark, L + 3, 'y', +1, T + 5, B - 5); tr = tick_positions(dark, R - 3, 'y', -1, T + 5, B - 5)
    (x0, x1, sx), (y0, y1, sy) = cfg['x'], cfg['y']
    ax, bx, resx, detx = calibrate_axis(L, R, x0, x1, sx, tb, tt)
    if 'yticks' in cfg:
        ay, by, resy, dety = calibrate_ticks(B, y0, cfg['yticks'], tl, tr)
    else:
        ay, by, resy, dety = calibrate_axis(B, T, y0, y1, sy, tl, tr)      # pixel rows run downwards: bottom = first value
    dx = dy = 1.0                       # b is in pixels per unit value
    to_x = lambda px: (px - ax) / bx
    to_y = lambda py: (py - ay) / by
    to_px = lambda d: (ax + d[0] * bx, ay + d[1] * by)
    rx = max([abs(r) for _, _, r in resx] or [0.0]); ry = max([abs(r) for _, _, r in resy] or [0.0])
    cal = dict(frame_px=dict(left=L, right=R, top=T, bottom=B),
               x=dict(first=x0, last=x1, tick_step=sx, px_per_unit=bx, check_residuals_px=[round(r, 2) for _, _, r in resx],
                      max_residual_px=rx, max_residual_pct_of_range=100 * rx * dx / abs(bx) / (x1 - x0)),
               y=dict(first=y0, last=y1, tick_step=sy, log10=cfg['ylog'], px_per_unit=by,
                      check_residuals_px=[round(r, 2) for _, _, r in resy], max_residual_px=ry,
                      max_residual=(10 ** (ry * dy / abs(by)) if cfg['ylog'] else ry * dy / abs(by)),
                      max_residual_kind='factor' if cfg['ylog'] else 'value'))
    passed = (cal['x']['max_residual_pct_of_range'] <= 1.0 and
              (cal['y']['max_residual'] <= 1.05 if cfg['ylog'] else 100 * ry * dy / abs(by) / (y1 - y0) <= 1.0))
    # candidate dash points, masks
    pts = dash_points(dark, L, R, T, B, cfg['edge'], cfg.get('maxsize'))
    def masked(d):
        return any(m[0] <= d[0] <= m[1] and m[2] <= d[1] <= m[3] for m in cfg['masks'])
    guides_px = {c: [to_px(p) for p in g] for c, g in cfg['guides'].items()}
    assigned = {c: [] for c in guides_px}; unassigned = []
    for p in pts:
        d = (to_x(p[0]), to_y(p[1]))
        if masked(d):
            continue
        dist = {c: seg_dist(p, g) for c, g in guides_px.items()}
        c = min(dist, key=dist.get)
        (assigned[c] if dist[c] <= cfg['tol'] else unassigned).append(p if dist[c] > cfg['tol'] else (p, d))
    ex = np.hypot(rx, DASH_HALF_PX) * dx / abs(bx); ey = np.hypot(ry, DASH_HALF_PX) * dy / abs(by)
    os.makedirs(OUT, exist_ok=True); os.makedirs(OVL, exist_ok=True)
    files = {}
    for c, lst in assigned.items():
        lst.sort(key=lambda q: q[1][0])
        f = os.path.join(OUT, '%s_%s.csv' % (name, c)); files[c] = len(lst)
        with open(f, 'w', newline='\n') as fh:
            fh.write('# Tian et al. 1998 %s, curve %s (%s); digitised by validation/phase5a/digitise.py\n' % (name, c, cfg['cond']))
            fh.write('depth_%s,%s,err_depth_%s,%s\n' % (cfg['xunit'], 'log10_conc' if cfg['ylog'] else 'value', cfg['xunit'], 'err_log10' if cfg['ylog'] else 'err_value'))
            for _, (dd, vv) in lst:
                fh.write('%.5f,%.4f,%.5f,%.4f\n' % (dd, vv, ex, ey))
    meta = dict(figure=name, condition=cfg['cond'], image=os.path.relpath(img_path, ROOT).replace('\\', '/'),
                image_sha256=hashlib.sha256(open(img_path, 'rb').read()).hexdigest(), calibration=cal,
                calibration_passed=bool(passed), point_error=dict(depth=ex, y=ey), settings=dict(edge=cfg['edge'], tol_px=cfg['tol'],
                masks=cfg['masks'], guides=cfg['guides'], dash_half_px=DASH_HALF_PX), points_per_curve=files,
                unassigned_points=len(unassigned), notes=cfg.get('notes', ''))
    json.dump(meta, open(os.path.join(OUT, name + '.json'), 'w', newline='\n'), indent=1)
    # overlay
    rgb = Image.open(img_path).convert('RGB'); d = ImageDraw.Draw(rgb)
    cols = [(220, 0, 0), (0, 150, 0), (0, 0, 230), (200, 0, 200), (230, 120, 0), (0, 160, 160)]
    for (c, lst), col in zip(assigned.items(), cols):
        g = guides_px[c]; d.line([tuple(map(float, q)) for q in g], fill=col + (0,), width=1)
        for p, _ in lst:
            d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), outline=col, width=3)
    for p in unassigned:
        d.rectangle((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), outline=(150, 150, 150), width=1)
    for m in cfg['masks']:
        a0 = to_px((m[0], m[3])); b0 = to_px((m[1], m[2])); d.rectangle((a0[0], a0[1], b0[0], b0[1]), outline=(255, 190, 0), width=1)
    x0b, x1b, y0b, y1b = cfg['box']
    rgb.crop((x0b, y0b, x1b, y1b)).save(os.path.join(OVL, name + '.png'))
    print('%s: calibration %s | x max residual %.2f px (%.3f %% of range) | y max residual %.2f px (%s %.3f) | points %s | unassigned %d'
          % (name, 'PASS' if passed else 'FLAGGED', rx, cal['x']['max_residual_pct_of_range'], ry, cal['y']['max_residual_kind'],
             cal['y']['max_residual'], files, len(unassigned)))
    return meta


def grid(name, cfg, step_x, step_y, out_dir):
    """helper for writing the guides: calibrated data grid and every candidate dash point on the
    figure, plus a text list of the candidates in data units (nothing is written to data/)"""
    img_path = os.path.join(PAGES, 'page%02d.png' % cfg['page'])
    dark = np.asarray(Image.open(img_path).convert('L')) < 128
    L, R, T, B = frame(dark, cfg['box'])
    tb = tick_positions(dark, B - 3, 'x', -1, L + 5, R - 5); tt = tick_positions(dark, T + 3, 'x', +1, L + 5, R - 5)
    tl = tick_positions(dark, L + 3, 'y', +1, T + 5, B - 5); tr = tick_positions(dark, R - 3, 'y', -1, T + 5, B - 5)
    (x0, x1, sx), (y0, y1, sy) = cfg['x'], cfg['y']
    ax, bx, resx, _ = calibrate_axis(L, R, x0, x1, sx, tb, tt)
    ay, by, resy, _ = calibrate_ticks(B, y0, cfg['yticks'], tl, tr) if 'yticks' in cfg else calibrate_axis(B, T, y0, y1, sy, tl, tr)
    rgb = Image.open(img_path).convert('RGB'); d = ImageDraw.Draw(rgb)
    for v in np.arange(x0, x1 + 1e-9, step_x):
        X = ax + v * bx; d.line((X, T, X, B), fill=(120, 190, 255), width=1); d.text((X + 2, B - 14), '%g' % round(v, 4), fill=(0, 0, 200))
    for v in np.arange(y0, y1 + 1e-9, step_y):
        Y = ay + v * by; d.line((L, Y, R, Y), fill=(255, 180, 120), width=1); d.text((L + 2, Y - 12), '%g' % round(v, 4), fill=(200, 80, 0))
    pts = dash_points(dark, L, R, T, B, cfg.get('edge', 20), cfg.get('maxsize'))
    lines = []
    for X, Y in pts:
        d.ellipse((X - 4, Y - 4, X + 4, Y + 4), outline=(220, 0, 0), width=2)
        lines.append(((X - ax) / bx, (Y - ay) / by))
    for m in cfg.get('masks', []):
        d.rectangle((ax + m[0] * bx, ay + m[3] * by, ax + m[1] * bx, ay + m[2] * by), outline=(255, 190, 0), width=2)
    x0b, x1b, y0b, y1b = cfg['box']
    os.makedirs(out_dir, exist_ok=True)
    rgb.crop((x0b, y0b, x1b, y1b)).save(os.path.join(out_dir, name + '_grid.png'))
    with open(os.path.join(out_dir, name + '_candidates.txt'), 'w', newline='\n') as fh:
        for u, v in sorted(lines):
            fh.write('%.4f %.3f\n' % (u, v))
    print('%s: frame %.1f %.1f %.1f %.1f, x residuals %s, y residuals %s, %d candidates'
          % (name, L, R, T, B, [round(r, 2) for _, _, r in resx], [round(r, 2) for _, _, r in resy], len(pts)))


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--grid':          # --grid FIG STEPX STEPY OUTDIR
        grid(args[1], FIGS[args[1]], float(args[2]), float(args[3]), args[4])
    else:
        for name in (args or [n for n in FIGS if FIGS[n]['guides']]):      # figures without guides are not digitised yet
            run(name, FIGS[name])
