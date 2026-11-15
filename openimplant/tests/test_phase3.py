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
