# What is done, what is missing, what can be reused

## State of the SNES version against the DS version
| Area | State in v0.36 | Evidence |
|---|---|---|
| 10 films with sound (MSU-1) | Done; 7 story scenes + opening matched to the DS moment | Codex logs, v0.34 and v0.35 reports |
| Extras: bestiary, items, techs, music, art, endings, maps | Done as viewers, but all open from the start; the DS unlocks entries | `LEEME.txt` |
| New items, equipment, enemies' data | Partly done: 13 item names added, 36 DS battle records checked | `gap_text.py`, `audit36.py` |
| **Main story script and names** | **Not started**: original SNES dialogue; the DS has about 490,000 characters in `msg/big` (menus, Arena and debug text included) | `gap_text.py` |
| **Lost Sanctum, Dimensional Vortex, Time's Eclipse rooms** | **7 of 157 DS-only rooms, partly** (536, 548, 553, 564, 569, 570, 572). The rest is abbreviated with SNES rooms | `verifygrid36.py`, `CONTINUAR.md` |
| Arena of the Ages | Single-player adaptation with rules of its own | `LEEME.txt` |
| Changes the DS made to the original game's own data and events | Not compared yet | |
| Final audit | Never run | `CONTINUAR.md` |

Parts invented by the adaptation, to be replaced by what the DS does or kept by the user's choice: Vortex room order, button puzzles and prizes; the food handout; Arena classes, costs and bonuses; the staging of Time's Eclipse and the epilogue; rematches.

## Why the missing rooms can be converted by a tool
- **Events:** the DS files are the SNES event script with wider numbers. 469 of 480 shared rooms have the same number of objects; in 80 sampled rooms a median of 96% of the SNES bytes appear in order in the DS file, and the commonest difference is one added `00`.
- **Maps:** same layout format (Codex read and rewrote the DS maps with it).
- **Tilesets:** all 157 DS-only rooms use tilesets the original rooms use. New: 25 palettes (52 rooms), 5 music numbers (18 rooms), 1 third-layer tileset (1 room).
- 157 rooms = 137 maps + 139 event files.
- Not proven yet: that the DS tile pieces equal the SNES ones in every tileset. Codex had to repair water, cliffs and ladders by hand.

## Space
The ROM is 8 MiB. Free: about 112 KB + 55 KB. The missing rooms need roughly 340 KB packed (estimate with zlib), before the script. The Extras pictures use 3.7 MB, so they must be packed better or trimmed.

## Reuse
| Part | Verdict |
|---|---|
| MSU-1 player and films, save extension, Extras viewer, item/equipment code, battle data, text decoder, map tools, emulator tests | reuse |
| Hand-made Sanctum/Vortex/Eclipse events | reference only once the converter works |
| Numbered script copies (`actors05..36.py`) | adapt: one source tree under git |
| For the 3D version later: DS catalogue, maps, events, text, enemy data, films | reuse as data |
