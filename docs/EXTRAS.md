# The Extras: what the DS opens, and when

Read from the DS's program on 2026-12-27 (overlay 9, 21232E4-2123C58, menu mask at +19C0; overlay 6, 2122AC4-2122B48). The marks are kept for all files together, not per file.
**Ours** (v0.36's viewers) show every entry from the first finished game on. To build: the marks in save memory, the places that set them, and lists that leave out or hide what is not open ("-----", "???").

| Entry (texts 9-16) | Is in the menu when | Single entries open when |
|---|---|---|
| Theater | always | film 0 always, films 0A and 0B with endings 1 and 13 seen; the others when they were shown |
| Art Gallery | one of its 30 pictures is open | see below |
| Music Box | one of 69 songs was heard | the song was heard |
| Dojo | one of 116 techs was learned | the tech was learned |
| Bestiary | one enemy was met (lists of 158 and 88) | the enemy was met |
| Item Encyclopedia | one of 347 items was obtained | the item was obtained |
| Ending Log | one of 13 endings was seen | the ending was seen |
| Treasure Atlas | one of 8 eras is open | certain enemies met or items obtained, by era (21233xx-2123560) |

Pictures of the gallery (marks 00-1D): 06 with an enemy met; 07 and 0B at 30 % and 60 % of the songs, 09 and 0D of the techs, 0A and 0E of the items, 0C and (with another condition) 08 of the enemies at 60 % and 30 %; 10-16 with any finished game; 17-1D and 0F with the first one.
Techs, items and enemies in per cent stand on the page "Personal Data" (texts 1-7, save count too).

## The marks (read 2026-12-28, ARM9 202DBB0-202E528)
One bit each, 125 bytes in the DS's common save data, set by one routine per kind (all are asked by a twin beside it):

| Marks | Place | Set by | When |
|---|---|---|---|
| films, 2 bytes | +2486 | 202DBB0 (numbers from 0A on count 9 less) | a film is shown (2045CE8); 0 always; 0A and 0B when the menu opens and endings 1 and 13 are marked |
| pictures, 4 bytes | +2488 | 202DC5C | see below |
| songs, 9 bytes | +248C | 202DD1C, song number looked up in 20558D4 (69 songs) | a song begins to play (20435FC) |
| techs, 15 bytes | +2495 | 202DE24 | a hero learns it (202C7E0, 202C830, 202C86C); 6F-73 with items 301A-301E |
| items, 44 bytes | +24A4 | 202DEC8, item code to number by 2040204 | into the bag (202C1F0, 202C39C), put on (202B72C-202B768), what a hero wears when he joins (202A77C-202A7D0) |
| endings, 2 bytes | +24D0 | 202DF6C | completion screen (2122B3C) |
| eras of the atlas, 1 byte | +24D2 | 202E010 | when the Extras open, see below |
| enemies, 48 bytes | +24D3 | 202E048 | it stands in a fight that begins (213B12C) or steps into one (2155674); winning does not matter |

Parts of one enemy are marked together (`work/metgroups.py` runs the routine for all 380): 53+54, 55+56, 58+181+182, 62+63, 64+65, 97+98, 107+108, 110+111, 147+148+173 (Dragon Tank), 160+165+168 (Ozzie's three), 176+177+178 (Queen Zeal), 179+180, 183+190 (Mother Brain), 184+185, 203+204+205 (Lavos), 206+237+239 (Lavos Core), 209+210+211 (Giga Gaia), 215+216, 246+247. Spekkio 224-229: each marks the forms below it too.

**Eras** (texts 42-49, bit 0 up: Prehistory, Antiquity, Middle Ages, Present, Future, End of Time, Black Omen, Bonus Areas; all named must be marked): 01 Azala and Black Tyranno. 02 Magus (250) or picture 06. 04 Ozzie the Great, Melphyx, Rust Tyranno, and the Masamune (item 42). 08 the Rainbow (55) and Green Dream (3016). 10 Mother Brain and the Sunglasses (3026). 20 Lavos Core (239). 40 Queen Zeal (176). 80 Dream Devourer (296).
**Pictures**: 00-06 the seven heroes, when they join (202A7DC); 06 also with Magus met. 0A items 30 % and film 7 shown, 0E items 60 % and film 8. 08 enemies 30 % and film 4, 0C enemies 60 %. 09 and 0D techs 30 % and 60 % (of 116). 07 and 0B songs 30 % and 60 % (of 69). 10-16 with any finished game, 17-1D and 0F with the first.
Per cent of the items: of the sum over six item groups (204019C); of the enemies: of both lists, rounded, 99 at most until all are there.
**Menu**: an entry stands in the menu when one of its marks is set (mask 19C0: 01 theater, 02 gallery, 04 music, 08 dojo, 10 bestiary, 20 items, 40 endings, 80 atlas).

**To build on the SNES**: 125 bytes of marks beside our global ones in the save memory; hooks where the engine starts a song, adds an item, teaches a tech, sets up a fight, lets a hero join, and in our film player; the menu's mask; the viewers' lists. Marks begin with the first New Game after the build; files that are older get what they show by themselves (heroes, techs, items in the bag).

**Our viewer** (`src/mod35.asm`, Browse): every entry is a finished page; $00 = section x 2, $02 = number in it, $06 = how many; all moves end at `.set`. Sections (Pages, x 2 = 02-12): 02 theater 10, 04 gallery 31, 06 endings 13, 08 bestiary 246 (158 + 88, A shows the second set), 0A items 268, 0C techs 116, 0E atlas 14, 10 songs 69, 12 the atlas's single pages; first menu 8 entries (ExtraSections).
**Built 2026-12-28** (`src/dsport/extras.asm`, `extras.py`; marks at $3F7E00, one set for all files): songs by a hook at C70004, enemies at FDB45B, films before our player, the rest (bag, what the heroes wear, their techs, who is in the party, quest items) by a sweep, a little in every picture of a room. Seen running: menu passes over empty sections, title song, heroes, gear and the Dream Devourer marked. Our films count as the pages do (the DS's numbers less two). Since build 8 closed entries are shown as ??? (extras.asm, GapPage: one page for a stretch of them; the lists of films and songs hide their names). "Usable by" names only heroes who have joined in the file chosen on the title screen, and the line is gone when there is none of them (UsableBy, `tests/t_usable.py`). The DS does the same with small faces: its Extras ask for a file first, and it reads byte +1171 of that game (21334C0; seen in the DS game with several values, 2026-12-31). Ours is $7F01EF, saved at $7F2 of a file, unused by the scripts and the code of both games; for older saves the list of the party ($580) counts as well. A thing for all seven says "All".
Plan it followed: at `.set` ask the mark of the page and move on in the same direction until an open one comes; a section without an open page cannot be chosen from the first menu; page -> mark by a table for each section, made at build from the DS's lists (ex_mon, ex_item, techs, songs).

## The pages with all that the DS has (2026-12-29, build 7)
v0.36's pages had left out much. Made anew at build time (`encyclo.py`, `atlas.py`, `encyclopages.py`; packer `pages.py`), code in `extras.asm`, test `tests/t_encyclo.py`:
- **Names** of the sections, films and endings are the DS's (msg/big: extra 9-16, ex_illust 30-39, ex_ending).
- **Bestiary** (overlay 18, 219B1BC): HP, Defense, Magic Defense, EXP, TP, G (arm9, 24 bytes an enemy: 0 HP, 13 magic defense, 15 defense, 16-19 light, shadow, water, fire: 1-3 weak, 0 immune, bit 7 absorbs), treasure and charm, locales, techs. Lavos (231): ??? for the values and elements. The second list (88) is marked BOSS.
- **Item Encyclopedia** (overlay 9, 2134220 and 2132EBC-2133938): the 259 things of 204018C in the order consumables, weapons, helms, armor, accessories, key items; description (item_mes2), effects (item_sub), power (??? for weapons that only Ayla or nobody can use), who can use it, Purchase only for what is in the list of 29 shops (2153138) or the Jerky (9900 G), Sell half the price unless mark 4 of the record forbids it, where (ex_itemget). The viewer's code still asks by the page numbers of v0.36: table OldItem.
- **Dojo**: single, dual or triple tech, for each hero his tech and MP, in the order of the heroes, as 2044B04 puts them together: record of 15 bytes at 2061420 (+0 group, 2060F3C who; +5 which cost, 2060EF4; +11 which techs). The menu table C28DB of the original is not the same: do not use it.
- **Personal Data**: ninth line of the menu and a page of ours: the DS has the words for it (extra 1-7), but no such page was found in its program. It shows the same per cents above its lists, and so they are rounded as there: enemies up, 99 at most until all (ov18 219A840), items (of 259) and techs (of 116) down, 1 at least (ov9 2130B58, 212C9C8). Below them the file's count of saves (byte 664 of a file).
- **Treasure Atlas**: the DS's own tables in overlay 9: pictures 2148854 (523 x five halfwords: number, file, part, room, part of the room), treasures and ways 2141BB4 (records of different length, see `atlas.spots`), the places of its ten world maps 2148454 (names: map.msg). An item is a line of ex_item up to picture 383 and a DS item above. On one screen: a world page for each era, then its rooms by places (L and R: the next place), the marks as sprites over the picture, the contents below. Our small pictures show the DS's whole picture, its numbers count only in the part that can be seen (`atlas.whole`).
  Our 518 room pages are not the DS's number: its table has 523 entries. Nine of them have no page of ours (no way leads to them, none holds a treasure); six pages of ours show pictures the table does not list, and seven show entries no way leads to on the DS. The 493 treasures are the same.

## The completion screen (overlay 6, 2122CD4)
After the ending's number and name: ending 13 and no Dreamseeker in the bag or in Crono's hand: the message that it was obtained; otherwise, with the first finished game only: the message that the Ending Log is open. Then the question about saving.
Ours had left out the second message and showed the first one after saving. Corrected in build 4 (arena4.asm).
