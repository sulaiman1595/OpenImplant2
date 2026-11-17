import os
import numpy as np
import pytest
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK


def test_debye_table():
    assert abs(C.debye_amplitude(300.0, 490.0, 28.086) - 0.083) < 0.001


def test_energy_balance_and_channeling():
    on = C.simulate_si('B', 10, tilt=0, n_ions=600, thickness=20000)
    off = C.simulate_si('B', 10, tilt=10, twist=30, n_ions=600, thickness=20000)
    for r in (on, off):
        assert abs(r.energy_balance()[1] - 10000.0) < 1e-6
    assert on.stopped()[:, 0].mean() > 1.5 * off.stopped()[:, 0].mean()


def test_every_atom_once_in_randomised_lattice():
    r = C.simulate_si('B', 10, tilt=23, twist=17, n_ions=1500, thickness=20000, sigma_vib=1.0, pmax=C.A_SI)
    s = r.S.sum(0)
    rate = s[CK.C_NCLOSE] / s[CK.C_PATH] / (r.info['atom_density_per_A3'] * np.pi * 0.25)
    assert abs(rate - 1) < 0.03


def test_hobler_needs_explicit_choices():
    with pytest.raises(ValueError):
        C.simulate_si('B', 10, n_ions=8, thickness=1000, stopping='hobler')


def test_implant_without_oxide_and_damage_is_phase3a():
    a = C.simulate_si('As', 30, tilt=7, twist=30, n_ions=640, thickness=3000)
    b = C.implant_si('As', 30, 1e13, tilt=7, twist=30, n_ions=640, depth=3000, damage=False, n_batches=10)
    assert np.array_equal(a.FIN, b.FIN)


def test_dose_makes_amorphous_layer_and_oxide_accounts_for_all_ions():
    lo = C.implant_si('As', 30, 1e12, n_ions=640, depth=3000, n_batches=10)
    hi = C.implant_si('As', 30, 1e15, n_ions=640, depth=3000, n_batches=10, oxide=20.0)
    assert lo.amorphous_layers() == [] and len(hi.amorphous_layers()) == 1
    st = hi.FIN[:, 4]
    assert np.all((st == 0) | (st == 1) | (st == 2))


def test_recombination_parameters_only_for_b_p_as():
    with pytest.raises(KeyError):
        C.implant_si('Sb', 30, 1e14, n_ions=640, depth=3000, n_batches=10)


def test_cascades_keep_ions_and_balance():
    a = C.simulate_si('P', 20, tilt=7, twist=30, n_ions=320, thickness=4000)
    b = C.simulate_si('P', 20, tilt=7, twist=30, n_ions=320, thickness=4000, cascades=True)
    assert np.array_equal(a.FIN, b.FIN)
    s = b.S.sum(0)
    assert abs(b.energy_balance()[1] - 20000.0) < 1e-6
    assert s[CK.C_NVACF] == s[CK.C_NINTF] + s[CK.C_NRECOUT] and s[CK.C_NVACF] > 0


def test_kadm_bookkeeping_and_dose_effect():
    from openimplant.kernels import kadm as KD
    lo = C.implant_kadm('As', 30, 1e13, n_windows=4, depth=2000)
    hi = C.implant_kadm('As', 30, 5e14, n_windows=2, depth=2000)
    for r in (lo, hi):
        s = r.S.sum(0); k = s[CK.C_KADM:CK.C_KADM + KD.NK]
        assert s[CK.C_KFIN_I] + s[CK.C_KFIN_V] + 2 * k[KD.K_REC] + k[KD.K_SURF] + k[KD.K_BULK] == k[KD.K_NADD]
    assert lo.amorphous_layers() == [] and len(hi.amorphous_layers()) >= 1


def test_hobler_refuses_without_table():
    # column and unit given, table missing: still refused (Phase 5a, Q3)
    with pytest.raises(ValueError):
        C.simulate_si('B', 10, n_ions=8, thickness=1000, stopping='hobler',
                      hobler_column='f', hobler_energy_unit='eV')
    r = C.simulate_si('B', 10, n_ions=8, thickness=1000, stopping='hobler',
                      hobler_column='f', hobler_energy_unit='eV', hobler_table='hoessinger')
    assert r.info['stopping'] == 'hobler'


def test_concentration_groups():
    # synthetic final states: 400 ions, 100 per depth 50 / 150 / 250 / 350 A, all stopped
    n = 400
    FIN = np.zeros((n, 5))
    FIN[:, 0] = 50.0 + 100.0 * (np.arange(n) // 100)
    edges = np.array([0.0, 100.0, 200.0, 300.0, 400.0])
    dose = 1e14
    # implant_si: interleaved groups (index modulo nb) span all dose steps; here each group
    # holds 5 ions of every depth, so the groups agree exactly and the error is 0
    r = C.ImplantSiResult(FIN=FIN, dose=dose)
    c, e, deeper = r.concentration(edges, nb=20)
    assert np.allclose(c, dose * 100 / 400 / 1e-6)         # 100 of 400 per bin, bins of 100 A = 1e-6 cm
    assert np.allclose(e, 0.0)
    assert list(deeper) == [400, 300, 200, 100]
    assert [list(g[:3]) for g in C.interleaved(10, 3)] == [[0, 3, 6], [1, 4, 7], [2, 5, 8]]
    # KADM: groups are whole windows; window w holds the ions w*100 ... w*100+99, all at one
    # depth here, so the windows differ and the error is the scatter of the windows
    k = C.KadmResult(FIN=FIN, dose=dose, n_windows=4, ions_per_window=100)
    ck, ek, _ = k.concentration(edges)
    assert np.allclose(ck, c)
    assert np.allclose(ek, dose * np.std([1, 0, 0, 0], ddof=1) / 2 / 1e-6)
    # backscattered (status 1) and transmitted (2) ions are not counted
    F2 = FIN.copy(); F2[::2, 4] = 1; F2[1::4, 4] = 2
    c2, _, d2 = C.ImplantSiResult(FIN=F2, dose=dose).concentration(edges, nb=20)
    assert np.allclose(c2, c / 4) and list(d2) == [100, 75, 50, 25]


def test_kadm_amorphous_is_si():
    # Phase 5b: with the option, interstitials inside amorphous cells are no longer extra partners
    kw = dict(n_windows=2, depth=2000)
    a = C.implant_kadm('As', 30, 5e14, **kw)
    b = C.implant_kadm('As', 30, 5e14, amorphous_is_si=False, **kw)
    c = C.implant_kadm('As', 30, 5e14, amorphous_is_si=True, **kw)
    assert np.array_equal(a.FIN, b.FIN)                       # default = option off
    share = lambda r: r.S.sum(0)[CK.C_KDEFPART] / r.S.sum(0)[CK.C_NCOLL]
    assert a.amorphous_fraction().max() > 0.9                 # the layer is amorphous at this dose
    assert share(c) < 0.25 * share(a)
    assert c.stopped_depths().mean() > a.stopped_depths().mean()


def test_tian1997_damage_model():
    kw = dict(tilt=7, twist=30, n_ions=640, depth=3000, n_batches=10)
    with pytest.raises(ValueError):                           # amorphous_at is not in the paper: required
        C.implant_si('As', 30, 1e14, damage_model='tian1997', **kw)
    a = C.implant_si('As', 30, 1e15, **kw)
    b = C.implant_si('As', 30, 1e15, damage_model='mcimpl', **kw)
    assert np.array_equal(a.FIN, b.FIN)                        # default unchanged
    t = C.implant_si('As', 30, 1e15, damage_model='tian1997', amorphous_at=0.95, **kw)
    assert t.f_rec == 0.6 and abs(t.n_sat - 0.1 * 8 / C.A_SI ** 3 * 1e24) < 1e15
    assert t.frenkel.max() <= t.n_sat * (1 + 1e-12)           # eq. 2 saturates at N_alpha
    assert len(t.amorphous_layers()) == 1
    lo = C.implant_si('As', 30, 1e12, damage_model='tian1997', amorphous_at=0.95, **kw)
    assert lo.amorphous_layers() == []
    # closed form of eq. 2 for one bin: N = N_alpha (1 - exp(-f_rec G / N_alpha))
    assert np.allclose(t.frenkel, t.n_sat * (1 - np.exp(-t.f_rec * t.generated / t.n_sat)), rtol=1e-9)


def test_density_stopping():
    # Phase 5g: explicit choices required; energy balance; random motion keeps the SRIM stopping
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=8, thickness=2000, stopping='density')
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=8, thickness=2000, stopping='density', density_correction='cai_G', density_charge='mean',
                      density_bracket='squared')                     # mean charge needs density_rs0
    E = C.density_setup(5, 11.009, 'cai_G', 'srim', None, None)
    B = C.BASIS_DIAMOND * C.A_SI
    assert CK.ed_density(0.5, 0.5, 0.5, C.A_SI, B, E) == E[2]                          # no atom there: background
    assert CK.ed_density(0.3 / C.A_SI, 0.5, 0.5, C.A_SI, B, E) > 10 * E[2]             # 0.3 A from the atom at (0, a/2, a/2)
    kw = dict(stopping='density', density_correction='cai_G', density_charge='srim')
    r = C.simulate_si('B', 15, tilt=0, n_ions=640, thickness=20000, **kw)
    assert abs(r.energy_balance()[1] - 15000.0) < 1e-6
    # randomised lattice positions sample the cell uniformly: same mean depth as the default stopping
    a = C.simulate_si('B', 15, tilt=23, twist=17, n_ions=3200, thickness=20000, sigma_vib=1.0, pmax=C.A_SI)
    b = C.simulate_si('B', 15, tilt=23, twist=17, n_ions=3200, thickness=20000, sigma_vib=1.0, pmax=C.A_SI, **kw)
    xa, xb = a.stopped()[:, 0], b.stopped()[:, 0]
    assert abs(xb.mean() / xa.mean() - 1) < 4 * np.hypot(xa.std() / xa.mean(), xb.std() / xb.mean()) / np.sqrt(len(xa)) + 0.03
    # on axis the channeled ions lose less: deeper than with the default stopping
    on0 = C.simulate_si('B', 15, tilt=0, n_ions=1600, thickness=20000).stopped()[:, 0].mean()
    assert r.stopped()[:, 0].mean() > on0 * 0.98


def test_hobler_murthy_partition():
    # Phase 5k: IMSIL boron set (Hobler and Murthy 2000) and the partition of the SRIM stopping
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=8, thickness=2000, stopping='hobler_srim')            # table must be chosen
    with pytest.raises(KeyError):
        C.simulate_si('Sb', 15, n_ions=8, thickness=2000, stopping='hobler', hobler_table='imsil')   # boron, phosphorus, arsenic only
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=8, thickness=2000, stopping='hobler', hobler_table='imsil', hobler_energy_unit='keV')
    with pytest.raises(ValueError):                                # Bethe-Bloch interpolation not coded: refuse
        C.simulate_si('B', 1000, n_ions=8, thickness=2000, stopping='hobler', hobler_table='imsil')
    k, a, y, q, u = C.hobler_setup(5, 11.009, 14, None, None, 'imsil')
    assert abs(k / C.lindhard_k(5, 11.009, 14) - 1.5) < 1e-12 and (y, q, u) == (0.15, 0.11, 1.0)
    assert abs(a - 0.8 * 0.8854 * 0.529 / (5 ** 0.23 + 14 ** 0.23) / 0.3) < 1e-12
    # Bethe-Bloch form (Hoessinger eqs. 3.135-3.137): negligible at 80 keV, a third at 2 MeV
    assert abs(C.hobler_se_ratio(5, 11.009, 14, 8e4, k, 0.9) - 1) < 0.005
    assert 0.6 < C.hobler_se_ratio(5, 11.009, 14, 2e6, k, 0.9) < 0.8
    # with a non-local fraction of 1 the partition of the SRIM stopping IS the default path, bit for bit
    C.HOBLER_TABLES['_unit'] = {5: (1.0, 1.0, 1.0, 0.0)}
    try:
        r0 = C.simulate_si('B', 15, tilt=0, n_ions=640, thickness=20000)
        r1 = C.simulate_si('B', 15, tilt=0, n_ions=640, thickness=20000, stopping='hobler_srim', hobler_table='_unit',
                           hobler_column='f', hobler_energy_unit='eV')
        assert np.array_equal(r0.FIN, r1.FIN)
    finally:
        del C.HOBLER_TABLES['_unit']
    # energy balance, and channeled ions go deeper than with the default stopping
    r = C.simulate_si('B', 15, tilt=0, n_ions=1600, thickness=20000, stopping='hobler_srim', hobler_table='imsil')
    assert abs(r.energy_balance()[1] - 15000.0) < 1e-6
    assert r.stopped()[:, 0].mean() > C.simulate_si('B', 15, tilt=0, n_ions=1600, thickness=20000).stopped()[:, 0].mean()


def test_preset_boron_imsil():
    # the preset is exactly stopping='hobler', hobler_table='imsil'; boron only; no mixing with explicit options
    a = C.simulate_si('B', 15, tilt=0, n_ions=320, thickness=20000, preset='boron_imsil')
    b = C.simulate_si('B', 15, tilt=0, n_ions=320, thickness=20000, stopping='hobler', hobler_table='imsil')
    assert np.array_equal(a.FIN, b.FIN)
    with pytest.raises(ValueError):
        C.simulate_si('As', 15, n_ions=8, thickness=2000, preset='boron_imsil')
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=8, thickness=2000, preset='boron_imsil', stopping='density')
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=8, thickness=2000, preset='nope')


def test_imsil_phosphorus():
    # Phase 5m: IMSIL phosphorus set (Herzog et al. 1995) in hobler_table='imsil'
    k, a, y, q, u = C.hobler_setup(15, 30.974, 14, None, None, 'imsil')
    assert abs(k / C.lindhard_k(15, 30.974, 14) - 1.3) < 1e-12 and (y, q, u) == (0.26, 0.05, 1.0)
    assert abs(a - 0.55 * 0.8854 * 0.529 / (15 ** 0.23 + 14 ** 0.23) / 0.3) < 1e-12
    r = C.simulate_si('P', 50, tilt=0, n_ions=640, thickness=30000, stopping='hobler', hobler_table='imsil')
    assert abs(r.energy_balance()[1] - 50000.0) < 1e-6
    assert r.stopped()[:, 0].mean() > C.simulate_si('P', 50, tilt=0, n_ions=640, thickness=30000).stopped()[:, 0].mean()
    with pytest.raises(ValueError):                                # no preset for phosphorus
        C.simulate_si('P', 50, n_ions=8, thickness=2000, preset='boron_imsil')


def test_rho_dechannel_input():
    # Phase 5r: the density of the de-channeling rule as an explicit input; default path unchanged
    kw = dict(tilt=0, twist=0, n_ions=640, depth=4000, n_batches=10)
    a = C.implant_si('P', 25, 1.5e14, **kw)
    b = C.implant_si('P', 25, 1.5e14, rho_dechannel=C.RHO_AMORPH, **kw)
    assert np.array_equal(a.FIN, b.FIN) and np.array_equal(a.frenkel, b.frenkel)
    n_si = 8 / C.A_SI ** 3 * 1e24
    c = C.implant_si('P', 25, 1.5e14, f_rec=0.8, n_sat=n_si, rho_dechannel=2 * n_si, **kw)
    assert c.f_rec == 0.8 and c.amorphous_pairs == n_si and not np.array_equal(a.FIN, c.FIN)
    assert c.FIN[c.FIN[:, 4] == 0, 0].mean() > a.FIN[a.FIN[:, 4] == 0, 0].mean()     # less de-channeling: deeper
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1.5e14, rho_dechannel=0.0, **kw)
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1.5e14, damage_model='tian1997', amorphous_at=0.95, rho_dechannel=5e22, **kw)


def test_default_dose_steps():
    # default 400 dose steps since Phase 5s; chunk is reduced to divide the ions per step and does not change results
    import inspect
    assert inspect.signature(C.implant_si).parameters['n_batches'].default == 400
    kw = dict(tilt=0, twist=0, n_ions=800, depth=4000)
    a = C.implant_si('P', 25, 1.5e15, **kw)                       # 2 ions per step
    b = C.implant_si('P', 25, 1.5e15, n_batches=400, chunk=1, **kw)
    assert np.array_equal(a.FIN, b.FIN) and len(a.history) == 400
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1.5e15, tilt=0, twist=0, n_ions=1000, depth=4000)


def test_dechanneling_interstitial():
    # Phase 5u: defects as added random interstitials (OFF by default); vacancy_sites must be stated
    kw = dict(tilt=0, twist=0, n_ions=800, depth=4000, n_batches=10)
    n_si = 8 / C.A_SI ** 3 * 1e24
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1.5e15, dechanneling='interstitial', **kw)
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1.5e15, vacancy_sites='keep', **kw)
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1.5e15, dechanneling='interstitial', vacancy_sites='keep', rho_dechannel=5e22, **kw)
    a = C.implant_si('P', 25, 1.5e15, **kw)
    assert a.S[:, C.CK.C_NADDI].sum() == 0
    k = C.implant_si('P', 25, 1.5e15, dechanneling='interstitial', vacancy_sites='keep', **kw)
    r = C.implant_si('P', 25, 1.5e15, dechanneling='interstitial', vacancy_sites='remove', **kw)
    assert k.S[:, C.CK.C_NADDI].sum() > 0 and r.amorphous_layers() == []
    assert not np.array_equal(k.FIN, r.FIN) and not np.array_equal(k.FIN, a.FIN)
    # the first dose step sees no damage in either mode: identical ions
    assert np.array_equal(k.FIN[:80], a.FIN[:80])
    # kernel limits: no damage = default path; fully damaged without lattice = every partner at random (statistically)
    st = C.Setup('As', 50, 4000)
    from openimplant import rng
    from openimplant.engine import beam_directions
    s = rng.default_seeds(0, 0); D = beam_directions(3200, 7, 30)[:, :3]; E = np.full(3200, st.e0)
    F0 = st.run(D, E, s, 0)[0]
    F1 = st.run(D, E, s, 0, PD=np.zeros(100), PV=np.zeros(100))[0]
    assert np.array_equal(F0, F1)
    Fa = st.run(D, E, s, 0, PD=np.ones(100))[0]
    Fb = st.run(D, E, s, 0, PD=np.full(100, n_si * 1e-24), PV=np.ones(100))[0]
    assert abs(Fb[Fb[:, 4] == 0, 0].mean() / Fa[Fa[:, 4] == 0, 0].mean() - 1) < 0.03


def test_dechanneling_interstitial_threads():
    kw = dict(tilt=0, twist=0, n_ions=800, depth=4000, n_batches=10, dechanneling='interstitial', vacancy_sites='remove')
    a = C.implant_si('P', 25, 1.5e15, threads=1, **kw)
    b = C.implant_si('P', 25, 1.5e15, threads=4, chunk=8, **kw)
    assert np.array_equal(a.FIN, b.FIN)


def test_amorphous_density_input():
    # the amorphisation criterion as its own input: reading of the damage profile only, the ions are untouched
    kw = dict(tilt=7, twist=30, n_ions=800, depth=2000, n_batches=10)
    n_si = 8 / C.A_SI ** 3 * 1e24
    a = C.implant_si('As', 50, 5e14, **kw)
    b = C.implant_si('As', 50, 5e14, amorphous_density=C.RHO_AMORPH, **kw)
    c = C.implant_si('As', 50, 5e14, amorphous_density=0.8 * n_si, **kw)
    assert np.array_equal(a.FIN, b.FIN) and np.array_equal(a.FIN, c.FIN) and np.array_equal(a.frenkel, c.frenkel)
    assert a.amorphous_layers() == b.amorphous_layers() and len(a.amorphous_layers()) == 1
    assert c.amorphous_layers()[0][1] < a.amorphous_layers()[0][1]            # a higher criterion: a thinner layer
    w = C.implant_si('As', 50, 5e14, rho_dechannel=2 * n_si, **kw)
    assert w.amorphous_layers() == []                                         # the weak rule alone raises the criterion with it
    w2 = C.implant_si('As', 50, 5e14, rho_dechannel=2 * n_si, amorphous_density=C.RHO_AMORPH, **kw)
    assert np.array_equal(w.FIN, w2.FIN) and len(w2.amorphous_layers()) == 1
    i = C.implant_si('As', 50, 5e14, dechanneling='interstitial', vacancy_sites='remove', amorphous_density=C.RHO_AMORPH, **kw)
    assert len(i.amorphous_layers()) == 1
    with pytest.raises(ValueError):
        C.implant_si('As', 50, 5e14, amorphous_density=0.0, **kw)
    with pytest.raises(ValueError):
        C.implant_si('As', 50, 5e14, damage_model='tian1997', amorphous_at=0.95, amorphous_density=2e22, **kw)


def test_command_line_crystal(tmp_path):
    import json
    from openimplant.__main__ import main
    out = str(tmp_path / 'o')
    main(['crystal', 'As', '50', '5e14', '--depth', '2000', '-n', '700', '--steps', '10', '-o', out])
    s = json.load(open(out + '/summary.json'))
    assert s['ions'] == 700 and s['damage'] and len(s['amorphous_layers_A']) == 1
    assert abs(s['fraction_stopped'] + s['fraction_backscattered'] + s['fraction_transmitted'] - 1) < 1e-12
    p = np.loadtxt(out + '/profile.csv', delimiter=',', skiprows=1)
    # the profile integrates to the dose carried by the stopped ions
    assert abs(np.sum(p[:, 1]) * 50e-8 / (5e14 * s['fraction_stopped']) - 1) < 1e-3
    d = np.loadtxt(out + '/damage.csv', delimiter=',', skiprows=1)
    assert d.shape == (100, 3) and d[:, 1].max() > 1e22
    main(['crystal', 'B', '15', '1e13', '--depth', '6000', '--tilt', '0', '--twist', '0', '--no-damage', '--preset', 'boron_imsil',
          '-n', '405', '--steps', '10', '-o', out])
    s = json.load(open(out + '/summary.json'))
    assert s['ions'] == 410 and s['options'] == {'preset': 'boron_imsil'} and s['amorphous_layers_A'] == []


def test_hobler_poetzl_1991_tables():
    # Phase 5ab: the two boron sets of Hobler and Poetzl (IEDM 1991); column and unit are fixed by the source
    kw = dict(tilt=0, twist=0, n_ions=256, thickness=6000)
    a = C.simulate_si('B', 15, stopping='hobler', hobler_table='hobler1991_const', **kw)
    b = C.simulate_si('B', 15, stopping='hobler', hobler_table='hobler1991', **kw)
    assert a.info['hobler'][2:] == (0.4, 0.0, 1.0) and a.info['hobler_f_var'] == 0.0
    assert b.info['hobler'][2:] == (0.035, 0.25, 1.0) and b.info['hobler_f_var'] == -0.5
    assert abs(b.info['hobler'][1] / a.info['hobler'][1] - 1.0 / 0.8) < 1e-12         # a for f1 = 1 against f = 0.8
    assert abs(a.info['hobler'][0] - b.info['hobler'][0]) < 1e-15                     # the same k = 1.5 k_L
    for r in (a, b):
        parts, total = r.energy_balance()
        assert abs(total - 15000.0) < 1e-6 * 15000.0          # all of the ion energy is accounted for
    assert not np.array_equal(a.FIN, b.FIN)
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, stopping='hobler', hobler_table='hobler1991', hobler_energy_unit='keV', **kw)
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, stopping='hobler_srim', hobler_table='hobler1991', **kw)
    with pytest.raises(KeyError):
        C.simulate_si('P', 15, stopping='hobler', hobler_table='hobler1991', **kw)


def test_prior_damage_sequence():
    """Phase 5ak: implant sequences (prior_damage / prior_rule), OFF by default"""
    import copy
    kw = dict(tilt=0.0, twist=0.0, depth=6000.0, oxide=5.0)
    a = C.implant_si('As', 50, 1e14, n_ions=3200, n_batches=200, **kw)
    # refusals
    with pytest.raises(ValueError):
        C.implant_si('B', 35, 1e13, n_ions=800, prior_rule='sum', **kw)
    with pytest.raises(ValueError):
        C.implant_si('B', 35, 1e13, n_ions=800, prior_damage=a, **kw)                      # mcimpl: the rule is required
    with pytest.raises(ValueError):
        C.implant_si('B', 35, 1e13, n_ions=800, prior_damage=a, prior_rule='sum', tilt=0.0, twist=0.0, depth=5000.0, oxide=5.0)
    with pytest.raises(ValueError):
        C.implant_si('B', 35, 1e13, n_ions=800, prior_damage=a, prior_rule='sum', damage=False, **kw)
    # a prior without damage changes nothing (both rules)
    z = copy.copy(a); z.frenkel = np.zeros(100)
    for rule in ('continue', 'sum'):
        r = C.implant_si('As', 50, 1e14, n_ions=3200, n_batches=200, prior_damage=z, prior_rule=rule, **kw)
        assert np.array_equal(r.FIN, a.FIN) and np.array_equal(r.frenkel, a.frenkel)
    # split dose: half + half with 'continue' reproduces the damage of the single implant (statistically);
    # 'sum' ignores the earlier damage in the recombination and ends higher
    full = C.implant_si('As', 50, 2e14, n_ions=6400, n_batches=400, **kw)
    cont = C.implant_si('As', 50, 1e14, n_ions=3200, n_batches=200, prior_damage=a, prior_rule='continue', seed=(7, 11), **kw)
    summ = C.implant_si('As', 50, 1e14, n_ions=3200, n_batches=200, prior_damage=a, prior_rule='sum', seed=(7, 11), **kw)
    assert abs(cont.frenkel.sum() / full.frenkel.sum() - 1) < 0.06
    assert summ.frenkel.sum() > 1.02 * cont.frenkel.sum()
    assert np.allclose(cont.frenkel, cont.frenkel_prior + cont.frenkel_own) and np.allclose(summ.frenkel, a.frenkel + summ.frenkel_own)
    # unlike species: boron (N_sat 4e21) after arsenic damage above that: nothing is removed
    assert a.frenkel.max() > C.RECOMB_SI[5][1]
    b0 = C.implant_si('B', 35, 1e14, n_ions=3200, n_batches=200, **kw)
    bc = C.implant_si('B', 35, 1e14, n_ions=3200, n_batches=200, prior_damage=a, prior_rule='continue', **kw)
    bs = C.implant_si('B', 35, 1e14, n_ions=3200, n_batches=200, prior_damage=a, prior_rule='sum', **kw)
    assert np.all(bc.frenkel >= a.frenkel) and np.all(bc.frenkel_own >= 0) and np.all(bs.frenkel >= a.frenkel)
    # and the earlier damage de-channels the boron
    md = lambda r: r.FIN[r.FIN[:, 4] == 0, 0].mean()
    assert md(bc) < 0.9 * md(b0) and md(bs) < 0.9 * md(b0)


def test_prior_damage_other_models():
    """Phase 5ak: prior_damage with damage_model='tian1997' (the paper's own rule) and with dechanneling='interstitial'"""
    import copy
    kw = dict(tilt=0.0, twist=0.0, depth=6000.0, oxide=5.0)
    for extra, rules in ((dict(damage_model='tian1997', amorphous_at=0.95), (None, 'continue')),
                         (dict(dechanneling='interstitial', vacancy_sites='remove'), ('continue', 'sum'))):
        a = C.implant_si('As', 50, 5e13, n_ions=3200, n_batches=200, **kw, **extra)
        z = copy.copy(a); z.frenkel = np.zeros(100)
        for rule in rules:
            r = C.implant_si('As', 50, 5e13, n_ions=3200, n_batches=200, prior_damage=z, prior_rule=rule, **kw, **extra)
            assert np.array_equal(r.FIN, a.FIN) and np.array_equal(r.frenkel, a.frenkel)
        full = C.implant_si('As', 50, 1e14, n_ions=6400, n_batches=400, **kw, **extra)
        cont = C.implant_si('As', 50, 5e13, n_ions=3200, n_batches=200, prior_damage=a, prior_rule='continue', seed=(7, 11), **kw, **extra)
        assert abs(cont.frenkel.sum() / full.frenkel.sum() - 1) < 0.06
        assert np.all(cont.frenkel >= a.frenkel - 1e-6 * a.frenkel.max())
    with pytest.raises(ValueError):
        C.implant_si('As', 50, 5e13, n_ions=800, prior_damage=a, prior_rule='sum', damage_model='tian1997', amorphous_at=0.95, **kw)   # other damage model


def test_presets_phosphorus_arsenic():
    """Phase 5an: the opt-in presets 'phosphorus_imsil' and 'arsenic_weak' are exactly the options they name"""
    n_si = 8.0 / C.A_SI ** 3 * 1e24
    kw = dict(tilt=0.0, twist=0.0, depth=6000.0, oxide=10.0, n_ions=1600, n_batches=100)
    p = C.implant_si('P', 25, 1e14, preset='phosphorus_imsil', **kw)
    q = C.implant_si('P', 25, 1e14, stopping='hobler', hobler_table='imsil', f_rec=0.8, n_sat=n_si, rho_dechannel=2 * n_si, amorphous_density=2e22, **kw)
    assert np.array_equal(p.FIN, q.FIN) and np.array_equal(p.frenkel, q.frenkel) and p.amorphous_pairs == 1e22
    a = C.implant_si('As', 50, 1e14, preset='arsenic_weak', **kw)
    b = C.implant_si('As', 50, 1e14, rho_dechannel=2 * n_si, amorphous_density=2e22, **kw)
    d = C.implant_si('As', 50, 1e14, **kw)
    assert np.array_equal(a.FIN, b.FIN) and not np.array_equal(a.FIN, d.FIN)
    md = lambda r: r.FIN[r.FIN[:, 4] == 0, 0].mean()
    assert md(a) > md(d)                                   # weaker de-channeling: deeper on axis
    with pytest.raises(ValueError):
        C.implant_si('B', 35, 1e14, preset='arsenic_weak', **kw)                    # wrong ion
    with pytest.raises(ValueError):
        C.implant_si('As', 50, 1e14, preset='arsenic_weak', rho_dechannel=1e22, **kw)   # clash
    with pytest.raises(ValueError):
        C.implant_si('P', 25, 1e14, preset='phosphorus_imsil', dechanneling='interstitial', vacancy_sites='remove', **kw)
    with pytest.raises(ValueError):
        C.implant_kadm('As', 50, 1e13, preset='arsenic_weak')                      # dose presets belong to implant_si
    # without damage the arsenic preset changes nothing (it has no stopping of its own)
    s0 = C.simulate_si('As', 50, n_ions=400, thickness=6000.0); s1 = C.simulate_si('As', 50, n_ions=400, thickness=6000.0, preset='arsenic_weak')
    assert np.array_equal(s0.FIN, s1.FIN)


def test_hobler_murthy_fig_refuses_incomplete():
    """Phase 5ao: the arsenic values read off the figures of Hobler and Murthy 2000 are an incomplete set:
    it runs only with the unstated inputs given explicitly, and only for arsenic"""
    kw = dict(stopping='hobler', hobler_table='hobler_murthy_fig')
    for extra in ({}, dict(hobler_q=0.0), dict(hobler_f='eq6'), dict(hobler_f='eq6', hobler_q=0.05), dict(hobler_f='x', hobler_q=0.0),
                  dict(hobler_f='eq6', hobler_q=0.0, hobler_column='f')):
        with pytest.raises(ValueError):
            C.Setup('As', 50, 3000.0, **kw, **extra)
    with pytest.raises(KeyError):
        C.Setup('P', 50, 3000.0, hobler_f='eq6', hobler_q=0.0, **kw)
    with pytest.raises(ValueError):
        C.Setup('B', 35, 3000.0, stopping='hobler', hobler_table='imsil', hobler_q=0.0)          # inputs of the other table
    with pytest.raises(ValueError):
        C.Setup('As', 50, 3000.0, hobler_q=0.0)
    a = C.simulate_si('As', 50, 0.0, 0.0, 400, thickness=6000.0, **kw, hobler_f='eq6', hobler_q=0.0)
    b = C.simulate_si('As', 50, 0.0, 0.0, 400, thickness=6000.0, **kw, hobler_f='eq6', hobler_q=0.11, hobler_e_ref=1e5)
    c = C.simulate_si('As', 50, 0.0, 0.0, 400, thickness=6000.0, **kw, hobler_f='point', hobler_q=0.0)
    assert not np.array_equal(a.FIN, b.FIN) and not np.array_equal(a.FIN, c.FIN)
    # the set printed in Bohmayr's dissertation (Table 2.5) is the figure reading with f = 0.40 and q = 0
    s = C.simulate_si('As', 50, 0.0, 0.0, 400, thickness=6000.0, stopping='hobler', hobler_table='imsil')
    assert np.array_equal(s.FIN, c.FIN)


def test_bf2_boron_equivalent():
    """Phase 5ar: ion='BF2' is boron at E0 m_B / m_BF2 with the damage numbers named by bf2_damage; refused without"""
    kw = dict(tilt=7.0, twist=30.0, depth=3000.0, oxide=10.0, n_ions=1600, n_batches=100)
    with pytest.raises(ValueError):
        C.implant_si('BF2', 40, 5e14, **kw)                                           # the source must be named
    with pytest.raises(ValueError):
        C.implant_si('BF2', 40, 5e14, bf2_damage='bohmayr', f_rec=1.0, n_sat=1e22, **kw)
    with pytest.raises(ValueError):
        C.implant_si('B', 9, 5e14, bf2_damage='bohmayr', **kw)
    from openimplant import tcad
    e_b = tcad.molecule_energies('BF2', 40.0)['B'][1]
    assert abs(e_b / 40.0 - 11.009 / (11.009 + 2 * 18.998)) < 1e-3
    a = C.implant_si('BF2', 40, 5e14, bf2_damage='bohmayr', **kw)
    b = C.implant_si('B', e_b, 5e14, f_rec=1.2, n_sat=5e22, **kw)
    assert np.array_equal(a.FIN, b.FIN) and np.array_equal(a.frenkel, b.frenkel)
    assert a.molecule == 'BF2' and a.molecule_kev == 40.0 and abs(a.atom_kev - e_b) < 1e-12
    c = C.implant_si('BF2', 40, 5e14, damage=False, **kw)                             # without damage no source is needed
    d = C.implant_si('B', e_b, 5e14, damage=False, **kw)
    assert np.array_equal(c.FIN, d.FIN)
    e = C.implant_si('B', e_b, 5e14, **kw)                                            # plain boron damage differs
    assert not np.array_equal(a.frenkel, e.frenkel)


def test_ced_energy_criterion():
    """Phase 5au: the opt-in amorphisation criterion by deposited energy (Bohmayr, chapter 5)"""
    # eq. 5.2 at the damage maximum with the silicon parameters reproduces the dissertation's Fig. 5.4
    # (300 keV Si: about 12, 16, 33 and 45 eV per atom at 82, 197, 274 and 296 K)
    for T, want in ((82, 12.0), (197, 16.0), (274, 33.0), (296, 45.0)):
        got = float(C.ced_threshold([1.0], 0.120, 426.0, T)[0])
        assert abs(got - want) < 1.0, (T, got)
    assert np.isinf(C.ced_threshold([1.0], 0.077, 305.0, 310.0)[0])             # above T_inf nothing amorphises
    ec = C.ced_threshold([1.0, 0.5, 0.0], 0.120, 426.0, 296.0)                  # silicon ions, as in Fig. 5.4
    assert ec[0] < ec[1] and np.isinf(ec[2])                                    # the threshold rises away from the maximum
    kw = dict(tilt=7.0, twist=30.0, depth=3000.0, n_ions=1600, n_batches=100)
    r = C.implant_si('As', 120, 5e14, **kw)
    old = r.amorphous_layers()
    assert old == r.amorphous_layers(criterion='defects')                        # the default is unchanged
    dep, thr = r.ced()
    tot = dep.sum() * r.binw * 1e-8 * C.N_SI_CM3 / r.dose                     # damage energy per ion, eV
    assert abs(tot - np.asarray(r.T)[:, 2, :].sum() / r.n_ions * 37.5) < 1e-6 * tot
    assert 0.5 * 120e3 < tot < 0.75 * 120e3                                      # less than the nuclear transfer (about 106 keV)
    lay = r.amorphous_layers(criterion='energy')
    assert len(lay) == 1 and 800 < lay[0][1] < 1300
    assert r.amorphous_layers(criterion='energy', temperature=700.0) == []      # hot wafer: no layer
    assert r.amorphous_layers(criterion='energy', temperature=80.0)[0][1] >= lay[0][1]
    with pytest.raises(ValueError):
        r.amorphous_layers(temperature=300.0)
    with pytest.raises(ValueError):
        C.implant_si('BF2', 40, 5e14, bf2_damage='bohmayr', **kw).amorphous_layers(criterion='energy')
    with pytest.raises(ValueError):
        C.implant_si('Sb', 70, 5e14, f_rec=2.0, n_sat=5e22, **kw).amorphous_layers(criterion='energy')


def test_cone_divergence_directions():
    """Phase 5be: divergence_model='cone' spreads the beam uniformly in solid angle within the half angle;
    the default model is untouched and an unknown model is refused."""
    import pytest
    from openimplant.engine import beam_directions
    n = 200000; a = np.deg2rad(0.5)
    for tilt, twist in ((0.0, 0.0), (7.0, 30.0)):
        axis = beam_directions(1, tilt, twist)[0, :3]
        D = beam_directions(n, tilt, twist, 0.5, (3, 4), 'cone')[:, :3]
        assert np.allclose(np.linalg.norm(D, axis=1), 1.0)
        c = D @ axis
        assert c.min() >= np.cos(a) - 1e-12                       # inside the cone
        u = (1.0 - c) / (1.0 - np.cos(a))                         # uniform in solid angle <=> uniform in cos
        assert abs(u.mean() - 0.5) < 0.005 and abs(np.mean(u < 0.25) - 0.25) < 0.005
        assert np.linalg.norm(D.mean(0) / np.linalg.norm(D.mean(0)) - axis) < 1e-4
    g0 = beam_directions(1000, 7.0, 30.0, 0.5, (3, 4))
    assert np.array_equal(g0, beam_directions(1000, 7.0, 30.0, 0.5, (3, 4), 'gaussian'))
    with pytest.raises(ValueError):
        beam_directions(10, 0.0, 0.0, 0.5, (1, 1), 'box')


def test_command_line_seed_and_sequence(tmp_path):
    """Phase 5bf: --seed and --prior-damage / --prior-rule give exactly what the Python calls give."""
    import json
    from openimplant.__main__ import main
    a, b = str(tmp_path / 'a'), str(tmp_path / 'b')
    main(['crystal', 'B', '35', '5e15', '--depth', '6000', '--tilt', '0', '--twist', '0', '--oxide', '5', '-n', '800', '--steps', '10', '--preset', 'boron_imsil', '-o', a])
    main(['crystal', 'As', '50', '1e13', '--depth', '6000', '--tilt', '0', '--twist', '0', '--oxide', '5', '-n', '800', '--steps', '10', '--preset', 'arsenic_weak',
          '--seed', '1', '2', '--prior-damage', a, '--prior-rule', 'continue', '-o', b])
    kw = dict(tilt=0, twist=0, depth=6000, oxide=5, n_ions=800, n_batches=10)
    first = C.implant_si('B', 35, 5e15, preset='boron_imsil', **kw)
    second = C.implant_si('As', 50, 1e13, preset='arsenic_weak', seed=(1, 2), prior_damage=first, prior_rule='continue', **kw)
    assert np.array_equal(np.load(a + '/damage.npz')['frenkel'], first.frenkel)
    assert np.array_equal(np.load(b + '/damage.npz')['frenkel'], second.frenkel)
    s = json.load(open(b + '/summary.json'))
    assert s['seed'] == [1, 2] and s['prior_rule'] == 'continue' and 'prior_damage' not in s['options']
    assert json.load(open(a + '/summary.json'))['seed'] == [0, 0]
    with pytest.raises(SystemExit):
        main(['crystal', 'As', '50', '1e13', '--depth', '6000', '--prior-rule', 'sum', '-o', b])
    assert s['prior_implant'] == {'ion': 'B', 'energy_keV': 35.0, 'dose_cm2': 5e15}
    with pytest.raises(SystemExit):                      # --prior-damage without --prior-rule
        main(['crystal', 'As', '50', '1e13', '--depth', '6000', '--oxide', '5', '--prior-damage', a, '-o', b])
    main(['crystal', 'B', '35', '1e13', '--depth', '6000', '--no-damage', '-n', '400', '--steps', '10', '-o', a])
    assert not os.path.exists(a + '/damage.npz')         # a run without damage removes the file of the earlier run
    with pytest.raises(SystemExit):                      # ... so a later sequence cannot pick up stale damage
        main(['crystal', 'As', '50', '1e13', '--depth', '6000', '--oxide', '5', '--prior-damage', a, '--prior-rule', 'sum', '-o', b])


def test_wafer_orientation():
    """Phase 5bh: other wafer orientations (rotated lattice in the kernel); the default is untouched."""
    from openimplant.crystal import wafer_rotation
    (rot, R), info = wafer_rotation(None, None)
    assert rot == 0 and np.array_equal(R, np.eye(3)) and not info['rotated']
    (rot, R), info = wafer_rotation('110', (0, 0, 1))
    assert rot == 1 and np.allclose(R @ R.T, np.eye(3)) and abs(np.linalg.det(R) - 1) < 1e-12
    assert np.allclose(R[:, 0], np.array([1, 1, 0]) / np.sqrt(2)) and np.allclose(R[:, 2], [0, 0, 1])
    (rot, R), _ = wafer_rotation((1, 0, 0), (0, 1, 1))          # the (100) wafer through the rotated path: the axes of the default
    assert np.allclose(R[:, 1], np.array([0, 1, -1]) / np.sqrt(2))
    for bad in (dict(wafer='111'), dict(wafer='110', flat=(1, 1, 0)), dict(flat=(0, 1, 1))):
        with pytest.raises(ValueError):
            wafer_rotation(bad.get('wafer'), bad.get('flat'))
    kw = dict(tilt=0, twist=0, n_ions=1024, thickness=20000, preset='boron_imsil')
    d100 = C.simulate_si('B', 15, **kw).FIN
    d110 = C.simulate_si('B', 15, wafer='110', flat=(0, 0, 1), **kw).FIN
    drot = C.simulate_si('B', 15, wafer=(1, 0, 0), flat=(0, 1, 1), **kw).FIN
    m = lambda F: F[F[:, 4] == 0, 0].mean()
    assert m(d110) > 1.5 * m(d100)                               # the open <110> channel
    assert abs(m(drot) / m(d100) - 1) < 0.08                     # same wafer, other code path (statistical)
    # dose model and oxide on a rotated wafer: runs, every ion accounted for, damage present
    r = C.implant_si('As', 50, 5e14, tilt=7, twist=0, n_ions=800, n_batches=10, depth=3000, oxide=10, wafer='111', flat=(1, -1, 0))
    assert len(r.FIN) == 800 and set(np.unique(r.FIN[:, 4])) <= {0.0, 1.0, 2.0} and r.frenkel.max() > 1e21 and r.info['wafer']['rotated']
    with pytest.raises(ValueError):
        C.implant_kadm('B', 15, 1e13, n_windows=2, depth=2000, wafer='110', flat=(0, 0, 1))


def test_command_line_wafer(tmp_path):
    import json
    from openimplant.__main__ import main
    out = str(tmp_path / 'w')
    main(['crystal', 'B', '15', '1e13', '--depth', '20000', '--tilt', '0', '--twist', '0', '--no-damage', '-n', '400', '--steps', '10',
          '--wafer', '110', '--flat', '0,0,1', '-o', out])
    s = json.load(open(out + '/summary.json'))
    assert s['wafer']['rotated'] and s['wafer']['normal'] == [1.0, 1.0, 0.0]
    with pytest.raises(SystemExit):
        main(['crystal', 'B', '15', '1e13', '--depth', '20000', '--wafer', '110', '-o', out])


def test_wafer_flat_sign_convention():
    """Phase 5bh: at twist 0 the beam tilts towards (flat x normal); geometry only."""
    from openimplant.crystal import wafer_rotation
    from openimplant.engine import beam_directions
    (rot, R), _ = wafer_rotation('111', (1, -1, 0))
    t001 = np.degrees(np.arccos(1 / np.sqrt(3))); t110 = 90.0 - t001
    assert np.allclose(R @ beam_directions(1, t001, 0.0)[0, :3], [0, 0, 1], atol=1e-6)
    assert np.allclose(R @ beam_directions(1, t110, 180.0)[0, :3], np.array([1, 1, 0]) / np.sqrt(2), atol=1e-6)
    (rot, R2), _ = wafer_rotation('111', (-1, 1, 0))             # the other sign exchanges the two
    assert np.allclose(R2 @ beam_directions(1, t110, 0.0)[0, :3], np.array([1, 1, 0]) / np.sqrt(2), atol=1e-6)
    with pytest.raises(ValueError):
        C.simulate_si('B', 15, n_ions=64, thickness=2000, wafer='110', flat=(0, 0, 1), stopping='density', density_correction='cai_G', density_charge='srim')
