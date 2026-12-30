; What v0.36 had thought up itself and what no longer belongs in the game (found 2026-12-30 by reading its changes one by one).
; SELECT held while the bag opens showed a list of its own quests: the original's words again.
org $C2AA86
assert read4($C2AA86) == $C27DE45C
 ldx #$FFFF
 stx $0F00
; Champion's Badge and Valor Crest were handed out when a menu opened, by story marks that nothing sets any more. The DS's scripts give them.
org $E4B07F
assert read4($E4B07F) == $7F0000AF
assert read4($E4B07B) == $79E68E79
 rtl
; Extras, the pages of the items: "In bag". For things without an item number the old marks were asked, so it always said 0.
; X = page of the section, $68 = start of the file in save memory. Carry set: A = the sign to write (tens are written here); clear: "--".
org $E4E900
assert read4($E4E900) == $9000DBE0
 cpx #$0100
 bcs .quest
 cpx #$00DB
 bcc .none
 cpx #$00E3
 bcs .none
 rep #$20                      ; eight things for the training of a monster: numbers in the Arena's record (arena.asm, !rItems)
 txa
 sec
 sbc #$00DB
 clc
 adc $68
 tax
 sep #$20
 lda.l $3007E4,x
 bra .count
.quest                         ; twelve things of the Lost Sanctum: a bit each (quest.asm, $7F01B0)
 cpx #$010C
 bcs .none
 rep #$20
 txa
 sbc #$00FF                    ; carry is clear here: minus $100
 tay
 ldx $68
 lda.l $3007B3,x
-
 dey
 bmi +
 lsr
 bra -
+
 and #$0001
 sep #$20
.count
 ldy #$0000
-
 cmp #$0A
 bcc +
 sbc #$0A
 iny
 bra -
+
 adc #$30                      ; carry is clear here
 cpy #$0000
 beq +
 pha
 tya
 clc
 adc #$30
 sta $2118
 stz $2119
 pla
+
 sec
 rts
.none
 clc
 rts
assert pc() <= $E4E9C0
 padbyte $00
 pad $E4E9C0
