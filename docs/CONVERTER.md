# DS rooms on the SNES

How the DS version's rooms, scripts, enemies and texts become SNES ones. The tables with results are of 2026-12-27, when the converter was made; what is in the game today stands in [STATUS.md](STATUS.md), what was found and repaired in [PLAY.md](PLAY.md).

`src/dsport`: `events.py` decodes both editions' scripts, `convert.py` turns DS commands into SNES ones, `assemble.py` builds whole scripts, `restore.py` gives maps their SNES tile numbers, `camera.py` and `effects.py` give picture and colours the SNES's numbers, `pack.py` packs, `dsrooms.asm` is the engine part, `build_rooms.py` adds it all to the ROM.
Build: `python build.py --check-baseline`, then `python src/dsport/build_rooms.py build/tree/Native36.sfc build/rooms.sfc`.

## How it works
- All DS rooms share room number 1C0, empty in the original; `$7F016F` says which one.
- The DS's 80 bytes of extra flags sit in event memory the original never uses (`$7F0100-012F`, `$7F0170-018F`), so ordinary SNES commands reach them and they are saved.
- Meanings of the DS-only commands were read from its handlers (table at `$0213EE30`, overlay 4).
- 63 of the 137 DS maps copy a room both games have: there the SNES original gives the tiles. Square renumbered tiles on the DS, which was the cause of wrong tiles.

## Results
| Test | Result |
|---|---|
| SNES scripts decoded | 480 of 480 (room 11D has a one-byte-off jump in the original) |
| DS scripts decoded | 645 of 645 |
| Commands converted to the original SNES bytes, shared rooms | 99.3%; 99.0% and 99.1% on rooms not used for learning |
| Whole scripts identical to the original file | 253 of 480 (before the DS-only commands were added) |
| Exits identical | 808 of 810 |
| 8 shared rooms on converted scripts, same buttons (`t_shared`) | 88 of 88 pictures identical |
| DS rooms loaded with their own DS script (`t_all`) and looked at | 44 of 44 in the test ROM |
| Exit chosen by a DS flag, fight won, menu (`t_exit`, `t_battle`) | PASS |
| Flags after save, reset, load (`t_save`) | 81 of 81 bytes |
| v0.36's own extra rooms (`t_v036`) | 19 of 20 identical; in stage 44 a follower is a few pixels further in the step (timing) |

`t_all` reads from the ROM which rooms it holds (the others carry room 628's record as a stand-in; before 2026-12-27 05:00 it passed those too). Faults of colour and tile are seen by eye, beside the original (`t_beside`).

## Enemies, items, text (2026-12-27)
- `foes.py`: 65 new enemies (stats, names, pictures, colours, battle scripts, rewards, messages, ten techs with stand-in animations), items on free numbers. `battle.py` reads battle scripts: 245 of 251 shared ones convert identically, Square changed the other six.
- New battle scripts answer at bank CC addresses $A6AC-$C0D6, which hold scripts of enemies no DS room has (checked at build). The engine reads equipment and techs through the same instructions, so an open window froze ORIGINAL enemies (tech 83 of Version 4.0). `t_original` watches this.
- `slots.py`: on the SNES an enemy's slot is also its place in sprite memory. Counted in the original's 646 fights: size class 1 needs an odd slot and the next one free, class 2 stands at 3 or 6 and takes three. 43 of the DS's 376 fights break that and are renumbered. Not solved: script 626 (enemy sets that depend on story flags); 553 and 587 have pairs far apart that share.
- `text.py`, `snestext.py`, `dialog.py`: the six DS text tables, wrapped for the SNES box (232 pixels, 4 lines) in the original's style: speech indented, narration not, answers with room for the hand.
- Camera: the SNES shows 14 rows, the DS 12. Rooms of 12 or 13 rows get 14 (`tall` in `build_rooms.py`), else a strip of the neighbour shows or the party is drawn off the screen.
- Haze: DS effect pair B4 44 over a layer with holes becomes 4B 53 (`restore.py`), else the picture is black between the haze.

| Test | Result |
|---|---|
| Arena, every new enemy (`t_arena`) | 66 of 68 fights won on the first pass; Once-King Dalton 3 of 3 after the test kept the party alive; Jadewing is immune to blows by its own DS flag (clearing only that flag lets blows through), magic not tested |
| Fights in the DS rooms, gold as in the DS table (`t_foes`) | 24 of 38 rooms with enemies PASS |
| No fight met by the test in the other 14 | 540 541 545 551 552 558-562 564 566 568 572 |
| Original enemies in an original room (`t_original`) | 9 of 10 act as before; enemy 100 only wanders, in the original too |
| DS lines on the screen (`t_text`) | looked at: 6 lines, one choice with page |

## Numbers that mean something else on the DS
The scripts look alike; these numbers must not be taken over as they are (each was a fault once, see PLAY.md):
- **Rows of the picture** (E7, 85, 9B): the DS shows 12 rows and begins one row lower than its number says; row FF is "the very top" there and row -1 here (`camera.py`, `tests/t_camera.py`).
- **Light and circles** (FE, FF 90, FF 97): places on the screen. The DS team moved some of them for its screen (`effects.py`).
- **Colours** (2E 4x, 5x): start and count. The DS has more than 256 colours, the SNES 256, and behind them lies the item bag (`effects.py`, `tests/t_effects.py`).
- **Brightness** (F0, F1, F3): the DS version replaced many of these by changes of colours, or left them out. In the original's rooms the original's stand again.
- **Songs** (EA, EC 10/11/14): 53 is the original's 47 without its heartbeats, 55 its 2A once more for the DS's second player; 5C-5F, the four new pieces, are 86, 83, 84, 85 here (`convert.py`, `src/music09.py`).
- **Pieces of the map** (E4, E5): the DS's maps hold some pieces elsewhere (`COPIES` in `convert.py`).
- **Items, dialogue numbers, addresses of memory, rooms**: tables learnt from the rooms both games share (`convert.py`).

## Open on 2026-12-27, done since
The ways into the new rooms, the rooms that did not fit yet, room palettes, items without a free number, the last commands, treasure chests and songs: see STATUS.md.
