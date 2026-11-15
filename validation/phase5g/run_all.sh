#!/bin/bash
# Phase 5g step 2: tests, default-path regression, then the variant comparison.
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/phase5g
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"; tail -1 $L/pytest.log
$PY validation/phase1/determinism.py > $L/regress_determinism.log 2>&1; echo "determinism exit=$?"
$PY validation/phase3/gate3.py > $L/regress_gate3.log 2>&1; echo "gate3 exit=$?"
$PY validation/phase4/gate4.py > $L/regress_gate4.log 2>&1; echo "gate4 exit=$?"
$PY validation/phase5g/compare_density.py > /dev/null 2>&1; echo "compare exit=$?"
