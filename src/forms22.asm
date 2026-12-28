; Direct page $2a active class (0 = automatic), $2b candidate, $2c item label,
; $2d cost mask, $2e resulting affinity, $2f preview label, $5a selected era + 1.
; All four save bytes are shared with 0.21. Bx stores a class branch. The two
; progress nibbles hold (progress-2)*21+branch. Inventory nibbles are unchanged.
org $DBB800
Load22:
 lda.l $7f0026
 and #$f0
 cmp #$b0
 beq .manual
 cmp #$a0
 bne .bad
 lda.l $7f0027
 and #$0f
 cmp #$09
 bcs .bad
 sta $01
 cmp #$08
 bne .ok
 lda.l $7f002f
 lsr
 lsr
 lsr
 lsr
 cmp #$06
 bcs .ok
 sta $30
.ok
 sec
 rtl
.bad
 stz $01
 stz $30
 stz $2a
 clc
 rtl
.manual
 lda.l $7f002f
 and #$f0
 sta $31
 lda.l $7f0027
 and #$0f
 ora $31
 cmp #$fc
 bcs .bad
 ldx #$0002
-
 cmp #$15
 bcc +
 sbc #$15
 inx
 bra -
+
 asl
 asl
 sta $31
 txa
 cmp #$08
 bcc +
 sec
 sbc #$08
 sta $30
 lda #$08
+
 sta $01
 lda.l $7f0026
 and #$03
 ora $31
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l $7db920,x
 beq .bad
 sta $2a
 jsr Index22
 lda.l $7db503,x
 cmp $01
 beq .ok
 bcc .ok
 bra .bad
Index22:
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 tax
 sep #$20
 rts
Save22:
 lda $2a
 bne .manual
 stz $5a
 rtl
.manual
 jsr Index22
 lda.l $7db500,x
 inc
 sta $5a
 lda.l $7db501,x
 sta $31
 lda $01
 clc
 adc $30
 dec
 dec
 beq .packed
-
 pha
 lda $31
 clc
 adc #$15
 sta $31
 pla
 dec
 bne -
.packed
 lda.l $7f0026
 ora #$10
 sta.l $7f0026
 lda $31
 and #$0f
 sta $24
 lda $32
 and #$f0
 ora $24
 sta.l $7f0027
 lda $31
 and #$f0
 sta $24
 lda.l $7f002f
 and #$0f
 ora $24
 sta.l $7f002f
 rtl
; Build the offer from the actual affinity, grade, era and item inventory.
Offer22:
 lda $2b
 jsr Index22
 lda.l $7db500,x
 sta $07
 lda.l $7db502,x
 cmp #$04
 bne +
 lda $00
+
 sta $2e
 stz $2c
 stz $2d
 lda.l $7db503,x
 cmp $01
 beq .unlocked
 bcc .unlocked
 lsr
 clc
 adc #$0a
 sta $2c
 rtl
.unlocked
 lda $2a
 cmp $2b
 bne +
 lda #$0e
 sta $2c
 rtl
+
 lda $2b
 cmp #$31
 bcc .ordinary
 lda #$80
 sta $2d
 lda #$05
 bra .test
.ordinary
 lda $2e
 cmp $00
 bne +
 rtl
+
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l Costs22,x
 sta $2d
 txa
 inc
.test
 sta $2c
 lda $2d
 and $32
 bne +
 lda $2c
 clc
 adc #$05
 sta $2c
+
 rtl
Costs22:
 db 2,4,16,8
; Era bonuses are derived at entry, never accumulated in the permanent stats.
Boost22:
 ldx #$0000
 lda $02
 cmp #$03
 bcs +
 ldx #$0001
+
 lda $5a
 cmp #$01
 bne .magic
 txa
 clc
 adc $02
 sta $13
 rtl
.magic
 cmp #$04
 bne .done
 lda $10
 clc
 adc #$06
 sta $10
 sta $11
.done
 rtl
Attack22:
 ldx $5a
 cpx #$0003
 bne +
 clc
 adc #$02
+
 rtl
Defend22:
 ldx $5a
 cpx #$0005
 bne +
 cmp #$02
 bcs .reduce
 lda #$00
 rtl
.reduce
 sbc #$02
+
 rtl
Labels22:
 db "    NO ITEM     "," USE FLAMECLAW  ","  USE SEAFANG   ","  USE LUXWING   ","  USE DUSKEYE   "
 db "USE FERAL WRATH "," NEED FLAMECLAW ","  NEED SEAFANG  ","  NEED LUXWING  ","  NEED DUSKEYE  "
 db "NEED FERAL WRATH","   WIN TWICE    "," WIN FOUR TIMES "," WIN SIX TIMES  "," CURRENT CLASS  "
assert pc() <= $DBBF00

org $E42D60
PickClass22:
 lda $07
 jsr I8
 lda.l $7db900,x
 sta $2b
.draw
 jsl Offer22
 lda #$14
 jsr Single
 lda $2c
 asl
 asl
 asl
 asl
 jsr I8
 ldy #$7ec8
 sty $2116
 ldy #$0010
-
 lda.l Labels22,x
 cmp #$20
 bne +
 lda #$bc
 bra ++
+
 clc
 adc #$61
++
 jsr SupplyGlyph
 inx
 dey
 bne -
.wait
 jsr Poll
 lda $23
 bmi .back
 and #$03
 beq .pads
 cmp #$02
 beq .previous
 lda #$05
 bra .browse
.previous
 lda #$04
 bra .browse
.pads
 lda $22
 bit #$20
 bne .left
 bit #$10
 bne .right
 bit #$40
 bne .auto
 bpl .wait
 lda $2c
 cmp #$06
 bcs .wait
 lda $2d
 trb $32
 lda $2b
 sta $2a
 lda $2e
 sta $00
.apply
 jsr State
 sec
 rts
.auto
 stz $2a
 bra .apply
.back
 clc
 rts
.left
 lda #$06
 bra .browse
.right
 lda #$07
.browse
 sta $24
 rep #$20
 lda $2b
 and #$00ff
 asl
 asl
 asl
 asl
 sta $5c
 lda $24
 and #$00ff
 ora $5c
 tax
 sep #$20
 lda.l $7db500,x
 sta $2b
 jmp .draw
; Show the currently learned tech only while the creature casts it.
Tech22:
 lda $2a
 beq .plain
 lda $5a
 cmp #$02
 bne +
 lda $17
 clc
 adc #$04
 sta $17
+
 jsr Sync
 ldx #$03de
 jmp Warning21_write
.plain
 rts
Template22:
 pha
 lda $1a
 beq .orig
 lda $2a
 beq .orig
 pla
 and #$fc
 rts
.orig
 pla
 rts
assert pc() <= $E43000

