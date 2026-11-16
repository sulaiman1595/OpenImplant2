#!/bin/bash
# Phase 5u: tests and default-path regression after the kernel change (new mode OFF).
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/phase5u
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"; tail -1 $L/pytest.log
$PY validation/phase1/determinism.py > $L/regress_determinism.log 2>&1; echo "determinism exit=$?"
$PY validation/phase3/gate3.py > $L/regress_gate3.log 2>&1; echo "gate3 exit=$?"
$PY validation/phase4/gate4.py > $L/regress_gate4.log 2>&1; echo "gate4 exit=$?"
$PY validation/phase4/gate_cascades.py > $L/regress_gate_cascades.log 2>&1; echo "cascades exit=$?"
$PY validation/phase4/gate_kadm.py > $L/regress_gate_kadm.log 2>&1; echo "kadm exit=$?"
# gate_kadm rewrites validation/phase4/kadm_series.npz: keep the new one here, restore the original
cp validation/phase4/kadm_series.npz $L/kadm_series_new.npz; git checkout -- validation/phase4/kadm_series.npz
git status --short validation/phase1 validation/phase3 validation/phase4
