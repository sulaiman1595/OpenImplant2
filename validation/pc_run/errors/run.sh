#!/bin/bash
# re-run of the crystal gates after the errors were added (values must be unchanged)
cd "$(dirname "$0")/../../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/pc_run/errors
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"
for g in phase3/gate3 phase4/gate4 phase4/gate_kadm; do $PY validation/$g.py > $L/$(basename $g).log 2>&1; echo "$g exit=$?"; done
$PY validation/pc_run/error_check_orderstat.py 10 > validation/pc_run/error_check_orderstat.log 2>&1; echo "orderstat exit=$?"
