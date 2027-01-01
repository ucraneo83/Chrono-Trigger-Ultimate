# The Arena of the Ages: what the DS does

Reference: `tests/nds.py` runs the DS game itself (DeSmuME core in `toolchain/desmume`, copied from Codex's folder). States of ours in `work/nds`:
`arena_a` (just entered), `arena_b` (introduction over), `arena_d` (four smidges to choose from), `arena_e` (chose the flame smidge, starter kit received), `arena_f` (status screen).
`work/ndsarena3.py <from> <to> RIGHT:24 'A*18' w60 k` plays on from a state and draws a contact sheet.

Room 667 with the DS's script holds everything said and walked; its special screens are commands C8 04 / 06 / 08 / 0A and FD 00 / 01.
Overlay 13 (loaded at 0x21216E0) is the Arena's own code: status, training, battle, wireless (wireless is left out on purpose).

| Table (overlay 13) | Content |
|---|---|
| 0x214913C, 20 bytes a row | monster 1-59: number, HP, strength, speed(?), ... eight abilities, trust; e.g. Flame Smidge 1500 HP, 23 20 18 20 23 20 20, trust 15 |
| 0x2148D4C, 8 bytes a row | 123 techs: number, element/group, kind, power class |
| up to 0x2148D48, 12 bytes a row | forms: number, era/class, element, stage, three bytes |

Status screen: name, element, wins (and wins in a row), HP, Strength 23, Speed 20, Evasion 20, Magic Defense 20, Accuracy 20, Magic 18, Stamina 23, Trust 15; Train Monster / Toggle Display (techs) / Release Monster.

## The rules, read from the DS's code (2026-12-27)

Monster record at 0x20FD770 (0x90 bytes):
+0 monster, +1 next form, +2 element (0 fire? .. 3), +3 stage (0-3), +4 state (0 none, 1 here, 2 training, 12 won, 13 lost), +5 training result, +6 wins against the house, +8 wins by wireless, +A wins in a row, +C losses, +E trainings;
eight-byte groups (value, change now, form's base, bonus gained): +10 HP, +18 strength, +20, +28, +30, +38, +40 magic, +48 stamina, +50 trust; value = base + bonus, at most 9999 / 99;
+58 item taken along, +5A three techs, +5D new tech and +5E its place, +60 prize or gift, +64 / +68 start and end of training, +8C back from training, +8E opponent.

Forms (overlay 13, 0x2149628, 24 bytes): number, picture, palette, -, statistics row, element (byte 10), -, techs of kind 3, 2, 0, 1 (words 7-10), home era (word 11).

**Training** (0x204C750; era 0-4, item 0x4014-0x401B) takes 600 seconds of playing time. Change of each value =
table 0x205D42C (9 bytes per stage) + chance (HP 0-19, others 0-2, trust 0) + table 0x205D540 (9 bytes per era) + table 0x205D66C (9 bytes per item). Then the first of these that happens:
1. *New form* (0x204D684). Stage 0: 5 wins or more, 30 % -> table 0x205D35C[element*5+era]. Stage 1: 15 wins, 20 % -> 0x205D320[...]. Stage 2: 30 wins (or 10 by wireless), 20 % -> 0x205D264[era]; failing that, and stage 3 always: 15 trainings or 5 losses, in the form's home era, 20 % (stage 3: 10 %) -> back to stage 1, table 0x205D334[element*5+era] (stage 3: 0x205D348, element by chance). Item 0x401B adds 35 % to each. A new form keeps the bonuses, takes the new base values, changes its techs for its own of the same kind and clears losses, trainings and wins in a row.
2. *New tech* (0x204D92C): only with items 0x4015-0x4018 (one per element): 50 %, less 45 in eras 0 and 4, less 15 in eras 1 and 2. Not if it already knows one of that element. Goes to an empty place, or replaces one by chance when all three are taken.
3. *Other element* (0x204DB88): same items, 10 % (stage 2: 15 %), never at stage 3 or its own element -> 0x205DB38[stage*60+element*15+era*3+which].
4. *Gift* (0x204DD10): lists at 0x20650DC[stage*5+era]: pairs (chance in 100, item), FFFF = end.

**Battle results** (0x204CC10 won, 0x204CD8C lost): trust +2/1/1/-2.. by stage (tables 0x205D24C won, 0x205D248 lost); prize lists per tier 0x20650AC (house), 0x20650C4 (wireless), 0x205D624 (special opponents), 0x205D2DE (lost).
**Opponent** (0x204DD5C): stage 0 with 3 wins in a row 75 %: monster 0x32; stage 1, 3 in a row, 60 %: 0x33 or 0x34; stage 2, 5 in a row, 60 %: 0x35 or 0x36; stage 3, 5 in a row, 50 %: 0x37; else by chance from the tier's list 0x206512C[tier*4+stage] (first byte = how many).

**Battle** (attack 0x2139528; fighters at 0x214C6E0 and 0x214C714, 0x34 bytes: number, element, +4 techs known as bits, +6 HP, +8 most HP, +A strength, +C speed, +E evasion, +10 magic defense, +12 accuracy, +14 magic, +16 stamina, +18 trust, +1A state bits).
- Both act by themselves whenever their gauge is full. The held item (0 Slops ... 7 Feral Wrath, 8 none) is used with the chance 60 + trust/3 %; if not, it stays held and the monster strikes.
- Hit when chance(100) < 100 - 0.4 x evasion of the other. Critical (x2) when chance(100) < own accuracy.
- Strike: (60..80)/10 x strength x (2 - stamina of the other/100).
- Element item with a known tech of that kind: (class x 10 .. class x 10 + 20)/10 x magic x (2 - magic defense/100); x2 if the tech is of the monster's own element, x1/2 if of the opponent's. Without such a tech: a plain strike, never critical, item lost.
- Slops: HP + most HP x (0.1 + trust/1000). Hawk Talon: strength + 5. Shield Cloak: damage taken x 2/3. Feral Wrath: criticals double once more. State bit 0: evasion and accuracy count as 0; bit 1: holds on to its item.
- Damage at least 1.
- Gauge: starts at 0, +2 per frame (+1 when slowed) while nobody is acting; limit = int(120 x (3.7 + 19/(1 + speed))) = 444 + 2280/(1 + speed). Both full at once: the faster first, a draw by chance.
- After each of a monster's turns its counters go down by one: Hawk Talon 7, Shield Cloak 4, Feral Wrath 3 (table 0x2145600); states 3 each.
- A tech whose byte 5 is 1, 2 or 3 also puts the opponent in that state when it hits (1: evasion and accuracy 0; 2: keeps its item; 3: gauge at half speed). The plain strike has a tech number of its own (word 6 of the form).
- The house's monster (0x213ADAC): number from the opponent rule above; row of table 0x2148BF8 with word 1 = own stage + 1 and word 2 = tier: grade by chance between word 3 and byte 8, item habits by chance between bytes 9 and 10. Its values = its base values + the grade's row (0x2148B44: number, HP, strength, accuracy, magic, speed, stamina, magic defense, evasion, trust); it knows all four kinds of techs.
- Its items: when idle it draws every 0-119 frames (after its own turn 0-29): row of 0x2148AA4 (number, then the chances of items 0-7 in 100, else nothing).

Pictures: Pit `/wireless/bg/bridge_battle_*`, monsters `/chara_trans/obj_cmu_mon_%02d.*` (number = word 1 of the form) with palette `/chara/ObjPlt_0%03d.NCLR` (word 2), effects `/wireless/obj/obj_efe_cmu_%02d_%d.*`.

**Timelines** (`/wireless/MonsDat/wMD_%04d.dat`, one file per monster, 4240 bytes of words; six actions: 0 strike, 1 critical, 2-5 the techs of kind 0-3; 0x1234 ends each list; times in frames from the start of the action):
- 0x000 + 200 x action: up to 10 moves of 10 words: kind (0 stay, 1 go straight, 2 jump there, 3 pass through the target, 0xB go home, 0xC turn round and go home, 0xD turn round and jump home, 0xE go home level and take the other's layer), start, end, length, time of the damage (0 none), animation, flags (1 start the animation again, 2 let it repeat), target (0 own place, 1 the opponent), dx, dy (dx mirrored for the right side). A jump is a sine arc of 16 dots.
- 0x4B0 + 40 x action: times at which the opponent's hurt pose starts, ends, starts, ends.
- 0x5A0 + 40 x action: pairs time, sound. Sound = number + 0x100 for the second channel (function 0x20445F0: the SNES's commands 18 and 19). Which set the number means says a flag (0x20FCDB4): the Arena sets it when the fight begins (0x2138E80), after the start signal 5A (0x2138DEC), and clears it with the next screen; then recording number + 0x100 plays. On the SNES it is engine command 70 with 1 or 0 (`SoundSet` in `arena3.asm`).
- 0x690 + 640 x (action - 2): up to 20 effects of 16 words: file, sub-file, path (0 fixed, 1 line, 2 wave, 3 circle), shown from, moves from, ?, moves until, shown until, layer, anchor (0 attacker, 1 opponent), two parameters, x0, y0, x1, y1. File 50 = colour over the screen: from w3 to w4 in, from w6 to w7 out, strengths w10 w11 w12, colour w13-w15 (0-31). Wave: line plus sine, w10 half turns, height w11. Circle: centre (w13, w14), start angle w10 x 0x2000, speed w11 turns, radius w12, w15 = 1 shrinking.
- Animations of the monsters: 0 standing, 1 / 2 walking, 3 ..., see `src/dsport/dsobj.py` moves().

**Checked on the DS** (tests/nds.py, 2026-12-27): gauge limits 552 and 586 for speeds 20 and 15; Fire Blast moves dot by dot as its timeline says (work/ndstech.py); trust 15 -> 19 after a first win; training with Slops in the Present changed all nine values inside the ranges of the formula.
Era rows of the tables: 0 Future, 1 Present, 2 Middle Ages, 3 Antiquity, 4 Prehistory (texts 38-42 and 96-100 of wireless1). Memory order of the abilities: strength, speed, evasion, magic defense, accuracy, magic, stamina, trust.
Elements (byte 10 of a form; kinds of techs): 0 fire, 1 water, 2 shadow, 3 light.
Course of a battle: a message brings the player's monster in (walks in, animation 7), another the opponent's, then the gauges; the message window names the tech, then the damage, the number stands over the target; the target flashes white; a message names the winner, who walks to the centre and jumps (animation 7); prize picture with the hero.
States in work/nds: arena_k battle begins, arena_l in the battle, arena_win prize screen, arena_o choose an item, arena_p choose an era, arena_q monster gone.

## The Arena on the SNES (state 2026-12-27, 13:00)

Layout rule (2026-12-27): the DS's two-screen touch interface stays out; every screen is one SNES screen with the game's own windows, hand and pad.
Code: `src/dsport/arena.asm` (engine, script command FD, file screen), `arena2.asm` (stable, training, release, merchant), `arena3.asm` (fight, prize), `arenafx.py` / `arena.py` (pictures, timelines, tables, texts).

More rules measured on the DS (recordings `tests/ds_moves.py`, `work/ndsanim.py`, `work/item_ds.py`, `work/glow_ds.py`):
- Moves run one after the other: one whose start lies inside the one before waits until that one's end time. The first picture of a move does not move; a jump's arc is one step ahead of its way; the height of its last step stays visible (only shown, not part of the way) until the next move begins, but the speed of the next move is reckoned from the height shown.
- Offsets of circles and waves are cut towards zero. Effects start to move when they are shown, not before.
- End of a fight: both stand (animation 0) under the message for 182 pictures; the winner walks (animation 2) in 92 pictures to (128, 104) and jumps (7) until a button or about 340 pictures. Prize screen: always the same heading, the winner hops once every 121 pictures, a loser stands still.
- States: slowed shows before confused, confused before blinded; signs = `chara_trans/Chara_0180` animations 5, 1, 4 with palette `ObjPlt_0218`, at the monster's own place, moving with it.
- Items: Slops = hop (29 pictures), healing lights `obj_efe_cmu_01` at (-24, -48) for 48 pictures, green number. Hawk Talon, Shield Cloak, Feral Wrath = hop, then the outline (colour 12) rises 16 steps in red, green or blue and falls again (times in arena3.asm, `.when`); 150 pictures in all.
- A win against one of the special opponents 0x32-0x37 starts the count of wins in a row anew. Wins stop at 999.
- Hall: after a release a time gate opens (black disc, on the DS too: this room has no layer with the gate's swirl). The rug at the left asks whether to go back to the End of Time, or to the title screen when variable 0E bit 1 is set.

File screen: X Extras and Y Arena appear only once a finished game is marked ($307FE2), as on the DS. Y loads the file and puts the party into the hall (0E bit 1, file number in bits 4-5); saving there keeps the file's own place in the story, so Continue goes on where the player was.

Tests: `t_hall` (first visit, training, prize match), `t_hall2` (merchant, release, both ways out), `t_eot` (way in from the End of Time and back), `t_title` (file screen, save, continue), `t_pitmoves` (130 actions against the DS's recordings), `t_pitsounds` (the sound chip's set of effects, every action and item heard, nothing rings on), `t_pitrules` (each turn against the formulas, opponents), `t_pittrain` (training results), `t_pitprize` (records and prizes).
