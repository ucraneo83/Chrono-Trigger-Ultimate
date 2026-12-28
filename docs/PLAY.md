# The whole playthrough

New Game to the end by the pad, in story order, on the test emulator: `tests/story.py` (steps in `tests/chapters.py`, driver in `tests/play.py`, route in `docs/ROUTE.md`). Started 2026-12-27 23:50 on build 4, with the film files.
The driver walks, talks, opens doors, reads every text window and fights; it changes no memory but the party's strength (since 4E: level and values 99, speed 16, hit points refilled in fights; weapons, techs and items as found). Every text window and every change of place is photographed and looked at.

## Played
| Steps | Story | Where |
|---|---|---|
| title, wake, downstairs, millennium, marle, show, telepod, gate | 00-0C | opening film, title, name, Crono's house, Millennial Fair, Lucca's machine |
| canyon, castle, queen | 0C-10 | Truce Canyon (two fights), Guardia Forest, Guardia Castle, the Queen vanishes |
| lucca, cathedral, organ | 12-15 | Lucca comes, over the map, the hairpin, four nagas, Frog, the organ |
| lair, lair2, yakra, queen_free, marle_back, home | 15-27 | the lair, two organs and a skull, Yakra, the castle, back through the gate |
| trial, jail, execution, escape, bridge | 27-30 | the arrest, the whole trial (not guilty), three days in the cell, Lucca, the prison, the Dragon Tank, Marle comes along |
| future, arris, doan, storage, rat, guardian, lavos1999 | 30-36 | the gate, Bangor Dome, the ruined laboratory, Doan, the Guardian, the rat, the recording of 1999 |
| seeds, site32, race, robo | 37-3C | Doan's farewell, Johnny's race (lost), the highway, Proto Dome, Robo and his film |
| factory, lifts, generator, power, brothers | 3C-48 | the lifts, the scanners, the password X A B Y, the alarm, Robo's brothers, his repair, the gate to the End of Time |
| oldman, spekkio | 48-4D | the gate, the old man, the party menu, three rounds round Spekkio's room, magic |
| medina, melchior, heckran, whirlpool, middleages | 4D-54 | the light column to Medina, the two imps, Melchior, the Heckran Cave, under the sea to Truce, the gate at the fair, the light column to 600 A.D. |
| zenan, kitchen, rations, zombor | 54-5A | the soldiers at Zenan Bridge, the castle's kitchen, the rations, Ozzie's men, Zombor |
| burrow, denadoro, masamune, boys | 5A-60 | the Cursed Woods, the Denadoro Mountains over all their rooms, Masa and Mune, the broken blade, the ride on the wind |
| tata, frog, smith | 60-6C | the houses of Porre, inn and shop, Tata's badge; Frog; Melchior |
| prehistory, ioka, feast, thieves, maze, lairdoor, holes, nizbel | 6C-7D | the light column to 65,000,000 B.C., Ayla and her film, the feast with the dance and the drinking match, Kino, the Forest Maze, the Reptite Lair, Nizbel |
| backhome, reforge, cyrus, glenn, cave | 7D-87 | the Masamune made anew, Frog's memories, the rock splits (film) |
| magus ... darkmage | 87-8D | Magus's castle: Slash, Flea, the belts, the trapdoors, Ozzie, Magus (film) |
| laruba ... azala | 8D-99 | the burnt village, the Dactyls (film), the Tyranno Lair with Kino's cell and the two skulls, Nizbel again, Azala and the Black Tyranno, the fall of Lavos |
| crater ... throne | 99-AB | 12,000 B.C., the three skyways, Enhasa, Kajar, the palace of Zeal, Schala and Janus, the Mammon Machine, the golem |
| future2 ... epoch | AB-AE | by Dactyl to the gate, 2300 A.D., the sewers, the Keeper's Dome, the Epoch |

## Found and repaired (for build 6)
0. **Wrong pieces of the map in seven rooms** (50, 51, 7B, A3, A7, 12E, 16F; seen at the rock that Frog splits: the opening was one column too narrow, with cut-off edges). Commands E4 and E5 copy a piece of the room's map to another place. The DS keeps some of these pieces elsewhere in its maps; our rooms of the original use the original's maps, but the DS's script. The original's copies now stand in the DS's place (convert.py, COPIES). `tests/t_copies.py` compares the pieces in both maps for all rooms: 18 wrong ones in build 5, none now.
   In room A7 (Ozzie's belts) the belts did not move in builds 1 to 5. The original itself loses the turn of the second belt: two copies that wait for the next picture come too close together, and the engine has one place for them. Ours are done at once; all five belts turn, as the DS's map has it.
01. **The Epoch's time gauge** had the original's names of three eras (they are pictures): now Prehistory, Antiquity, Cataclysm, as on the DS (misc.py, gauge).
4. **A dash where someone breaks off** stood apart from the word (37 texts); it now touches the word, as on the DS.
1. **Last words alone in a window**: 75 texts whose last sentence ran into one more line. Such a window now gets two lines.
2. **Asterisks were missing** (signs like *sigh*, 20 texts): the original's letters have no such sign; it was drawn and put on the unused sign F2.
3. **Centred lines stood 12 dots too far to the right**, and the messages with an item's name by half of the item's name as well (241 texts). The game now works out the middle itself when an item's name comes in (text code 04, unused in the original; names.asm, CentreItem).
`tests/t_texts.py` checks all three; it fails on build 5.
Looked at and right: "Coastal Vortex" stays on the map until he walks on (the original's "Vortex Pt" too); Frog is not at home before 5D (same condition in the original).

## Found and repaired (for build 5)
00. **The story stopped a second time in 2300 A.D.** (all builds up to 4): Lucca's search on the big computer shows the map on the monitor; the screen stayed black for ever. The script of the map has a command only the DS knows (54); it had been filled up with 52, which does not mean "nothing" but "stay here for ever". The same filler stood behind ten movements on the map of 12,000 B.C. (DS 53, in the original 31). Both are now written with jumps. Seen in the same moment in the original ROM, build 4 and the new build (work/map1999b.py).
01. **Two more map scenes stood still, black** (map of 1000 A.D., from rooms 2F and 38): the map scripts start other scripts also with command 43; the converter did not follow it, so 210 commands stayed in the DS's form. Found by the new `tests/t_mapscenes.py`, which plays all 79 scenes that lead to a map in our ROM and in the original.
0. **The story stopped in the cathedral of 600 A.D.** (all builds up to 4): the organ did not open the hidden door. The DS's script asks there for 6B in script variable 64, which only its command FB writes (a check of the DS cartridge, used in this one room; handler 02127694). The converter had left FB out. It now writes the value, so the organ works as in the original. `tests/t_scripts.py` looks for conditions on values nobody writes; it finds this one in build 4 and no other in the 625 rooms it can read.
1. **Crono's short name was missing in 76 texts** (all of Ayla's lines, Marle's cry for help and others): the DS writes it as code c6 88, the converter took that for an empty mark. The original has a code of its own for it (1A). New test `tests/t_texts.py` compares names, words and line widths of all 7,371 texts in the ROM with the DS's; it fails on build 4.
2. Ragged lines: where a line of the DS did not fit the SNES window, its rest stood alone in the next line. It is now joined with the following line unless its sentence ends there. Another speaker inside a text begins at the margin. 519 texts look better.
3. One word wider than the screen (great-great-great-great-great-grandfather) may now break after a hyphen.
4. Texts the DS centres (tombstones, signs, prizes: 30 of several lines) had only their first line centred.
5. Questions with answers had the ragged lines of no. 2, too.
