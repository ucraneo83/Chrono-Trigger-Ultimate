# Side quests: plan for the playthrough

Decided 2026-12-29: nothing main or optional is left out, build 7 goes out only when all of this has been played. Read from the DS's scripts and maps (`work/quests.py`, `work/keyitems.py`); all start from the state after Crono's return (`revive`, D5), with the Epoch. Place = era, cell on the map (as `visit` takes it), room.

| Quest | Way | Shows that it worked | Played |
|---|---|---|---|
| Black Omen | 1C1, 134-138, lift 61-63, 139-143, lift, 144-146, 60, 1C2, 1C3, 1A6, 6B | Mega, Giga and Tera Mutant, the Queen twice, the Mammon Machine; behind it Lavos | yes, 2026-12-29 (`tests/story.py omenhull immortal`, `tests/endings.py 1o 1b 1f`) |
| Lavos, three ways | bucket 1D0-1D2; Epoch to 1999 (1D8, 1D3); behind the Queen | the copies of the bosses, the shell, the passage 1DA | yes, 2026-12-29 (`tests/story.py omenhull immortal`, `tests/endings.py 1o 1b 1f`) |
| Ozzie's Fort | 600, 61,25: B1 B7 B2 B8 B3 B4 B5 | Flea, Slash and Ozzie one by one and together | yes, 2026-12-29 (`tests/story.py fort`) |
| Geno Dome | 2300, 72,46: F8 F9 7E FA 100 7F 10C, with Robo | Atropos, Mother Brain | yes, 2026-12-29 (`tests/story.py genodome motherbrain`): panels in alcoves that switches open, a charge that lasts 719 pictures, the upper lift for the switch that turns the belt |
| Desert and Fiona | 600, 25,42: 9E; 22,44: 9F; later 1000, 22,42: 39 | Retinite; Robo stays and is fetched 400 years later; the night in the forest, Lucca's mother | yes, 2026-12-29 (`tests/story.py sapling mother`; the whirl of sand only opens once the woman with the sapling has been told to plant it) |
| Sun Stone | 2300, 30,55: FB; 65M, 81,9: 147; 1000, 78,9: 40; 2300, 78,8: FF | Son of the Sun, Moon Stone laid down, gone in 1000, jerky for the mayor's family (35, 9A, 32), Sun Stone, Lucca's work | yes, 2026-12-29 (`tests/story.py sunpalace sunstone`) |
| Hero's Grave | 1000, 71,53: 3D (tools); 600, 73,52: BC and 71,53: BA (carpenter); 77,43: 41 | the ruins repaired step by step in 600, Cyrus, the Masamune stronger | yes, 2026-12-29 (`tests/story.py tools grave`; the carpenter of 600 A.D. has to be asked first) |
| Rainbow Shell | 600, 73,52: BC (Toma's spirits); 1000, 64,46: 3F; 600, 59,37: C3 6D C5; 78; 1000, 17,12: 15, 1A, 1B6 | Rust Tyranno, the shell at the castle, the King's trial, Yakra XIII, the shard to Melchior | yes, 2026-12-29 (`tests/story.py toma prism`) |
| Lost Sanctum | 600, 57,13: 8E; 65M, 66,13: 8D | wood, elder, golden hammer, Prismastone, Reptmark, vines and ladder, Saintstone and Waystone, dark cave, the monsters' leaders; bridge builder, the lonely Nu, his food, the tower and the Heavenly Idols | yes, 2026-12-29, first to last (`tests/story.py sanctum idoltower`) |
| Dimensional Vortex | 1000, 30,16: 53; 2300, 70,41: 95; 12000 B.C. | the three Shades, then the Dream Devourer, ending 13 | all 24 rooms on the way to the three Shades played 2026-12-29 (steps vortex1 to vortex3); the three Shades beaten in one game and the last fight at Time's Eclipse won the same day (steps shade1, shades, eclipse; party with AID: hit points and late weapons), and on in one go through Magus's scenes, ending 13, its film, the staff roll and the maps to the completion screen |
| Arena of the Ages | End of Time | capture is given, training, matches | yes, by its own tests |
| Fair | 1000, 26,14 | silver points won: Gato, the race, the drinking contest | yes, 2026-12-29 (`tests/story.py fair bekkler`): the bell 1 (a game of timing: A when he stands farthest away), the race 20, the drinking contest 5, Gato 15 each time; 86 points won, 80 of them for Bekkler's double, which is won too |
| Magic doors and black boxes | the pendant opens them | sealed doors of Zeal's time, boxes in 600 and 1000 A.D. | yes, 2026-12-29 (`tests/story.py boxes domes`): six things left in their boxes in 600 A.D., the better ones taken in 1000 A.D. (Blue, White and Black Plate, Moonbeam Armor, Suzaku, Valkyrie Bow), then the first ones too; the four boxes without a question; the doors of three domes with nine chests. The glade in Guardia Forest is reached by the Gate of Bangor Dome and the End of Time (a trunk shuts the forest's way, as in the original); in Arris Dome a console (L and R held, A) moves the floor before the door |

All of them passed again on the ROMs of build 7 (042D0C4F; PLAY.md, 00128) and build 8 (36E4F7FF, 2026-12-30; PLAY.md, 00131).

Open before playing: which quests need whom in the party (Robo, Frog, Lucca, Marle), and what the driver must learn (belts of the Geno Dome, the desert's whirl of sand).
