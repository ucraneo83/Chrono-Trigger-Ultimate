# Chrono Trigger - Ultimate (SNES)

> **Known fault, 2026-12-31: do not play builds up to 9 past the Ocean Palace.** In the scene after it, when the kingdom of Zeal falls, the item bag is damaged: many items are lost and wrong ones appear, and the next save keeps it that way. The sources at this commit still have the fault. Build 10 repairs it and is being tested. A save from before the scene is fine.

The SNES game Chrono Trigger (USA) with the content of the Nintendo DS version, played the SNES way: one screen, the game's own windows, the pad. Played by a script from New Game to all 13 endings, with the optional content; test reports from players are welcome (see `release/TESTING.md`).

**No game data is in this repository.** You need your own copies of both games. The ROM, the films and everything taken from the games stay out of git (`.gitignore`).

## AI disclosure

What this project adds was written with AI under the maintainer's supervision: Codex, from OpenAI, up to v0.36, and Claude, from Anthropic, since then.

## What is in the ROM
- The whole story script of the DS version and its names for items, techs, enemies and places.
- 133 of the DS version's new rooms: the Lost Sanctum, the Dimensional Vortex and Time's Eclipse, with their events, enemies, chests and shops.
- The Arena of the Ages by the DS version's rules, for one player (no wireless).
- The DS version's end of the game: the 13th ending, the count of finished games, the opened Vortex.
- The Extras: bestiary, items, techs, music, pictures, endings, treasure atlas, personal data. They open entry by entry, as on the DS.
- The ten films with sound, by MSU-1, at the DS version's moments. Without the film files the game simply goes on.

Left out on purpose: the DS version's touch controls and wireless play.

Known gaps are listed in `release/TESTING.md`, the state of the work in `docs/STATUS.md`, what the playthrough found in `docs/PLAY.md` and `docs/QUESTS.md`. The builds are listed in `release/README.txt`.

## Building
Windows, Python 3.12, Node.js, asar 1.91. Everything that comes from the games is read from your own two copies while it is built; no extracted files are needed.
1. `originals/Chrono Trigger (USA).sfc` (SHA-256 `06d1c2b0...0829a9`) and `originals/Chrono Trigger (USA) (En,Fr).nds`.
2. `toolchain/asar/asar.exe` and `toolchain/node/node.exe`; for the tests the libretro cores in `toolchain/snes9x` and `toolchain/desmume`.
3. Once, with a Python that has Pillow and numpy: `python src/dsport/galleries.py write build/pages.pickle` (the pictures of the Extras, about a minute).
4. `python build.py`, then `python src/dsport/build_rooms.py build/tree/Native36.sfc build/rooms.sfc`.

The tool that makes the film files is not here; without them the game goes on where a film would start. Several tests also need a save file and recordings that are not included.

## Folders
`src/dsport` converts the DS version's content (start with `docs/CONVERTER.md`); the rest of `src` is the earlier v0.36; `tests` drive the game in an emulator; `docs` hold what was learnt; `release` is the kit for testers.

## Credits
- Chrono Trigger is the work and property of Square Enix. This project makes no claim over the games or their data.
- Chrono Trigger disassembly by dscotton (CC0 1.0), used as reference.
- asar (assembler), ndspy (DS files), MobiclipDecoder (films), DualRip (sound), Snes9x and DeSmuME libretro cores and Mesen (tests). Each keeps its own licence; none of them is in this repository.
- The packer uses the ZX0 scheme by Einar Saukas.
- Versions up to v0.36 (`src` without `src/dsport`) were made with Codex, from OpenAI, for the same maintainer.
- What was added since then (`src/dsport`, `tests`, `tools`, `docs` and later changes in `src`) was built with Claude, from Anthropic, under the maintainer's supervision. What this project adds is licensed under PolyForm Noncommercial 1.0.0; see [LICENSE](LICENSE).
