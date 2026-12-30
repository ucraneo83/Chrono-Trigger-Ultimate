# Chrono Trigger - Ultimate: testing

ROM `Chrono Trigger - Ultimate.sfc`, build 7, CRC32 **042D0C4F** (2026-12-30).

In builds 1 to 6 the Black Omen could not be entered, the Lost Sanctum could not be passed (its first ladder led nowhere), Lucca's mother could not be saved, and endings 1 (Beyond Time) and 3 (The Dream Project) stopped for good at "The End". Builds 1 to 4 could not be finished at all: they stopped in the cathedral of 600 A.D. (the organ) and in 2300 A.D. (the big computer). If you still have one of them, please play on with this one. Your save keeps working.

## Checked by script (Snes9x core)
Everything passed on this build or on one of the candidates of the same day (2026-12-30), which differ only in the Extras and in the title (its ribbon is gone).
- The game itself, played by a script with the pad from New Game to Crono's return on Death Peak (152 steps, all passed on this very build; at three of them the script itself had to be repaired, and it went on from a saved place; most of the pictures were also looked at by eye): the trial, 2300 A.D., the Heckran Cave, Zenan Bridge, the Denadoro Mountains, Ayla, Magus's castle, the Tyranno Lair, the kingdom of Zeal, the Mountain of Woe, the Ocean Palace, the Last Village, the Blackbird. It wins the silver points for Bekkler's game itself (bell, race, drinking contest, Gato). The script's party is stronger than a player's, so please watch how hard the fights are.
- Commands that copy pieces of a map: every one takes the right piece (seven rooms were wrong until build 5).
- All 7,371 dialogue texts compared one by one with the DS version's: names, words, width of the lines, centred lines, signs like *sigh*.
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
- The Extras: which entries open and when, and that closed ones are passed over. The Treasure Atlas with all 493 treasures of the DS version at their places and in the DS's order of eras and places, and the sums of money as the chests pay them; every line of the pages of 246 enemies, 259 items, 116 techs, 69 songs, 13 endings and 30 pictures against the DS version's texts and records; the number in the bag; the per cents of Personal Data, rounded as in the DS version's lists.
- The title screen: 2,200 pictures, each the same as in the original game.
- The pieces and colours of the maps of all new rooms against the DS's, one by one.

## Not checked yet
- How hard the fights of the new places are: the script's party cannot lose there (it is given hit points, and three late weapons in the Vortex).
- New scenes without a fight: those on the way through the Lost Sanctum and the Vortex were played; the others were only loaded and looked at.
- The whole game on another emulator than Snes9x (in Mesen: the 132 new rooms, which look the same there, the opening film, the title, a battle, saving and loading, the new equipment, the six enemies that behave as on the DS, the equipment and tech lists), and a real console.

## Please play-test
On Android or the Steam Deck, in RetroArch with the Snes9x core (see the README). Please say which device you used.

1. The story from the End of Time on: Death Peak, the side quests, the Black Omen, the last battle. If anything stops, please send the place and a save.
2. A New Game: the texts (lines cut off, wrong speaker), the menus, shops, the first battles.
3. The Lost Sanctum when the story opens it: ladders, exits, chests, the two eras.
4. The Arena: choose a monster, train it, fight, leave.
5. Fights with techs and items, also while others are casting (a freeze there was fixed before build 1).
6. The films, if you have the files: do they come at the right moment, with sound?
7. After an ending: the staff roll, the completion screen and its messages, the Vortex to its end, Extras (does an entry open when you have met or found the thing?), New Game +.

For each problem: the place (map or screen), what you did and what you saw. A screenshot or a save helps most.

## Known gaps
- Extras: "Usable by" names all who can use a thing, also heroes who have not joined yet; the DS version shows only those who have.
- Extras: entries that are not open are passed over when you leaf; the DS version shows them as ???.
- 137 one-line texts (descriptions of items and techs, messages of enemy techs) are shorter than the DS version's: the SNES window holds one line.
