"""Phase 8a: builds the small zip (and, with --wheel, the wheel) into dist/.  Nothing is uploaded anywhere.

The zip holds only what is needed to install and use the program: the package (without its tests, which need
third_party/), the two .bat files, the instructions and the one-page summaries.  Every file is taken from the list of
files git knows (git ls-files): a file that is not tracked is refused, so no paper, run or compile cache can get in.
usage: python tools/make_zip.py [--wheel]        -> dist/OpenImplant2.zip, dist/OpenImplant2.zip.files.txt
"""
import hashlib
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = ['README.md', 'INSTALL.txt', 'SCORECARD.md', 'requirements.txt', 'pyproject.toml', 'install_openimplant.bat', 'start_openimplant.bat']
NAME = 'OpenImplant2'


def tracked():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, stdout=subprocess.PIPE, text=True, check=True).stdout
    return set(out.splitlines())


def files():
    known = tracked()
    for f in TOP:
        if f not in known:
            raise SystemExit('%s is not a file git knows: commit it first' % f)
    pkg = sorted(f for f in known if f.startswith('openimplant/') and not f.startswith('openimplant/tests/'))
    return TOP + pkg


def main():
    os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
    dirty = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout.strip()
    if dirty:
        raise SystemExit('there are changes that are not committed: the zip must be the state of a commit\n' + dirty)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout.strip()
    fl = files()
    z = os.path.join(ROOT, 'dist', NAME + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in fl:
            zf.write(os.path.join(ROOT, f), NAME + '/' + f)
    size = os.path.getsize(z)
    with open(z + '.files.txt', 'w', newline='\n') as fh:
        fh.write('%s.zip built from commit %s: %d files, %d bytes, sha256 %s\n' % (NAME, commit, len(fl), size, hashlib.sha256(open(z, 'rb').read()).hexdigest()))
        for f in fl:
            fh.write('%8d  %s\n' % (os.path.getsize(os.path.join(ROOT, f)), f))
    print('%s: %d files, %.0f kB' % (z, len(fl), size / 1000))
    if '--wheel' in sys.argv:
        import shutil
        shutil.rmtree(os.path.join(ROOT, 'build'), ignore_errors=True)       # left by an earlier build: it could hand deleted files to the new wheel
        subprocess.run([sys.executable, '-m', 'pip', 'wheel', '--no-deps', '--disable-pip-version-check', '-w', os.path.join(ROOT, 'dist'), ROOT], check=True)


if __name__ == '__main__':
    main()
