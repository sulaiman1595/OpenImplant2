"""Phase 8b: builds the portable folder (no install, no internet at the user's end) into dist/.  Nothing is uploaded.

    python tools/make_portable.py PATH/python-3.13.17-embed-amd64.zip

The embeddable Python is NOT downloaded here: it is given as a file, and any file whose sha256 is not the one of
python.org's release page (below) is refused.  The pinned packages are fetched from PyPI as wheels (as in Phase 8a),
their sha256 logged, and installed whole.  The program files are those of the small zip (tools/make_zip.py), taken
from git's list.  The zip is written BEFORE anything is run in the folder, so it holds no compiled cache and no run.
-> dist/OpenImplant2-portable.zip, dist/OpenImplant2-portable.zip.files.txt
"""
import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMBED_NAME = 'python-3.13.17-embed-amd64.zip'
EMBED_SHA256 = '9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38'      # python.org, release page of 3.13.17, read 2026-11-17
NAME = 'OpenImplant2-portable'
NOT_IN_PORTABLE = ('install_openimplant.bat', 'start_openimplant.bat', 'INSTALL.txt', 'requirements.txt', 'pyproject.toml')
PTH = 'python313.zip\r\n.\r\nLib\\site-packages\r\n..\r\n'       # the folder above python\ holds the package openimplant


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def make_zip_module():
    spec = importlib.util.spec_from_file_location('make_zip', os.path.join(ROOT, 'tools', 'make_zip.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def program_files():
    """the tracked program files of the small zip, without what belongs to the install-script way"""
    return [f for f in make_zip_module().files() if f not in NOT_IN_PORTABLE]


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    embed = sys.argv[1]
    if sha(embed) != EMBED_SHA256:
        raise SystemExit('%s is not %s as python.org delivers it (sha256 differs): refused' % (embed, EMBED_NAME))
    if sys.version_info[:2] != (3, 13) or sys.platform != 'win32':
        raise SystemExit('run this with Python 3.13 on Windows: pip then fetches the wheels that fit the embeddable Python')
    dirty = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout.strip()
    if dirty:
        raise SystemExit('there are changes that are not committed: the folder must be the state of a commit\n' + dirty)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout.strip()
    dist = os.path.join(ROOT, 'dist')
    work = os.path.join(dist, 'portable_build')
    shutil.rmtree(work, ignore_errors=True)
    top = os.path.join(work, NAME)
    py = os.path.join(top, 'python')
    sp = os.path.join(py, 'Lib', 'site-packages')
    wheels = os.path.join(work, 'wheels')
    os.makedirs(sp)
    os.makedirs(wheels)
    with zipfile.ZipFile(embed) as z:
        z.extractall(py)
    with open(os.path.join(py, 'python313._pth'), 'w', newline='') as fh:
        fh.write(PTH)
    pip = [sys.executable, '-m', 'pip', '--disable-pip-version-check', '-q']
    req = os.path.join(ROOT, 'requirements.txt')
    subprocess.run(pip + ['download', '--only-binary', ':all:', '-d', wheels, '-r', req], check=True)
    subprocess.run(pip + ['install', '--no-index', '--find-links', wheels, '--no-compile', '--target', sp, '-r', req], check=True)
    shutil.rmtree(os.path.join(sp, 'bin'), ignore_errors=True)     # launchers (.exe) that hold the path of the Python that ran pip
    for f in program_files():
        dst = os.path.join(top, *f.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, f), dst)
    for f in ('start_openimplant.bat', 'PORTABLE.txt'):
        shutil.copyfile(os.path.join(ROOT, 'tools', 'portable', f), os.path.join(top, f))
    members = []
    for d, dirs, files in os.walk(top):
        dirs.sort()
        if '__pycache__' in dirs:
            raise SystemExit('a __pycache__ folder appeared in the build: something was run in it')
        for f in sorted(files):
            members.append(os.path.relpath(os.path.join(d, f), work).replace(os.sep, '/'))
    z = os.path.join(dist, NAME + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for m in members:
            zf.write(os.path.join(work, *m.split('/')), m)
    size = os.path.getsize(z)
    with open(z + '.files.txt', 'w', newline='\n') as fh:
        fh.write('%s.zip built from commit %s: %d files, %d bytes zipped, %d bytes unzipped, sha256 %s\n'
                 % (NAME, commit, len(members), size, sum(os.path.getsize(os.path.join(work, *m.split('/'))) for m in members), sha(z)))
        fh.write('embeddable Python: %s sha256 %s (= python.org)\n' % (EMBED_NAME, EMBED_SHA256))
        fh.write('wheels from PyPI, installed whole (without the folder bin of launchers):\n')
        for w in sorted(os.listdir(wheels)):
            fh.write('   %s  %s\n' % (sha(os.path.join(wheels, w)), w))
        fh.write('files in the folder, by top-level part:\n')
        parts = {}
        for m in members:
            p = m.split('/')
            key = '/'.join(p[1:4]) if p[1] == 'python' and len(p) > 4 and p[2] == 'Lib' else '/'.join(p[1:2]) if len(p) > 2 else p[1]
            if p[1] == 'python' and (len(p) <= 4 or p[2] != 'Lib'):
                key = 'python (the embeddable package)'
            parts.setdefault(key, [0, 0])
            parts[key][0] += 1
            parts[key][1] += os.path.getsize(os.path.join(work, *m.split('/')))
        for k in sorted(parts):
            fh.write('   %6d files %12d bytes  %s\n' % (parts[k][0], parts[k][1], k))
        fh.write('program files and top-level files, one by one:\n')
        for m in members:
            if '/python/' not in m:
                fh.write('   %8d  %s\n' % (os.path.getsize(os.path.join(work, *m.split('/'))), m))
    shutil.rmtree(work)
    print(open(z + '.files.txt').read().split('program files and top-level')[0])
    print('%s: %d files, %.0f MB' % (z, len(members), size / 1e6))


if __name__ == '__main__':
    main()
