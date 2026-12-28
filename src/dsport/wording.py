"""The tables of texts that follow the DS game's own wording (shortened by hand where the SNES window is smaller). They are the game's, so they are not in the repository:
ds_wording.local beside this file, a Python dictionary with TRIM {(text file, number): text}, RESULTS and SETTINGS (lists in the order of the original's messages) and LESSONS {(text file, number): text}."""
import ast
from pathlib import Path
_P=Path(__file__).with_name('ds_wording.local')
def wording(name):
    if not _P.exists():raise SystemExit(f'{_P.name} is missing: the texts taken from the DS game are not in the repository, see README.md')
    return ast.literal_eval(_P.read_text(encoding='utf-8'))[name]
