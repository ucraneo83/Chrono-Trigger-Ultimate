# Chrono Trigger - Ultimate: testing

ROM `Chrono Trigger - Ultimate.sfc`, build 11, CRC32 **D0C0E042** (2027-01-01).

**Equipment:** in builds 1 to 10 some heroes did not get their own things back on the Blackbird, where Dalton takes them (Robo; Marle or Lucca in front of the party; sometimes Frog), and Frog's accessory vanished at Cyrus's grave. Please put this build over your ROM before you get there. If your save has the damage already: give the hero other equipment in the menu, that puts it right. Lost things cannot be brought back.

**The item bag:** in builds 2 to 9 the scene after the Ocean Palace, when the kingdom of Zeal falls, damaged the item bag for good. A save from before that scene is fine with this build.

In builds 1 to 6 the Black Omen could not be entered, the Lost Sanctum could not be passed (its first ladder led nowhere), Lucca's mother could not be saved, and endings 1 (Beyond Time) and 3 (The Dream Project) stopped for good at "The End". Builds 1 to 4 could not be finished at all: they stopped in the cathedral of 600 A.D. (the organ) and in 2300 A.D. (the big computer). If you still have one of them, please play on with this one. Your save keeps working.

## Checked by script (Snes9x core)
The full test (80 tests) ran on another machine on this very ROM: 78 passed, among them all 152 steps of the story in one go and the 230 scenes. The other two stopped at three places through faults of the play script, not of the game (the cave with the Rainbow Shell, the King's trial, ending 3); mended, these three were played to their end here on the same ROM. With them: all 64 optional steps and all 17 runs of the endings.
- The game itself, played by a script with the pad from New Game to Crono's return on Death Peak (152 steps; its pictures were looked at by eye for earlier builds, for this one only some of them): the trial, 2300 A.D., the Heckran Cave, Zenan Bridge, the Denadoro Mountains, Ayla, Magus's castle, the Tyranno Lair, the kingdom of Zeal, the Mountain of Woe, the Ocean Palace, the Last Village, the Blackbird. It wins the silver points for Bekkler's game itself (bell, race, drinking contest, Gato). The script's party is stronger than a player's, so please watch how hard the fights are.
- Commands that copy pieces of a map: every one takes the right piece (seven rooms were wrong until build 5).
- The script: at 5,663 places where the original's scenes show a line, it is the SNES game's own, letter by letter; so are 540 names of items, techs and enemies, the descriptions, messages, places and chapters. The texts the DS version added were compared with the DS's: names, words, width of the lines, centred lines, signs like *sigh*.
- The item bag is the same, byte for byte, before and after the scene that used to damage it (but for the Ruby Knife, which the story uses up there). What all seven heroes wear is the same before and after the Blackbird, with two different parties; it and the bag were looked at after every scene.
- 484 of the 488 old rooms run the SNES game's own scripts, byte for byte, 14 of them with a mark for the endings or the Arena.
- The DS version's four new songs: all 11,613 notes begin with the DS's; speed, octaves, loudness and places left and right were compared with recordings of the DS game.
- The tiles of both picture layers of 132 new rooms, as they lie in the SNES's video memory, against the DS's files.
- All 79 scenes that lead to a world map, beside the original game.
- All 488 rooms of the original load; the DS version's rooms load and were compared with the DS's pictures.
- The Arena: hall, training (200 trainings), 130 battle moves against recordings of the DS (21,397 pictures, nine with something more than one dot apart), 240 turns and 160 entries against its formulas, 80 prize matches, the way in and out, the file screen.
- The nine light columns at the End of Time and the one to the Arena.
- Saving and loading in all three files; the very first start, with the save memory empty or full of rubbish, beside the original game. New Game +. Saves made with builds 2 to 6 were loaded in this one: heroes, bag, money and the story's marks are the same.
- The new equipment: every byte of its records against the DS's. What it does was compared with the DS version's own program on 18,000 random fights, blow by blow; seven effects, the mirrors, the Elemental Aegis, the Regal Gown and Nu Arcana were also seen in running fights.
- The menu screens beside the original's: status, equipment, items, techs, settings, order, saving, shops; all 248 item descriptions; lists that scroll down and up again.
- The DS version's staff roll, from the first name to the last, and START to end it; the completion screen after an ending; saving the completion or refusing to.
- The Black Omen from its entrance to the Queen's end, and Lavos with all his copies and every fight on the three ways a player can take: behind the Omen, by the bucket at the End of Time, by the Epoch.
- The optional content, played by the same script: Ozzie's Fort, the Geno Dome, the desert and Fiona's forest, Lucca's mother, the Sun Stone, the Hero's Grave, the Rainbow Shell and the King's trial, the Lost Sanctum from the first scene to the Heavenly Idols, all rooms of the Dimensional Vortex and its three Shades in one game, the black boxes in 600 and 1000 A.D. (left in the one, better in the other) and the sealed doors of the domes.
- Every ending from the last battle to the title: 1 and 2 also in their second form, when the Epoch was flown into Lavos; 3 and 4 with the walk the player takes in them. Ending 13 in one go: the last fight, Magus's scenes, the film, the staff roll, the maps.
- All ten films start, can be skipped, and the game goes on.
- Every new enemy fought once (in a test ROM with the same data); the fights of the new rooms with the DS's gold; opening lists while somebody casts a spell; the scenes after the three Shades that close the Vortex.
- The scenes of the new rooms that lead to a fight, played to their end: 230, none got stuck.
- The last fight of the Vortex and everything after it, up to the completion screen.
- All 645 scripts of the DS version read command by command, and compared with the original's where it has them; the two levers in the prison of the Tyrano Lair.
- The pictures of all 129 enemies of the new rooms against the DS's, dot for dot.
- Every exit and every treasure chest of the new rooms can be reached on foot, or through a door that a scene opens.
- "Usable by" in the Extras: on all 259 pages of things, with three parties, the names of those who have joined and nobody else.
- The Extras: which entries open and when, and that a stretch of closed ones is one page with ???, in both directions. The Treasure Atlas with all 493 treasures of the DS version at their places and in the DS's order of eras and places, and the sums of money as the chests pay them; every line of the pages of 246 enemies, 259 items, 116 techs, 69 songs, 13 endings and 30 pictures against the DS version's texts and records; the number in the bag; the per cents of Personal Data, rounded as in the DS version's lists.
- The title screen: 2,200 pictures, each the same as in the original game.
- The pieces and colours of the maps of all new rooms against the DS's, one by one.

## Not checked yet
- How hard the fights of the new places are: the script's party cannot lose there (it is given hit points, and three late weapons in the Vortex).
- New scenes without a fight: those on the way through the Lost Sanctum and the Vortex were played; the others were only loaded and looked at.
- The whole game on another emulator than Snes9x, and a real console. On Mesen, by script: the story (152 steps) on the candidate before build 9, the 64 optional steps on build 10; nothing of build 11. The endings, the fights of the new rooms and the Arena's fights were never played there. With older builds also looked at there: the 132 new rooms, the opening film, the Arena and the Extras from the file screen, the new entrances on the world maps, saving and loading, the new equipment, the equipment and tech lists.

## Please play-test
On Android or the Steam Deck, in RetroArch with the Snes9x core (see the README). Please say which device you used.

1. The Blackbird and Cyrus's grave: has everybody his own equipment afterwards?
2. Scenes of the original game: does one look, sound or go on differently from the SNES game you know?
3. The story from the End of Time on: Death Peak, the side quests, the Black Omen, the last battle. If anything stops, please send the place and a save.
4. A New Game: the texts (lines cut off, wrong speaker), the menus, shops, the first battles.
5. The Lost Sanctum when the story opens it: ladders, exits, chests, the two eras.
6. The Arena: choose a monster, train it, fight, leave.
7. Fights with techs and items, also while others are casting (a freeze there was fixed before build 1).
8. The films, if you have the files: do they come at the right moment, with sound?
9. After an ending: the staff roll, the completion screen and its messages, the Vortex to its end, Extras (does an entry open when you have met or found the thing?), New Game +.

For each problem: the place (map or screen), what you did and what you saw. A screenshot or a save helps most.

## Known gaps
- The Extras take about 1.4 seconds to open: their song is loaded first.
- Geno Dome, Robo and Atropos: after "Tell them, Prometheus" nothing happens until A is pressed once more. The SNES game waits there, too.
