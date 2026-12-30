# The end of the game and the films: what the DS does

Read from the DS's program (overlays 0 and 6, ARM9 0x2045C3C) and watched in the emulator (`work/end_ds.py`, state `work/nds/end_result.state`), 2026-12-27.

**Endings.** Rooms 0B and 52 (scripts 8, 9) set variable 42 (ours: 7F0182) to the ending's number by the story counter, room 594 sets CD for the new ending:
1 Beyond Time, 2 Reunion, 3 The Dream Project, 4 The Successor of Guardia, 5 Good Night, 6 The Legendary Hero, 7 The Unknown Past, 8 People of the Times, 9 The Oath, 10 Dino Age, 11 What the Prophet Seeks, 12 Memory Lane, 13 Dream's Epilogue.
From story point D4 on: 1 with Crono back in the party, 2 without him. Both have two forms: flag 6D.7 (set by room 1B0, the Epoch flown into Lavos) leads by another room. Test: `tests/endings.py`.
**Played 2026-12-28/29, each from the last battle to the title** (`tests/endings.py`, sheets looked at): 1 and 2 in both forms, 3 to 12. The player walks in 1 and 2 (castle garden, Leene Square, tent; without the Epoch and without Crono first the farewell of four friends), 3 (the developers' rooms) and 4 (square, castle). Ending 13: `t_final.py`, `t_films.py`. Three closing scenes never came back from "The End" in builds 1 to 6, as in the original game: the Dream Project (3, scene 2D) and Beyond Time (1; scene 2E with the Epoch, 2A without it): no film, staff roll, completion or mark. Repaired in `arena4.asm` (SceneStart, TheEnd): a button at "The End" leads on.
While it is not 0 the menu is locked. The last scene sets bit 7 (`45 07 42`): over. Then a button (or bit 6 at once) leads to:
1. Film: ending 1 `enosp1` (the wedding), ending 13 `enosp2`. No other ending has one. (ARM9 0x2030B34 holds another choice by ending, but nobody calls it with the value it needs.)
2. Staff roll of the DS version (the people of the 2008 edition, texts `endroll1` and `endroll2`) with pictures of the gallery. BUILT (2026-12-28: "if they have content in this game, they should be credited"); read 2026-12-28 from overlay 6: 258 entries (text number, kind of gap) at 212735C, pictures 30, 24, 27, 26, 29, 25, 23, 28 of the gallery at 2127324, changes at entries 12, 27, 66, 76, 81, 91, 159, 200 (212734A; the last leads to none), song 92 = our 86. **Ours**: `src/dsport/staff.asm`, `staff.py`: role in gold, name in white below, third layer over the picture at half brightness, an empty line between any two, about 200 seconds, START ends it; it runs before the completion is counted. The names are read from the DS game at build. Seen running from the first name to the last on 2026-12-28 (at first the picture's map was not set: garbled pictures; corrected). The original game's own credits run as ever.
3. First completion only: 7F01FA bit 0, map 1F0: the Vortex appears in 1000 A.D., 2300 A.D. and 12,000 B.C.; the last scene leaves with $027C = 0A.
4. The heading of the completion screen, the party in its victory pose (animation 11), the count of finished games, messages: Vortex (first time), number and name of the ending, new option in the Extras, then three questions: save the completion, overwrite the file, back to the title (every question begins at No; No leads to the next question and round again).
5. Saving does not store the present state: it takes the file that was played, sets 7F01FB |= 45 (Vortex open), the count, and for ending 13 the Dreamseeker if it is neither in the bag nor in a hand. The file goes on where it was.

**Ours** (`src/dsport/arena4.asm`): `FieldFrame` watches 7F0182 in every room, `WorldExit` catches mode 0A of the maps. Global marks in the save memory: $307FE2 = FF (the original's own mark: New Game +; ours also Extras and Arena), $307FE3 count, $307FE4-5 endings seen, $307FE6 check byte. The original game stays at "The End" for ever and never leaves it.

**Films** (track number in the .msu = number here):
| No. | DS file | Moment |
|---|---|---|
| 0 | op | after power on |
| 1 | m1 | room E2, text 21 closes (Robo) |
| 2 | m2 | room 111, text 3 closes; text 4 when Marle is not there (Ayla) |
| 3 | m3 | room A3, text C6 closes (Frog and the Masamune) |
| 4 | m4 | room AC, text 55 closes (Magus) |
| 5 | m5 | from room 127 to map 1F3 (Lavos falls) |
| 6 | m6 | from room F3 to room 1B0 (the Epoch's first flight) |
| 7 | m7 | room 1A7, text C3 closes (Lavos in the Ocean Palace) |
| 8 | enosp1 | after ending 1 |
| 9 | enosp2 | after ending 13 |

The DS's table of the text moments is at overlay 0, 0x21151B4: the same rooms and texts. The wedding begins with 7.5 seconds of black on the DS too. Without the film file everything goes on at once.
Tests: `t_films.py`, `t_ending.py`.
