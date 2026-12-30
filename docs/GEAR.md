# The DS version's new equipment and food

Records (price, wearers, power, critical rate, effect number, stat boosts, food): byte for byte the DS's (`tests/t_gear.py`). Original pieces: the DS changed none of them (all 720 bytes of the first records are equal).
What a piece does beyond its record is code. Up to 2026-12-30 that code was v0.36's own guess; now it follows the DS program (`src/dsport/gear.asm`). Addresses: overlay 3 (fights) unless said otherwise. The DS's fight code is the SNES code carried over routine by routine, so places match: record of a fighter +0 = $7E5E2D, damage = $AD89, attacker $B1F4, target $B1F6.

| Piece | DS rule | Read at | v0.36 did |
|---|---|---|---|
| Spellslinger (effect 3A, formula 15) | damage x 2 x last digit of MP; digit 0: damage unchanged; after defence | 212F14C | attack value x digit before defence, digit 0: nothing |
| Venus Bow | 777 for a blow with the weapon, set after shields | 2129718 | 777 before shields, so a shielded enemy lost less |
| Master's Crown | every hit of the wearer x 125/100 | 21296F0 | a status bit instead |
| Nu Arcana | blow with the weapon; target's +1A bits 0-1 clear; roll 0-99 is 10 or less: damage = HP - 1 | 2129740 | roll 9 or less, another safety bit, not above 10,000 HP |
| Regal Gown (effect 39 = `26 44`) | the marks of Guardian Helm (04) and Prismatic Dress (40): 7/10 of physical and of magic damage, no stacking with the shields of a tech | table 0x60324 of arm9 | a third less, on top of shields |
| Elemental Aegis | the four element values 0; damage x 4 / value, and the division gives 0 | arm9 202B974, 212E2AC, 2126250 | any attack with an element: 0 |
| Valor Crest, Dragon's Tear | critical rate + 20 at the start of the fight, 95 at most | overlay 0, 211310C | + 25 for Ayla only; + 20 without a limit |
| Champion's Badge | with the Masamune (3D, 42) critical rate 50, as Hero's Badge; MP cost (n + 1) / 2 | overlay 0 21130EC, 2121A18, arm9 2044CEC | the same |
| Angel's Tiara | mark 80 at +25: Haste | overlay 0, 2113090 | the same |
| Uranian, Pontic, Promethean, Hadean Mirror | 25 in 100 (record), not if the attack has element 80, 20, 10, 40 | overlay 0, 21114D4 | the same |
| Aresian Mirror | 25 in 100, only if the attack's formula is 3 (magic) | overlay 0, 2111528 | all but physical ones |
| Dreamseeker, Apocalypse Arm, Dreamreaper, Judgment Scythe, Stardust Bow | record only (critical rate; effects 38, 2F, 26, 29 of the original) | - | the same |

The byte the DS's mirrors ask for the element (+199A) is a copy of `$B190`, the element of the attack just made: 2110EEC, 2110F8C and 2113468 copy four bytes from `$B18E` there. We ask the element at the same moment. Enemy attacks have one part each and the 23 plain blows neither element nor formula 3 (read from the tables), so both ways give the same for every enemy attack; and only the enemies' own actions start a reaction (`$B3B9`), in both games.
Left away as not reachable by normal numbers: the DS's 16-bit overflow of the Spellslinger above 3,640 damage (ours stops at the 9,999 limit).

## Checked against the DS's own program (2026-12-30)
The DS's routines were run themselves, in a small ARM interpreter, on the same random fights as ours in a 65816 interpreter; so the reference is the DS's code and not our reading of it.
| What | DS | ours | Cases | Different |
|---|---|---|---|---|
| A hit from raw damage to the end: shields, Master's Crown, Venus Bow, Nu Arcana, Spellslinger | 21294CC | C1DCAD | 6,000 | 1: the overflow above. In 10 more the original's own arithmetic slips (STATUS.md, Open) |
| Start of a fight: all 128 bytes of a person's record, all 200 weapons, helmets, armours and accessories, old and new | 2112FA0 (and 202B96C for the Aegis) | C1FD0A | 9,000 people | 0 |
| Damage by elements, the Aegis's 0 among them | 212E2AC | C1EF39 | 3,000 | 0 |
Mirrors (21113C8 beside FDAC6D) and the cost of techs (21219FC, 2044CEC beside C1CBF6) were read side by side.
In real fights: `tests/t_gearfx.py`, `tests/t_shields.py`.
