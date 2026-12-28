# How enemy techs look: the DS's new animations

Read on 2026-12-27 from the DS's files and program (`work/monseq*.py`, `work/newtechs.py`).

- `PS_BIN/BattleAnimeDate/MonSeqDat.bin` is the SNES's bank of enemy animations from CD6E0C on, in the same language. Only the pointers at the head of each block differ: absolute on the SNES, counted from the file's beginning on the DS (add 6E0C).
- Table of blocks: SNES CD5FF0, 160 words; DS overlay 0 at 18C24, 160 words. They differ in nine: 146-154 (92h-9Ah) are fillers on the SNES (95C4) and new on the DS, at 8017-8C62 of the file.
- Rows (which block, which pictures and colours a tech uses): SNES CD4F26, 6 bytes a tech, for enemies; CD45A6 the same for heroes. DS overlay 3, 2191EBC, 8 bytes a row: first half for heroes, second for enemies, each block, picture file (`effect/obj/ObjEffect_*`), two colour sets. The choice is made in 214518A-2145200 (Thumb).
- Rows new on the DS: 252 = 92h/94h (file 9, colours 80h, 47h), 253 = 96h/97h (files 0Bh, 11h), 254 = 99h/9Ah (files 15h, 1Ch). Rows 255 and up are empty.

| Tech | Who | On the DS | Ours now |
|---|---|---|---|
| 252 | Chaos Mage (280), Dream Devourer (296): Starfall | row 252, block 94h, pictures of file 9 | the SNES's filler row (a plain attack): WRONG |
| 253, 254 | no enemy's script | rows 253, 254 | - |
| 256-259 | Steel Shade (252): Energy Blast, Rend, Thunderfall, Scintillation | row empty: where their look comes from must be watched on the DS | stand-ins (foes.py, STAND_IN) |
| 261 | Alabaster Shade (253): Icefall | the same | stand-in |
| 263, 264 | Crimson Shade (254): Shadow Fire, Explosion | the same | stand-ins |
| 265 | Nu Guardian (288), Master-at-Arms (292), Once-King Dalton (294): Holy Light, Plasma | the same | stand-in |
| 260, 262 | no enemy's script | - | stand-ins, never seen |

The numbers of `mon_tec` are message numbers, not tech numbers.

To do: watch the Shades and one of 288, 292, 294 on the DS (`tests/nds.py`) and note block and picture file at 2145196 when a tech begins (the heroes' own animations are likely for the Shades, who are Crono's, Marle's and Lucca's shadows); then block 94h and the pictures of file 9 into the SNES's format for Starfall.
