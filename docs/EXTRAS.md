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
STILL TO READ before building: which picture each mark is, the conditions of the eight eras, who marks films and songs (callers of 202DBB0 and 202DD50 and their neighbours).

## The completion screen (overlay 6, 2122CD4)
After the ending's number and name: ending 13 and no Dreamseeker in the bag or in Crono's hand: the message that it was obtained; otherwise, with the first finished game only: the message that the Ending Log is open. Then the question about saving.
Ours had left out the second message and showed the first one after saving. Corrected in build 4 (arena4.asm).
