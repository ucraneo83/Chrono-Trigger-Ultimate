# How enemy techs look: the DS's new animations

Read from both games' files and programs on 2026-12-27 and 28. Older notes that called Starfall "a plain attack" and spoke of stand-in animations were wrong: they looked at a table (CD4F26) that the game does not use for an enemy's tech.

## The tables
| What | SNES | DS |
|---|---|---|
| **How a tech looks**, one row a tech | CD5526, 256 rows of 7 bytes: block, pack 1, pack 2, arrangement, colours 1, colours 2, a hero's tech it calls (FF none) | overlay 3, 2191988, 266 rows of 5 bytes: block, picture file (`effect/obj/ObjEffect_*`), colours 1, colours 2, the same last byte |
| Blocks of commands | CD61F0, 256 words into bank CD | overlay 0, 2116224, offsets in `PS_BIN/BattleAnimeDate/MonSeqDat.bin` (add 6E0C for the SNES's place) |
| Colours 1, colours 2 | CD6A2C, CD666E | overlay 0, 2116024, 2116624; the data is in bank CD of both (`YANBIN6.BIN`) |
| Arrangements | D10060, words into bank D1, packed like maps | the NCER files |

All 256 old rows are the same in both games (block, colours, last byte), and 246 of 256 blocks. New on the DS: rows 256-265 and blocks C2-CA (and C0, which nobody calls).

- Arrangement, unpacked: for each picture `wh` (blocks of 16 x 16, up to 7 x 7), one bit mask a row (bit 7 = left), then tile and mirroring (40 across, 80 down) for every block in use, then FF FF.
- Pack: 32 words at CFA000 + 64 x number: bits 0-12 the tile (8 bytes each from D00000 on), bit 13 two instead of three bits a dot, bits 14-15 mirroring; the word at CFE000 + 2 x number gives each eight tiles their group of colours. Pack 1 loads four packs (tiles C0-13F), pack 2 two more (140-17F).
- A block begins with two masks and the places of its parts (one for each bit set); behind them no addresses, so a block may be moved.

## The ten new techs
Our numbers 195-204 (the DS's 256-265). Until build 6 their rows were empty. Now (`foes.look_rows()`): the DS's rows, its nine blocks in free places of bank CD (F9C0, 5D06, 6432), 18 colour entries. Pictures and colours are all in the SNES game already; which packs a DS file means was compared dot by dot (`work/filemap3.py`).

| Tech | Who | Block | File = packs, arrangement |
|---|---|---|---|
| 256 Energy Blast | Steel Shade | C2 | 39 = E8 EC 21 |
| 257 Rend | Steel Shade | C3 | 3B = D6 00 27 |
| 258 Thunderfall | Steel Shade | C4 | 3A = F1 00 22 |
| 259 Scintillation | Steel Shade | C5 | 3E = FC 00 08 |
| 260 | nobody | C6 | 40 = 0A 0E 0E |
| 261 Icefall | Alabaster Shade | C7 | 44 = FC 00 25 |
| 262 | nobody | C8 | 45 = E1 02 1F |
| 263 Shadow Fire | Crimson Shade | C9 | 4A = EB 00 0B |
| 264 Explosion | Crimson Shade | CA | 48 = F1 00 0A |
| 265 Holy Light, Plasma | Nu Guardian, Master-at-Arms, Once-King Dalton | BB (old) | 97 = FC 00 00 |

Starfall (252: Dream Devourer, Chaos Mage) has the same row in both games (80 CE 0B 35 29 29 FF) and was right all along; seen running 2026-12-28: discs gather in an arc and strike the hero.

Seen running on 2026-12-29 (`work/techlook.py`: in a copy of the ROM the Alabaster Shade gets the look of another row): 196, 197, 198, 203, 204; before that 195, 200, 202 in the fights themselves. 199 and 201 are called by nobody. Row 204 is the same as the original's 187 (Umbral Embrace): the heroes stay white while it lasts, that belongs to it.
