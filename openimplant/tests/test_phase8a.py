"""Phase 8a: packaging (the parts of validation/phase8a/METRIC.md that can be tested inside the repository;
the fresh installs are made by validation/phase8a/fresh_install.sh)."""
import hashlib
import importlib.util
import json
import os
import re

from openimplant import crystal, selfcheck, webui

ROOT = webui.ROOT


def test_data_table_is_inside_the_package_and_unchanged():
    assert os.path.dirname(crystal.DENSITY_TABLE) == os.path.join(os.path.dirname(os.path.abspath(crystal.__file__)), 'data', 'silicon_density')
    # sha256 of the table in use, as it was in data/silicon_density before the move (git blob unchanged: git mv)
    assert hashlib.sha256(open(crystal.DENSITY_TABLE, 'rb').read()).hexdigest().startswith('90d49a4562a855b88132')
    assert not os.path.exists(os.path.join(ROOT, 'data', 'silicon_density'))


def test_one_set_of_versions_everywhere():
    pins = dict(q.strip().split('==') for q in open(os.path.join(ROOT, 'requirements.txt')) if '==' in q)
    toml = open(os.path.join(ROOT, 'pyproject.toml')).read()
    assert dict(re.findall(r'"([a-z]+)==([0-9.]+)"', toml)) == pins
    assert {k: v for k, v in selfcheck.VERSIONS.items() if k != 'python'} == pins and 'requires-python = ">=3.13,<3.14"' in toml
    assert 'license' not in toml.split('[project]')[1].split('[project.scripts]')[0]            # no licence chosen: none claimed
    assert json.load(open(selfcheck.REFERENCE))['made_with'] == selfcheck.VERSIONS


def test_lunasrim_list_is_the_frozen_one_and_the_installed_files_match():
    a = open(selfcheck.LUNASRIM_LIST, 'rb').read()
    assert a == open(os.path.join(ROOT, 'third_party', 'lunasrim-1.0.0.files.sha256'), 'rb').read()
    n, bad, missing, pypi = selfcheck.lunasrim_files()
    # the project's own environment was installed from the frozen source folder (pypi == []); an environment made with
    # pip install -r requirements.txt has PyPI's lunasrim, whose three web-page files differ (pypi = those three)
    assert n == 32 and bad == [] and missing == [] and sorted(pypi) in ([], sorted(selfcheck.PYPI_WEB))
    assert sorted(selfcheck.PYPI_WEB) == ['lunasrim/web/static/app.js', 'lunasrim/web/static/index.html', 'lunasrim/web/static/style.css']
    import openimplant
    src = ''.join(open(os.path.join(os.path.dirname(openimplant.__file__), d, f)).read() for d in ('', 'kernels', 'validation')
                  for f in os.listdir(os.path.join(os.path.dirname(openimplant.__file__), d)) if f.endswith('.py') and f != 'selfcheck.py')
    assert 'lunasrim.web' not in src and 'lunasrim import web' not in src            # the program does not use lunasrim's web page


def test_selfcheck_passes_here_and_can_fail(tmp_path, monkeypatch, capsys):
    assert selfcheck.main([]) == 0
    assert 'RESULT: everything as on the reference PC' in capsys.readouterr().out
    ref = json.load(open(selfcheck.REFERENCE))
    k = sorted(ref['runs'])[0]
    ref['runs'][k]['sha256'] = '0' * 64                                # one kept number changed on purpose
    f = str(tmp_path / 'ref.json')
    json.dump(ref, open(f, 'w'))
    monkeypatch.setattr(selfcheck, 'REFERENCE', f)
    assert selfcheck.main([]) == 1
    out = capsys.readouterr().out
    assert 'DIFFERENT from the reference PC: mean depth' in out and 'RESULT: something DIFFERS' in out
    monkeypatch.setitem(selfcheck.VERSIONS, 'numpy', '0.0.0')
    monkeypatch.setattr(selfcheck, 'REFERENCE', selfcheck.REFERENCE.replace('ref.json', 'ref.json'))
    assert selfcheck.main([]) == 1 and 'DIFFERENT from the validated 0.0.0' in capsys.readouterr().out


def test_where_the_page_keeps_its_runs(monkeypatch, tmp_path):
    assert webui.IN_PROJECT and webui.default_runs_dir() == os.path.join(ROOT, 'ui_runs')        # the project folder: as before
    assert webui.Jobs(str(tmp_path)).cwd == ROOT
    assert webui.program(['crystal', 'B'])[1:] == ['-m', 'openimplant', 'crystal', 'B']
    monkeypatch.setattr(webui, 'IN_PROJECT', False)                    # as when installed with pip
    monkeypatch.setenv('USERPROFILE', str(tmp_path)); monkeypatch.setenv('HOME', str(tmp_path))
    assert webui.default_runs_dir() == os.path.join(str(tmp_path), 'OpenImplant runs')
    assert webui.Jobs(webui.default_runs_dir()).cwd == webui.default_runs_dir()


def test_the_zip_takes_tracked_program_files_only():
    spec = importlib.util.spec_from_file_location('make_zip', os.path.join(ROOT, 'tools', 'make_zip.py'))
    mz = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mz)
    fl = mz.files()
    assert set(mz.TOP) <= set(fl) and 'openimplant/data/silicon_density/si_hfs_latter_superposition.csv' in fl and 'openimplant/selfcheck.py' in fl
    assert all(f in mz.TOP or f.startswith('openimplant/') for f in fl)
    assert not [f for f in fl if f.startswith(('openimplant/tests/', 'third_party/', 'refs/', 'validation/', 'ui_runs/')) or f.endswith(('.pdf', '.nbi', '.nbc', '.pyc'))]
    assert set(fl) <= mz.tracked()
