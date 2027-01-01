# Status (2027-01-01)

**Build 11 (2027-01-01): ROM CRC32 D0C0E042.**

Full test on a second machine on this ROM (2027-01-01, commit 9fda661): 78 of 80 tests; story 152 steps, scenes 230, no line GEAR, BAG or PICTURE in the story. `quests` and `endings` stopped at three places through faults of the play script; mended and played on the same ROM (docs/PLAY.md, 00152). The story also passed on the maintainer's PC.

New in build 11:
- The original's rooms run the original's own scripts again, 484 of 488 byte for byte (`story.py`, `tests/t_old.py`); the DS's only in 00D, 00E, 1D0 and 1DD. This repairs the equipment on the Blackbird and at Cyrus's grave (docs/PLAY.md, 00148) and ends the cause of 00136.
- World maps: the era's name in its place (`worlds.py`).
- The play script looks at equipment and bag; skipped tests are counted by themselves (00151).
Known and left: on Mesen nothing of build 11 has been played; the endings, the 230 fights of the new rooms and the Arena never were.

## Build 10
**Build 10 (2027-01-01): ROM CRC32 E7B48203.**

Full test on a second machine on this ROM (2027-01-01, commit d6eabc0): 74 of 78 tests. The four others repaired or explained and passed on the same ROM on the maintainer's PC: `motherbrain` (docs/PLAY.md, 00143), `pitmoves` and `pitsounds` (the kit leaves out the recordings they read), `mapmenu` (passed there, too, when run alone). Story 152 steps, endings 17, scenes 230, optional steps 64; no line PICTURE or BAG. The 64 optional steps were played on Mesen, too: 64 of 64 (docs/PLAY.md, 00147).

New in build 10:
- The item bag: colour orders of the DS in six rooms ran past the end of the colours in memory and into the bag (rooms 024, 05F, 14E, 18E, 18F, 19F; builds 2 to 9). The original's rooms have the original's colours, light and map pieces again (`effects.py`, `tests/t_effects.py`).
- The SNES's script and names for everything the SNES had (`classic.py`, `tests/t_classic.py`); new texts fill the window (`dialog.py`).
- The four new songs with the DS's own instruments (`src/dssound.py`, `src/music09.py`, `tests/t_songs.py`): samples converted to BRR, eight lines of up to 19, chords, triplets, swelling, places. The engine's tables of songs (echo and loudness) and of samples are longer. Songs in the Arena and the Extras.
- Names on the world maps after the menu (`names.asm`, `tests/t_mapmenu.py`).
- Both picture layers of 132 new rooms compared in video memory (`tests/t_layers.py`).

## Build 9
**Build 9 (2026-12-31): ROM CRC32 CF4706A2.** Everything main and optional has been played on this ROM by script.

What was tested: first the full test on another machine on the candidate 7DB1BA5C (70 tests; 69 passed, among them the whole story in one go, 152 steps, all 17 ways to the endings, all films, the 230 scenes with a fight; the side quests got stuck at six of their 61 steps, all through the test script, PLAY.md, 00133, and passed after its repair) and the whole story on Mesen. Looking at those pictures showed the fault with the camera (PLAY.md, 00135), so the ROM changed once more: only the picture's place in 18 room scripts and, by one dot, the lights in five, every byte accounted for. Then, on this very ROM: the whole game once more on Snes9x (story 152 steps, side quests 61, all 17 ways to the endings; no step stuck, the party inside the picture whenever the player had the controls), and on Mesen the steps with the changes that could be seen most (dome, deathpeak, ridge, edge, sealift, chain), which look the same there. The other steps through changed rooms were seen on Snes9x only. The pictures of the changed scenes were looked at, not those of the whole run. A build from a fresh copy of the repository gives this ROM byte for byte. Compared with build 8 two things differ:
- The place of the picture in 25 moments of 18 rooms, and 18 shapes of light in five scripts, which stood one dot too low (`camera.py`, `tests/t_camera.py`).
- "Usable by" on the pages of things names only the heroes who have joined in the chosen file, as on the DS, whose program asks the same (`extras.asm`, UsableBy; `tests/t_usable.py`). Until build 8 it named everybody who can use the thing, and so told the story in advance. One free byte of the work memory that is saved with the file ($7F01EF) keeps who has joined; a file of an older build shows those of its party list until it has been loaded and saved again.

## Build 8
**Build 8 (2026-12-31): ROM CRC32 36E4F7FF.** Everything main and optional has been played on this ROM by script.

What was tested on this very ROM (2026-12-30): the full test on another machine (68 tests; 66 passed, among them the whole story in one go, 152 steps from New Game to Crono's return, all films and the 230 scenes with a fight). The other two failed at one place each, both through the test script, and passed on the PC after its repair: one step of the 61 of the side quests, and one of the 17 ways to the endings, where the party had lost against Lavos (PLAY.md, 00131). A build from a fresh copy of the repository gives this ROM byte for byte. On Mesen: the new entrances on the world maps, the Arena and the Extras from the file screen, lists opened in a fight while somebody casts, and the shields and mirrors in fights. Compared with build 7: the scripts of all 645 rooms, the battle code, the enemies and the effects are the same; what is new:
- It is built from the two games alone. Until build 7, 35 files taken from them by earlier tools were needed. Now `src/dsport/inputs.py` and `src/notes09.py` read the tables and the DS's four songs (byte for byte as before), `galleries.py` makes the 1,566 pages of the Extras (1,475 byte for byte as before, 45 with a few dots of another shade, 46 drawn anew), `wording.json` holds only our changes to the DS's lines, and stand-ins (`src/silent.py`) take the place of the texts of v0.36's rooms that nobody can enter. Its old Arena is gone from the ROM.
- Extras: the picture of the Dream Devourer was v0.36's own (a red Lavos with a blue figure) in all builds before; it is the DS's now. So are those of 18 other large enemies, which had come from screenshots.
- Extras: closed entries are shown as ???, as on the DS: one page for a stretch of them in the gallery, endings, enemies, things and techs; in the lists of films and songs their names are hidden (`tests/t_closed.py`).

## Build 7
**Build 7 (2026-12-30): ROM CRC32 042D0C4F.** Everything main and optional has been played on this ROM by script, and both audits are closed.

What was tested on this very ROM (2026-12-30): the full test on another machine (67 tests; 65 passed, among them all films, the 230 scenes with a fight and all 17 ways to the endings). The other two, the story and the side quests, got stuck at six of their 213 steps. All six were faults of the script (PLAY.md, 00128); they were repaired and played on the PC, with the six steps that follow them. So every one of the 152 steps of the story and the 61 of the side quests has passed on this ROM, though not in one run. On Mesen: marks and per cents on this ROM; a battle, saving, the six enemies, the equipment and the 132 new rooms on candidates of the same day, which differ only in the Extras and in the title. Two audits by a session that did not build it: the first found no fault in the ROM, the second one, repaired (PLAY.md, 00127).

Since build 6:
- Pictures: the DS game itself was run and its video memory compared with ours, 132 rooms, dots and colours (`tests/t_live.py`). All new rooms have the DS's version of their colours, moving ones too.
- The title is the original's again: the ribbon with the word ULTIMATE was taken out on the maintainer's wish (2026-12-30). `tests/t_titlepics.py` compares 2200 pictures of the title with the original. The torn C of builds 1 to 6 was our 16 bytes on the sine table (PLAY.md, 00113).
- Played by script: the story to all endings, the Black Omen, the optional quests, the Lost Sanctum, the Dimensional Vortex and its three Shades, the Fair (`tests/chapters.py`, results in QUESTS.md).
- Menus checked screen by screen beside the original (`tests/tour.py`): five faults, repaired (PLAY.md, 00122).
- New equipment by the DS's own rules (`src/dsport/gear.asm`, `docs/GEAR.md`). The rules were compared with the DS's own program, run in an interpreter, not only read.
- Six enemies of the original behave as on the DS (PLAY.md, 00124).
- Treasure Atlas: sums of money were shown as a tenth, a gift of six capsules as "Dummy" (PLAY.md, 00125). Found by looking at a page, not by a test: the test asked only whether our page says what our reader read.
- Extras beside the DS's own code (PLAY.md, 00126): list and order of the things, prices, places of the key items, techs of the combinations, bosses, Lavos. `work/pagecmp.py` compares the finished pages with what the DS's routines give.
- What v0.36 had invented is out: quest list behind SELECT, badge hand-out, equipment effects (`src/dsport/old.asm`). Its Vortex passages and Arena code still lie in the ROM, asleep: they hang on room 1EC, and no way leads there (`tests/t_doors.py`).

Decisions of the maintainer: SNES version first, a 3D version may follow; the SNES's script and names for everything the SNES had, the DS's only for what it added (2026-12-31; before: the whole DS script); the DS's own rules instead of invented ones; no touch controls, one screen, the SNES's windows and pad; the films at the DS's moments; the DS's staff roll is in.

## Done
- One build: `python build.py` (v0.36 parts), then `python src/dsport/build_rooms.py build/tree/Native36.sfc build/rooms.sfc`. The byte-identical v0.36 is git tag `v036-baseline`.
- Extras pictures repacked (zpack.*): 567 KB freed, no picture removed; the Extras' first menu, garbage up to v0.36, is right again.
- v0.32-v0.36 had lost the data of 17 DS items (an installer wrote into an old copy of the ROM); they are back. Quest items are saved bits shown as F9-FE (quest.asm).
- 133 of the DS's 134 reachable rooms run with the DS's scripts, enemies, items, texts, colours, tile sets, piece tables and third layers (CONVERTER.md). Twenty copies of a test room (512-531) and 588, 590 are left out: nothing leads there.

- The story: the original's own room scripts and lines (story.py, classic.py, `tests/t_old.py`, `tests/t_classic.py`), with the DS's marks and, in four rooms, its new people and scenes; its lines under numbers the original does not use. Room 0 (start-up) keeps its own script.
- World maps: the DS's exits, scripts and map changes (worlds.py). Ways in: Vortex 595 (1000 A.D.), 661 (2300 A.D.), 662 (12,000 B.C.); Sanctum 654 (600 A.D.), 653 (65,000,000 B.C.). Saved flags 7F01FA (scene pending) and 7F01FB (open), as on the DS.
- The 87 treasure chests of the DS rooms (chests.py), the DS's three new shops (25-27); new equipment checked against the DS's tables.
- Names of items, techs and enemies (names.py, names.asm, narrow.py): the SNES's, the DS's for what it added; lists draw them with narrow letters, eleven cells a name. Descriptions, enemy messages, battle results, places, chapters, eras, settings and chest messages are the original's (misc.py); the DS's for what it added, too wide ones in condensed letters (condensed.py).
- The DS changed none of the original's numbers: stats, prices, shops 0-23, enemies, rewards, techs were compared one by one; growth, experience, costs and enemy attacks on 2026-12-30. It did change the behaviour of six original enemies: in since then (PLAY.md, 00124).
- World maps: swirls over the new entrances in the DS's colours (pictures and colours copied in at map load; colour rows 6 and 3, `tests/t_whirls.py`), names of places up to 128 dots wide. The Sanctum opens by the DS's own story script (room 477, then the scenes on the maps of 65,000,000 B.C. and 600 A.D.); the Vortex is open in a New Game +.
- About 180 KB of the ROM are free. build_rooms.py places the largest pieces first when space gets scattered.

- Scripts were compared with the original's command by command (work/scriptdiff.py): 45 the same, 443 with the DS team's changes, all 692 kinds read. The original's wipes at memories and dreams (FF 92-95), lost on the DS, are back (story.py, wipes()).
- Answers of questions: the DS's scripts count lines of the DS's window; command C0/C3/C4 carries in its upper four bits how far our line lies lower (arena.asm, ChoiceLine).

## Things learnt that are easy to get wrong
- A byte too many in a script is "end of scene": in builds 1 and 2, in the prison of the Tyrano Lair (room 12E) opening something with A takes the controls away for good; room 6D has the same fault. Cause: the DS's command BE has seven operands, not six, and the byte left over is "end of scene". Found from the scripts alone (tests/t_scripts.py). Loading every room did not show it.
- Zeros are no proof of free space. $24B400-$24B4FF is v0.36's food table and full of them; schala.py may only use areas shown to be free (FREE).
- Room 652's statues appear only with certain flags (3E 1E 0D): an empty hall in a test does not mean that they are missing. In builds 1 and 2 they are there, but Marle and Frog from behind, Lucca and Ayla in another pose, all too white.
- Figures: an enemy's record on the DS may still name an old picture set of the original; the DS itself takes file 263 + enemy number. Schala (259) was a blue flower until tests/t_figures.py compared all 129 with the DS dot for dot. Animation rows C4-C7 are new on the DS (PS_BIN/SlotAddress.bin from 7880 on; an animation n begins at 4 * n). The engine takes a quarter of the way to the next pointer as the step between directions; two equal pointers = one row for all four (schala.py).
- Figure formats: size class 0 = 4 blocks, 1 = 8, 2 = three times 4; of each lot the upper halves' tile numbers first, then the lower ones, then the places. The heroes' pictures (0-6) are not packed.
- A fight is running exactly while $7F2000 differs from the room's object count; the fight's table also names enemies who wait elsewhere.
- Work memory in battle: the spells write up to $7EFFFF. Nothing of ours may stay there during a fight. The names' notes lie in save memory bank $3A ($31-$39: portraits of v0.36; $3A6400-$3F7FFF are free). Until 2026-12-27 15:00 a fight stopped for good when a list was opened while somebody cast (tests/t_lists.py).
- The DS halves the doubled object and hero numbers in commands 21 and 22, so its scripts contain odd ones; on the SNES they read the wrong place. The scene after each of the three Shades waited for ever (rooms 645-647, convert.py, tests/t_shades.py). Winning a fight is not enough: play on until the scene has ended.
- A FAIL that looks like the test's fault must be proven so: of five failing tests on 2026-12-27 two hid faults that stop the game.
- A room that loads is no proof that it can be used: with a DS state taken for 0 none of the End of Time's light columns worked (found 2026-12-27 by tests/t_columns.py). Test the use of a place, not its picture.
- DD/DE/DF do nothing when the room is the same; E0 goes to the same room again. Loading a room switches walking off when it was off.
- Reset: `lda #$80 : sta $2100 : stz $4200 : jml $00FF00`, never `jml [$FFFC]` (the bank byte is the IRQ vector's).
- Menus: lists use the 16-colour layer (tiles from VRAM 0), the equipment page's left list the 4-colour layer (tiles from $E000). Free tiles and WRAM $7E6400-6DFF were proven free by filling them with garbage and comparing pictures.
- Battle: messages use tiles 100-11F and 130-14F in turn; only 150-15A and 180-195 are free.
- World maps: sprite tiles 1E0-1FF are where the name of a place is drawn.
- asar calculates strictly from left to right: $E0+!i*2 is ($E0+i)*2.
- Tests: room 629 has a thief who takes Potions or 500 G and leaves without a fight; START pauses the game; room 576 plays a scene until 7F0111 bit 3 is set.

## Where things are (src/dsport)
convert/assemble/events (scripts), dialog/text/snestext/story (texts), chips/restore/maps/tilesets.asm (pictures), foes/battle/slots (enemies), quest.asm (quest items, chests), names/narrow/misc + names.asm (names and small texts), worlds (world maps), dsdraw (draws a DS room from its files: the truth for t_truth), build_rooms (puts all in), dsrooms.asm (engine).
Tests (all of them: `tests/run_all.py`): t_all (rooms load), t_truth (pictures against the DS), t_pieces (every map cell), t_foes (fights in the rooms, gold), t_arena, t_original (original enemies), t_items, t_names, t_misc, t_places, t_chests, t_shops, t_gear, t_ngplus, t_worlds, t_exit, t_battle, t_save, t_text, t_extras (compare rom 3 16 / 11 16), t_zpack.

## Open
- The film files are made with `tools/films.py` and `tools/decode_films.cs` (in the repository since 2026-12-31). Checked against the shipped files: all sound the same, pictures at most 1.5 of 255 apart (another version of Pillow). The ten films were not made anew in one go; one was.
- The original's own arithmetic: when damage times (256 - defence) is an exact multiple of 65,536, the SNES takes it for 0 and deals 1 (about one hit in 60,000). The DS calculates right. Left as it is.
