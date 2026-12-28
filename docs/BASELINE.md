# Baseline: v0.36 rebuilt (2026-12-27)

Isolated copy: `baseline\v0.36\ChronoDS-Fuentes-v0.36` (from the source zip, the clean ROM and asar).

| Step | Result |
|---|---|
| `actors36.py` | PASS, 1.7 s |
| `extend36.py` | PASS, 57.8 s |
| `verifygrid36.py`, `audit36.py`, `verifyforms36.py` | PASS |
| ROM against the released one | **PASS, identical**: SHA-256 `5135cc52a3b4131336eaf4b74704ae8ce8c498d9f05111b9ca2384302b97fda0` |
| Emulator tests (fights, films, routes) | NOT RUN here; Codex's own logs are in `pruebas\` |
| Films (MSU-1) rebuilt from the DS | NOT RUN |
| Real console | NOT RUN |

To build from a Claude session: put Node on PATH and **remove the variable `NoDefaultCurrentDirectoryInExePath`**, otherwise Python cannot start `asar/asar.exe`.
The `.romdata` files are Python pickles: load only this project's own.
