; What the DS version's new equipment does in a fight, by the DS game's own rules (docs/GEAR.md says where each was read).
; Up to 2026-12-30 this was guesswork of v0.36 (gear18.asm, base36.asm); the records of the items were right.
; In a fight: a record of $80 bytes for each of three people, then the enemies, from $7E5E2D. $5E54 helmet, $5E55 armour,
; $5E56 weapon, $5E57 accessory. X = record. A 8 bits, X 16, data bank $7E, direct page 0.
org $C1FD0A                    ; once, when a fight begins
assert read4($C1FD0A) == $DCFBD122
 jsl GearStart
org $DCFBD1
assert read4($DCFBD1) == $FDB55522
GearStart:
 jsl $FDB555                   ; the original: the effects named in the records of weapon, armour and helmet
 php
 phx
 pha
 ldx #$0000
.person
 lda $5E57,x
 cmp #$F3                      ; Champion's Badge: half of all blows with the Masamune are critical, as with the Hero's Badge
 bne +
 jsl $FDB3EB
 bra .armour
+
 cmp #$F2                      ; Valor Crest and Dragon's Tear: 20 more in a hundred blows are critical, 95 at the most
 beq .sharp
 cmp #$94
 bne .armour
.sharp
 lda $5E72,x
 clc
 adc #$14
 cmp #$60
 bcc +
 lda #$5F
+
 sta $5E72,x
.armour
 lda $5E55,x
 cmp #$E9                      ; Regal Gown: the marks of the Guardian Helm and of the Prismatic Dress, seven tenths of either kind
 bne +
 lda $5E53,x
 ora #$44
 sta $5E53,x
 bra .helmet
+
 cmp #$EA                      ; Elemental Aegis: the four elements do nothing (the game divides by these; its division by 0 gives 0)
 bne .helmet
 stz $5E6C,x
 stz $5E6D,x
 stz $5E6E,x
 stz $5E6F,x
.helmet
 lda $5E54,x
 cmp #$ED                      ; Angel's Tiara: Haste for the whole fight
 bne +
 lda $5E52,x
 ora #$80
 sta $5E52,x
+
 rep #$20
 txa
 clc
 adc #$0080
 tax
 sep #$20
 cpx #$0180
 bcc .person
 pla
 plx
 plp
 rtl
; the last word on a hit, after defence, elements and shields, before 9999 is made the limit
GearHit:
 ldx $B1F4                     ; who strikes
 cpx #$0180
 bcs .done
 lda $5E54,x
 cmp #$EC                      ; Master's Crown: a quarter more, whatever the attack
 bne +
 rep #$20
 lda $AD89
 lsr
 lsr
 clc
 adc $AD89
 bcc ++
 lda #$FFFF
++
 sta $AD89
 tdc
 sep #$20
+
 lda $B18E                     ; from here on: blows with the weapon only
 bpl .done
 lda $5E56,x
 cmp #$1C                      ; Venus Bow: 777, whatever stands in the way
 bne +
 ldx #$0309
 stx $AD89
 ldx $B1F4
+
 lda $5E57,x
 cmp #$EE                      ; Nu Arcana: eleven times in a hundred the enemy keeps 1 HP, unless it is safe from such things
 bne .done
 ldx $B1F6
 lda $5E47,x
 and #$03
 bne .done
 phx
 tdc
 tax
 lda #$64
 jsl $C1FDCB                   ; 0 to 99
 plx
 cmp #$0B
 bcs .done
 rep #$20
 lda $5E30,x
 dec
 sta $AD89
 tdc
 sep #$20
.done
 ldx $AD89
 cpx #$270F
 rtl
assert pc() <= $DCFD00
 padbyte $00
 pad $DCFD00
org $C1DD75
assert read4($C1DD75) == $E0AD89AE
 jsl GearHit
 nop #2                        ; the comparison's result is used next
org $C1DD04
assert read4($C1DD04) == $DCFC1622
 lda $5E4E,x                   ; the original's own words again
 ora $5E53,x
org $C1ED8C
assert read4($C1ED8C) == $C5FA0022
 lda $5E72,x
 sta $1C
; Spellslinger: the damage times twice the last digit of the MP; with 0 as the last digit the damage as it is
org $C1EA87
assert read4($C1EA87) == $C5FA2C22
 jsl GearDigit
 nop
org $C5FA00
assert read4($C5FA00) == $855E72BD
GearDigit:
 ldx $B1F4
 cpx #$0180
 bcs .plain
 lda $5E56,x
 cmp #$2B
 bne .plain
 rep #$20
 lda $5E34,x
 sec
-
 sbc #$000A
 bcs -
 adc #$000A                    ; carry is clear here
 asl
 beq .ready
 tax
 lda #$0000
-
 clc
 adc $AD89
 bcs .most
 dex
 bne -
 bra .store
.most
 lda #$FFFF
.store
 sta $AD89
.ready
 tdc
 sep #$20
.plain
 lda $20
 sta $B2CC
 rtl
assert pc() <= $C5FA74
 padbyte $00
 pad $C5FA74
; The mirrors strike back one time in four (their records say so), but not at their own element; the Aresian Mirror only at magic
; (formula 3 of an attack). The chance is noted when the attack is made: the element is forgotten when the turn to strike back comes.
org $C1D878
assert read4($C1D878) == $DCFD4522
 jsl MirrorKind
org $DCFDA3
assert read4($DCFDA3) == $10AE4EAD
MirrorKind:
 sta $AE55
 and #$F0
 pha
 lda $AEEB
 cmp #$03
 beq +
 pla
 ora #$04
 bra ++
+
 pla
++
 jml $DCFD56                   ; gear18.asm, SetMirrors
assert read4($DCFD56) == $00A248DA
assert pc() <= $DCFDEA
 padbyte $00
 pad $DCFDEA
