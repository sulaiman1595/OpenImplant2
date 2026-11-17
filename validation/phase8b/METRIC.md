# Phase 8b - packaging, part 2: the portable folder (no install). Criteria fixed BEFORE building

Written 2026-11-17 on branch phase8b-portable. The user (2026-11-17), asked whether Python's official embeddable
package may be downloaded from python.org to build the standalone program as a portable folder (the alternative put
to him: PyInstaller): "Yes, portable folder".
The download he allowed, made once: python-3.13.17-embed-amd64.zip from
https://www.python.org/ftp/python/3.13.17/ , 11,441,267 bytes, sha256
9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38 = the checksum shown on python.org's release page
(read in the browser the same day). Nothing else was downloaded but the four pinned packages and llvmlite from PyPI,
as in Phase 8a. Nothing is published: the result stays in dist/ on this PC.

## Trial made before this file (scratch folder, not kept, never shipped)
The embeddable Python + the pinned packages (pip install --target) + the package openimplant next to it, with the
file python313._pth naming the three places: `python -m openimplant.selfcheck` said "everything as on the reference
PC"; first start 28 s (compilation), second start 3 s. This was on the PC that already has Python and all Windows
runtime files, so it does not show that the folder stands alone: the criteria below are built around that gap.

## What is built
- tools/make_portable.py EMBED_ZIP: no download inside; refuses a file whose sha256 is not the one above. Builds
  dist/OpenImplant2-portable.zip = one folder OpenImplant2-portable with: python\ (the embeddable Python, its
  python313._pth set to python313.zip, ., Lib\site-packages, ..), python\Lib\site-packages (the pinned wheels, whole,
  not trimmed; without the folder `bin` whose launchers hold a path of this PC), the same program files as the small
  zip (tools/make_zip.files(), but its own start file and no install script), PORTABLE.txt (how to use, what is
  inside, the licences), README.md, SCORECARD.md.
- Its own start_openimplant.bat: uses python\python.exe of the folder only (never a Python of the PC), refuses in a
  plain sentence if it is missing, passes arguments on (so that `start_openimplant.bat ui --no-browser` or
  `start_openimplant.bat crystal ...` work); without arguments: the page.
- The zip is made BEFORE anything is run in the folder: no compiled cache, no run, no trace of this PC in it.
- Not in this phase: an installer (.msi / setup.exe); a signed program; one single .exe; Linux / macOS; trimming the
  packages to make the zip smaller.

## Criteria (validation/phase8b/check_portable.sh and its log, unless said otherwise)
1. THE REPOSITORY IS NOT CHANGED IN WHAT IT COMPUTES: no file of the package is changed in this phase (git diff
   against master: tools/, validation/, documents, PORTABLE text only); pytest 172 still pass.
2. WHAT IS INSIDE (from the zip, before anything ran): the list of files and the size are in the log; exactly the
   packages numpy 2.5.3, numba 0.68.1, llvmlite (the version pip chose, stated), scipy 1.18.1, lunasrim 1.0.0, each
   wheel's file name and sha256 logged; the program files byte-identical to the repository's commit; no __pycache__,
   .pyc, .nbi, .nbc, ui_runs, .venv, tests, third_party; no file contains this PC's user name or project path.
3. SAME NUMBERS: unzipped into a folder with a space in its path, outside the repository: validation/phase8a/
   outputs.py = the outputs saved from the repository (same.py: ALL IDENTICAL); the self-check says "everything as on
   the reference PC"; a run through the page's server = the terminal run, kept in that folder's ui_runs.
4. IT IS THE FOLDER'S OWN PYTHON AND PROGRAM: where.json (extended by sys.executable) shows python\python.exe of the
   folder and the folder's copy of openimplant; the same with PATH cut down to Windows' own folders and PYTHONPATH
   pointing at the repository (neither may be picked up).
5. IT CAN BE MOVED: the folder renamed / moved to another place after its first use: the self-check and outputs.py
   give the same again.
6. WINDOWS RUNTIME FILES: every DLL named in the import tables of the folder's .exe / .dll / .pyd files is either in
   the folder or a part of Windows itself (api-ms-*, kernel32 and the like); any other (e.g. MSVCP140.dll) that is
   found only in Windows' folders is named in PORTABLE.txt as a requirement. The list is in the log.
7. THE START FILE: start_openimplant.bat ui --no-browser --port N answers on 127.0.0.1 with the page and is stopped
   again with nothing left running; start_openimplant.bat with python\ renamed away refuses in a plain sentence with
   a non-zero exit code and starts no other Python.
8. NOTHING HIDDEN: PORTABLE.txt says what is inside and under which terms (Python: PSF licence, python\LICENSE.txt;
   numpy, scipy, numba, llvmlite: their own licence files in Lib\site-packages; lunasrim: MIT; SRIM's data files in
   lunasrim: personal, non-commercial use only; this program: no licence chosen yet); that "same numbers" was shown
   on one PC; and what was NOT tried (below).
9. NOT KNOWN, AND SAID SO: a PC without Python or without Microsoft's runtime; another processor; Windows 10; what
   Windows says about a python.exe unzipped from a downloaded file (SmartScreen, antivirus).
