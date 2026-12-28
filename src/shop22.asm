; One bit per consumable in the spare high nibbles of wins and defense.
; $32 bag, $33 from file, $34..36 G, $37 mode, $38 index, $39 mask
; $3a active effects, $3b action, $3c..3e remaining G, $3f action label
; $50..56 display, $57..59 conversion. No video or audio streaming.
org $E4EA80
LoadGold:
 bcc .field
 inc $33
 ldx $68
 lda.l $3005e0,x
 sta $34
 lda.l $3005e1,x
 sta $35
 lda.l $3005e2,x
 sta $36
 rts
.field
 lda.l $7e2c53
 sta $34
 lda.l $7e2c54
 sta $35
 lda.l $7e2c55
 sta $36
 rts
StoreGold:
 lda $33
 beq .field
 lda $34
 sta $76
 lda $35
 sta $77
 lda $36
 sta $78
 rts
.field
 lda $34
 sta.l $7e2c53
 lda $35
 sta.l $7e2c54
 lda $36
 sta.l $7e2c55
 rts
LoadBag:
 lda.l $7f0030
 lsr
 lsr
 lsr
 lsr
 sta $32
 lda.l $7f0027
 and #$f0
 ora $32
 sta $32
 rts
BagQuantity:
 txa
 sec
 sbc #$db
 jsr I8
 lda.l ItemBits,x
 ldx $68
 pha
 lda.l $300629,x
 and #$e0
 cmp #$a0
 bne .invalid
 pla
 cmp #$10
 bcs .high
 asl
 asl
 asl
 asl
 and.l $300633,x
 bra .test
.high
 and.l $30062a,x
.test
 cmp #$01
 lda #$30
 adc #$00
 sec
 rts
.invalid
 pla
 lda #$30
 sec
 rts
ItemBits:
 db 1,2,4,8,16,32,64,128
Prices16:
 dw 100,200,200,200,200,400,400,500
Elements16:
 db 0,0,1,3,2
Strength16:
 pha
 lda $3a
 bit #$20
 beq .normal
 pla
 clc
 adc #$0a
 bra +
.normal
 pla
+
 bit $3a
 bpl +
 asl
 asl
 pha
 lda #$80
 trb $3a
 pla
+
 rts
Protect16:
 pha
 lda $3a
 bit #$40
 beq .skip
 pla
 sta $18
-
 cmp #$03
 bcc +
 sec
 sbc #$03
 dec $18
 bra -
+
 lda $18
 rts
.skip
 pla
 rts
Supply:
 stz $38
 stz $3b
 lda $37
 beq .draw
 lda $32
 beq .draw
-
 lsr
 bcs .draw
 inc $38
 bra -
.draw
 lda $38
 ora $37
 ora #$f0
 jsr Single
.refresh
 jsr SupplyStatus
 jsr SupplyNumbers
.wait
 jsr Poll
 lda $23
 bpl +
 jmp .back
+
 and #$0f
 beq .action
 bit #$0a
 beq +
 dec $38
 dec $38
+
 inc $38
 lda $38
 and #$07
 sta $38
 bra .draw
.action
 lda $22
 bpl .wait
 lda $3f
 beq .buy
 cmp #$0a
 bne .wait
 lda $39
 trb $32
 jsr State
 inc $3b
 lda $38
 beq .heal
 cmp #$05
 bcc .element
 lda $39
 tsb $3a
 bra .back
.heal
 lda $10
 clc
 adc #$14
 cmp $11
 bcc +
 lda $11
+
 sta $10
 bra .back
.buy
 lda $39
 tsb $32
 ldx $3c
 stx $34
 lda $3e
 sta $36
 jsr State
 bra .refresh
.element
 inc $3b
 jsr I8
 lda.l Elements16,x
 sta $3f
 cmp $00
 bne .base
 lda #$16
 bra +
.base
 lda #$10
+
 sta $17
 lda $03
 asl
 clc
 adc $01
 asl
 clc
 adc $17
 sta $17
 lda #$01
 sta $28
.back
 lda $37
 beq .done
 lda $0a
 clc
 adc #$60
 jsr Pair
 lda $3b
 beq .done
 jsr Jump
.done
 lda $3b
 rts

SupplyStatus:
 lda $38
 jsr I8
 lda.l ItemBits,x
 sta $39
 lda $37
 bne .bag
 lda $39
 and $32
 beq +
 lda #20
 bra .end
+
 lda $38
 asl
 jsr I8
 rep #$20
 lda $34
 sec
 sbc.l Prices16,x
 sta $3c
 sep #$20
 lda $36
 sbc #$00
 sta $3e
 lda #30
 bcc .end
 lda #$00
 bra .end
.bag
 lda $39
 and $32
 beq .empty
 lda $39
 and $3a
 bne .active
 lda $38
 bne .use
 lda $10
 cmp $11
 bne .use
 lda #50
 bra .end
.empty
 lda #40
 bra .end
.active
 lda #60
 bra .end
.use
 lda #10
.end
 sta $3f
 rts
SupplyNumbers:
 ldx $34
 stx $57
 lda $36
 sta $59
 ldx #$0006
 ; Each 24-bit division uses two hardware 16/8 divisions.
.loop
 ldy $58
 sty $4204
 lda #$0a
 sta $4206
 nop #9
 lda $4214
 sta $58
 lda $4215
 sta $59
 lda $57
 sta $4204
 lda $4216
 sta $4205
 lda #$0a
 sta $4206
 nop #9
 lda $4214
 sta $57
 lda $4216
 ora #$80
 sta $50,x
 dex
 bpl .loop
 jsr Sync
 ldx #$7c36
 stx $2116
 ldx #$0000
-
 lda $50,x
 cmp #$80
 bne .out
 cpx #$0006
 beq .out
 lda #$bc
 sta $50,x
 inx
 bra -
.out
 ldx #$0000
-
 lda $50,x
 jsr SupplyGlyph
 inx
 cpx #$0007
 bcc -
 ldx #$7e99
 stx $2116
 lda $39
 and $32
 cmp #$01
 lda #$80
 adc #$00
 jsr SupplyGlyph
 ldx #$7f42
 stx $2116
 lda $3f
 jsr I8
 ldy #$000a
-
 lda.l SupplyLabels,x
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
 rts
SupplyGlyph:
 sta $2118
 lda #$0f
 sta $2119
 rts
SupplyLabels:
 db "  A BUY   ","  A USE   ","   FULL   ","  LOW G   "
 db "  EMPTY   "," HP FULL  ","  ACTIVE  "
; In the HP row of the left window, display active Hawk, Shield and Feral effects.
BuffIcons16:
 ldx #$7ccb
 stx $2116
 ldx #$0000
-
 lda.l ItemBits+5,x
 and $3a
 beq .off
 lda.l BuffLetters,x
 bra .show
.off
 lda #$bc
.show
 jsr SupplyGlyph
 inx
 cpx #$0003
 bcc -
 rts
BuffLetters:
 db $a9,$b4,$a7

; Recolor just OBJ palette 2, reserved for sparks. The actor palettes stay intact.
CastColor16:
 lda $28
 bne +
 lda #$00
 bra ++
+
 lda $3f
++
 asl
 sta $24
 asl
 clc
 adc $24
 jsr I8
 phx
 jsr Sync
 plx
 lda #$a1
 sta $2121
 ldy #$0006
-
 lda.l CastPal16,x
 sta $2122
 inx
 dey
 bne -
 rts
CastPal16:
 dw $0d5e,$135f,$7fff
 dw $7da3,$7f88,$7ffd
 dw $02ff,$43ff,$7fff
 dw $7490,$7d9e,$7f7f
assert pc() <= $E4EFF0

