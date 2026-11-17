"""Phase 6b: two-dimensional profile at a mask edge on a flat wafer (post-processing; no engine is changed).

Method (Hobler and Poetzl, IEDM 1991, pp. 693-696, read in full): the 2-D distribution is the "convolution of point
responses assuming an impenetrable mask".  The same is done in UT-MARLOWE (Klein et al., IEDM 1991, pp. 697-700: the
ion positions of a small entry area are repeated over the open window and projected on the cross-section).
Here the sum over the entry positions is done exactly: an ion that stops at the sideways displacement d from its entry
point contributes to the lateral bin [u1, u2] the length of overlap of [u1 - d, u2 - d] with the open region.

Limits (METRIC.md of validation/phase6b; all are stated choices of this code, R4):
 - ideal mask: every ion that meets it is removed; none passes through it or is scattered out of its side wall;
 - a mask of finite thickness has vertical walls and throws the geometric shadow of the beam AXIS (divergence does not
   blur it);
 - a run with damage accumulation is refused unless lateral_damage='uniform' is given (the 1-D damage profile of the
   full dose is then used everywhere, which over-states the damage near and under the edge; Hobler and Poetzl name
   this limit);
 - the wafer surface (with its oxide) continues under the mask; dopant in the oxide is in the map.
"""
import numpy as np


class Mask2DResult(object):
    """conc[lateral bin, depth bin] (atoms/cm^3) and err (standard error, groups of ions); lateral_dose[lateral bin]
    (atoms/cm^2: the map integrated over the depth range given) and lateral_dose_err; u, x: bin centres (A);
    lateral_edges, depth_edges (A); opening = the open region at the wafer surface after the shadow (A)."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def _reach(self, conc, level, edge, side):
        u = self.u
        best = -np.inf
        with np.errstate(divide='ignore'):
            lg = np.log10(conc)
        ll = np.log10(level)
        idx = np.arange(len(u)) if side > 0 else np.arange(len(u))[::-1]
        for k in range(conc.shape[1]):
            row = lg[idx, k]
            above = np.nonzero(row >= ll)[0]
            if not len(above):
                continue
            j = above[-1]
            uj = u[idx[j]]
            if j + 1 < len(idx):                      # interpolate in the logarithm to the next bin outwards
                r2 = row[j + 1] if np.isfinite(row[j + 1]) else row[j] - 3.0
                f = (row[j] - ll) / (row[j] - r2) if row[j] > r2 else 0.0
                uj = uj + f * (u[idx[j + 1]] - uj)
            best = max(best, side * (uj - edge))
        return best

    def reach(self, level, edge, side=1):
        """largest lateral distance (A) from `edge` towards `side` (+1: increasing u, -1: decreasing u), at any depth, at
        which the concentration is still >= level (atoms/cm^3); -> (value, error).  The crossing is interpolated in the
        logarithm between bin centres (if the next bin outwards is empty, it is taken as three decades lower: a choice
        of this code); the error is a delete-one-group jackknife over the groups of ions.  -inf if the level is not
        reached anywhere on that side.  CAUTION (VALIDATION.md, Phase 6b): the reach is a largest value over all depths
        and not a smooth quantity; its error is trustworthy only where the bins at the contour hold many ions
        (hundreds).  At the edge of the statistics (tens of ions per bin) the jackknife gave anything from 0.5 to 19 nm
        for the same kind of contour, and the value itself moved by 10-20 nm with the bin size."""
        v = self._reach(self.conc, level, edge, side)
        g = self.group_conc
        nb = len(g)
        tot = g.sum(axis=0)
        d = np.array([self._reach((tot - g[i]) / (nb - 1), level, edge, side) for i in range(nb)])
        if not np.all(np.isfinite(d)):
            return v, np.nan
        return v, float(np.sqrt((nb - 1) / nb * ((d - d.mean()) ** 2).sum()))


def _ions(result, dose):
    """-> (x, y, z of the stopped ions, group index source = ion index, number of simulated ions, dose, damaged?)"""
    name = type(result).__name__
    if name in ('SplitImplantResult', 'KadmResult'):
        raise ValueError('mask_edge: results of trajectory splitting and of implant_kadm are not supported (not built)')
    try:
        FIN = np.asarray(result.FIN)
    except AttributeError:
        raise ValueError('mask_edge: needs the result of implant_si, simulate_si or simulate (an ion list FIN)')
    if FIN.ndim != 2 or FIN.shape[1] < 5:
        raise ValueError('mask_edge: unexpected ion list')
    rd = getattr(result, 'dose', None)
    if rd is None:
        if dose is None:
            raise ValueError('mask_edge: this result carries no dose; give dose (cm^-2)')
    elif dose is not None and abs(float(dose) - float(rd)) > 1e-12 * float(rd):
        raise ValueError('mask_edge: dose differs from the dose of the run')
    else:
        dose = rd
    gen = getattr(result, 'generated', None)
    damaged = gen is not None and bool(np.any(np.asarray(gen) != 0))
    ok = FIN[:, 4] == 0
    return FIN[ok, 0], FIN[ok, 1], FIN[ok, 2], np.nonzero(ok)[0], len(FIN), float(dose), damaged


def mask_edge(result, opening=None, edge_angle=None, mask_thickness=None, lateral_edges=None, depth_edges=None,
              tilt=None, twist=None, dose=None, lateral_damage=None, nb=20):
    """Two-dimensional concentration in the cross-section perpendicular to a straight mask edge.

    result: a finished run of implant_si, simulate_si or simulate (amorphous); for the last two give dose (cm^-2).
    opening = (a, b): the region NOT covered by the mask, a <= u <= b, in A along the lateral axis u; either end may be
        -numpy.inf / numpy.inf (a single mask edge: (-inf, 0) or (0, inf)).
    edge_angle (deg): angle between the mask edge and the primary flat.  u = y cos(edge_angle) + z sin(edge_angle),
        y perpendicular to the flat, z along it (the lateral axes of the engines), so a beam with twist = edge_angle is
        tilted towards +u.  (100) wafer (flat along [011]): 0 = edge along <110>, 45 = edge along <100>.
    mask_thickness (A): REQUIRED; 0 = no shadow.  With a thickness give the tilt and twist of the run (deg): the
        opening is cut by thickness x tan(tilt) x cos(twist - edge_angle) on the side the beam comes from.
    lateral_edges, depth_edges: bin edges (A); depth from the top surface.
    lateral_damage: must be 'uniform' for a run with damage accumulation (see the module text); refused otherwise.
    -> Mask2DResult.  Concentration = dose x (sum over the ions of the overlap length) / (ions x bin width x bin depth).
    """
    if opening is None or edge_angle is None or mask_thickness is None or lateral_edges is None or depth_edges is None:
        raise ValueError('mask_edge: give opening=(a, b), edge_angle, mask_thickness (0 allowed), lateral_edges, depth_edges')
    a, b = float(opening[0]), float(opening[1])
    if not a < b:
        raise ValueError('mask_edge: opening=(a, b) with a < b')
    t = float(mask_thickness)
    if t < 0:
        raise ValueError('mask_edge: mask_thickness >= 0')
    phi = np.deg2rad(float(edge_angle))
    if t > 0:
        if tilt is None or twist is None:
            raise ValueError('mask_edge: with a mask thickness give tilt and twist of the run (the shadow of the beam axis)')
        s = t * np.tan(np.deg2rad(float(tilt))) * np.cos(np.deg2rad(float(twist)) - phi)
        a, b = a + max(0.0, s), b + min(0.0, s)
    x, y, z, ion, n, dose, damaged = _ions(result, dose)
    if damaged and lateral_damage != 'uniform':
        raise ValueError("mask_edge: this run accumulated damage.  Summing point responses is exact only without damage; "
                         "give lateral_damage='uniform' to use the 1-D damage profile everywhere (it over-states the damage "
                         "near and under the mask edge; Hobler and Poetzl 1991), or run with damage=False")
    if lateral_damage not in (None, 'uniform'):
        raise ValueError("lateral_damage: None or 'uniform'")
    ue = np.asarray(lateral_edges, dtype=np.float64)
    xe = np.asarray(depth_edges, dtype=np.float64)
    if ue.ndim != 1 or xe.ndim != 1 or len(ue) < 2 or len(xe) < 2 or np.any(np.diff(ue) <= 0) or np.any(np.diff(xe) <= 0) \
            or not np.all(np.isfinite(ue)) or not np.all(np.isfinite(xe)):
        raise ValueError('mask_edge: lateral_edges and depth_edges must be increasing and finite')
    nb = int(nb)
    if nb < 2:
        raise ValueError('nb >= 2')
    nu, nx = len(ue) - 1, len(xe) - 1
    G = np.zeros((nb, nu, nx))
    if b > a:
        d = y * np.cos(phi) + z * np.sin(phi)
        k = np.searchsorted(xe, x, side='right') - 1
        inside = (k >= 0) & (k < nx) & (x < xe[-1])
        d, k, g = d[inside], k[inside], (ion[inside] % nb)
        lo, hi = a + d, b + d                       # stopping positions reached from the open region
        cell = g * nx + k
        prev = np.clip(ue[0], lo, hi)
        for j in range(nu):
            cur = np.clip(ue[j + 1], lo, hi)
            G[:, j, :] = np.bincount(cell, weights=cur - prev, minlength=nb * nx).reshape(nb, nx)
            prev = cur
    du = np.diff(ue)[:, None]
    dx = np.diff(xe)[None, :] * 1e-8
    ng = np.array([len(range(i, n, nb)) for i in range(nb)], dtype=np.float64)     # ions per group
    per = dose * G / ng[:, None, None] / du / dx                                  # each group's own estimate
    conc = dose * G.sum(axis=0) / n / du / dx
    err = per.std(axis=0, ddof=1) / np.sqrt(nb)
    ld_g = (per * dx).sum(axis=2)
    return Mask2DResult(conc=conc, err=err, group_conc=per, lateral_dose=(conc * dx).sum(axis=1),
                        lateral_dose_err=ld_g.std(axis=0, ddof=1) / np.sqrt(nb),
                        u=0.5 * (ue[:-1] + ue[1:]), x=0.5 * (xe[:-1] + xe[1:]), lateral_edges=ue, depth_edges=xe,
                        opening=(a, b), edge_angle=float(edge_angle), mask_thickness=t, dose=dose, n_ions=n,
                        lateral_damage=lateral_damage)
