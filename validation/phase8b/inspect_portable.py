"""Phase 8b, criteria 2 and 6: what is inside the portable zip, read from the zip itself (nothing is run from it).

usage: python validation/phase8b/inspect_portable.py dist/OpenImplant2-portable.zip
- forbidden content (compiled caches, runs, tests, an environment); this PC's user name or project path in any file;
- the program files against the files of the repository (byte for byte);
- the packages present (from their *.dist-info folders);
- the DLL names in the import tables (normal and delay-load) of every .exe / .dll / .pyd: is each one in the folder,
  or a part of Windows itself, or something that must come from elsewhere (then it is a requirement to be named).
"""
import os
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
z = zipfile.ZipFile(sys.argv[1])
names = [n for n in z.namelist() if not n.endswith('/')]
top = names[0].split('/')[0]
print('%d files in the zip, folder %s' % (len(names), top))

bad = [n for n in names if '__pycache__' in n or n.endswith(('.pyc', '.nbi', '.nbc')) or '/ui_runs/' in n or '/.venv/' in n or '/tests/test_phase' in n
       or '/third_party/' in n or '/site-packages/bin/' in n]
print('compiled caches, runs, an environment, the tests, third_party, pip launchers: %s' % (bad[:5] if bad else 'none'))

user = os.environ.get('USERNAME', '')
needles = [q.encode() for q in {user, os.path.basename(os.path.dirname(ROOT)), 'claude code handoff'} if len(q) >= 4]
needles += [q.lower() for q in needles]
hits = []
for n in names:
    b = z.read(n)
    lb = b.lower()
    if any(q.lower() in lb for q in needles):
        hits.append(n)
print('files that contain this PC\'s user name or the project folder\'s name (searched as bytes, any case): %s' % (hits[:8] if hits else 'none'))

diff, n_prog = [], 0
for n in names:
    rel = n.split('/', 1)[1]
    if rel.startswith('openimplant/') or rel in ('README.md', 'SCORECARD.md'):
        n_prog += 1
        if z.read(n) != open(os.path.join(ROOT, *rel.split('/')), 'rb').read():
            diff.append(rel)
for rel in ('start_openimplant.bat', 'PORTABLE.txt'):
    n_prog += 1
    if z.read(top + '/' + rel) != open(os.path.join(ROOT, 'tools', 'portable', rel), 'rb').read():
        diff.append(rel)
print('program and text files: %d, different from the repository: %s' % (n_prog, diff or 'none'))
print('python313._pth:', z.read(top + '/python/python313._pth').decode().split())
print('packages (dist-info folders):', sorted({n.split('/')[4][:-len('.dist-info')] for n in names if n.split('/')[4:5] and n.split('/')[4].endswith('.dist-info')}))


def imports(b):
    """DLL names in the import and delay-import tables of a PE file"""
    if b[:2] != b'MZ':
        return []
    pe = struct.unpack_from('<I', b, 0x3c)[0]
    if b[pe:pe + 4] != b'PE\0\0':
        return []
    nsec, opt_size = struct.unpack_from('<H', b, pe + 6)[0], struct.unpack_from('<H', b, pe + 20)[0]
    opt = pe + 24
    plus = struct.unpack_from('<H', b, opt)[0] == 0x20b
    dd = opt + (112 if plus else 96)
    secs = []
    for i in range(nsec):
        s = opt + opt_size + 40 * i
        vsize, va, rsize, raw = struct.unpack_from('<IIII', b, s + 8)
        secs.append((va, max(vsize, rsize), raw))

    def off(rva):
        for va, size, raw in secs:
            if va <= rva < va + size:
                return rva - va + raw
        return None

    def cstr(rva):
        o = off(rva)
        if o is None:
            return None
        return b[o:b.index(b'\0', o)].decode('ascii', 'replace')

    out = []
    imp_rva = struct.unpack_from('<I', b, dd + 8 * 1)[0]
    o = off(imp_rva) if imp_rva else None
    while o is not None:
        name_rva = struct.unpack_from('<I', b, o + 12)[0]
        if struct.unpack_from('<IIIII', b, o) == (0, 0, 0, 0, 0):
            break
        out.append(cstr(name_rva))
        o += 20
    del_rva = struct.unpack_from('<I', b, dd + 8 * 13)[0]
    o = off(del_rva) if del_rva else None
    while o is not None:
        d = struct.unpack_from('<IIIIIIII', b, o)
        if d == (0,) * 8:
            break
        out.append(cstr(d[1]))
        o += 32
    return [q for q in out if q]


inside = {n.rsplit('/', 1)[1].lower() for n in names if n.lower().endswith(('.dll', '.pyd', '.exe'))}
WINDOWS = ('kernel32', 'user32', 'advapi32', 'ws2_32', 'shell32', 'ole32', 'oleaut32', 'version', 'bcrypt', 'crypt32', 'rpcrt4', 'shlwapi', 'iphlpapi', 'ntdll',
           'gdi32', 'winmm', 'secur32', 'netapi32', 'userenv', 'psapi', 'dbghelp', 'pdh', 'powrprof', 'cfgmgr32', 'setupapi', 'wsock32', 'mswsock', 'comctl32',
           'comdlg32', 'imm32', 'propsys', 'pathcch', 'bcryptprimitives', 'cryptbase', 'wintrust', 'msi', 'cabinet', 'dnsapi', 'winhttp', 'wininet', 'kernelbase',
           'authz', 'ncrypt', 'wldap32', 'normaliz', 'fwpuclnt', 'mpr', 'wtsapi32', 'profapi', 'sspicli', 'synchronization')
need, n_bin, runtime = {}, 0, {}
for n in names:
    if not n.lower().endswith(('.dll', '.pyd', '.exe')):
        continue
    n_bin += 1
    for d in imports(z.read(n)):
        dl = d.lower()
        if dl in inside:
            continue
        if dl.startswith(('api-ms-win-', 'ext-ms-')) or dl[:-4] in WINDOWS:
            continue
        need.setdefault(dl, []).append(n.split('/', 1)[1])
print('%d .exe / .dll / .pyd files; DLLs they name that are neither in the folder nor a part of Windows itself:' % n_bin)
if not need:
    print('   none')
for d in sorted(need):
    print('   %s  (named by %d files, e.g. %s)' % (d, len(need[d]), need[d][0]))
print('Microsoft C / C++ runtime files inside the folder:', sorted(q for q in inside if q.startswith(('vcruntime', 'msvcp', 'concrt', 'vcomp', 'ucrtbase'))))
