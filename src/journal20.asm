org $C2AA86
 assert read3($C2AA86) == $ffffa2
 jml QuestList
 nop #2

org $C27DE4
QuestList:
 ldx #$ffff
 stx.w $0f00
 lda.l $004219
 bit #$20
 bne .hold
 jml $c2aa8c
.hold
 lda #$ff
 sta.w $0d77
 stz.w $020c
 ldx #$4e84
 stx.w $0dc5
 ldx #$6840
 stx.w $0dcc
 ldx #$37d0
 stx.w $020d
 lda #$cc
 sta.w $020f
 lda #$01
 sta.w $0dc9
 ldx #$0080
 stx.w $0dd0
 jsr $fa49
 jsr $821e
 rep #$10
 sep #$20
 lda.l $7f0000
 cmp #$d4
 bcc .unknown
 lda.l $7f003d
 cmp #$09
 bcc .woods
 cmp #$0f
 bcs .unknown
 lda.l $7f003e
 cmp #$2b
 bcc .page
.unknown
 lda #$34
 bra .page
.woods
 clc
 adc #$2b
.page
 rep #$20
 and #$00ff
 xba
 tax
 ldy #$2f4a
.row
 sep #$20
 lda #$18
 sta $00
 rep #$20
.column
 lda.l $7d8000,x
 and #$00ff
 sta.w $0000,y
 inx
 iny
 iny
 sep #$20
 dec $00
 rep #$20
 bne .column
 tya
 clc
 adc #$0050
 tay
 cpy #$344a
 bcc .row
 sep #$20
 ldx #$0013
 ldy #$0026
-
 lda.l QuestHeader,x
 sta.w $2ece,y
 dey
 dey
 dex
 bpl -
 ldx #$fbe3
 jsr $8385
.wait
 jsr $821e
 lda.l $004219
 bit #$20
 bne .wait
 ldx #$0013
 ldy #$0026
-
 lda.l NormalHeader,x
 sta.w $2ece,y
 dey
 dey
 dex
 bpl -
 rep #$20
 ldx #$2f4a
.clear
 ldy #$0018
-
 stz.w $0000,x
 inx
 inx
 dey
 bne -
 txa
 clc
 adc #$0050
 tax
 cpx #$344a
 bcc .clear
 sep #$20
 jsr $ae43
 jsr $ad2e
 ldx #$fbe3
 jmp $8385
QuestHeader:
 db $ef,$ef,$ef,$ef,$ab,$c8,$cc,$cd,$ef,$b2,$ba,$c7,$bc,$cd,$ce,$c6,$ef,$ef,$ef,$ef
NormalHeader:
 db $b4,$cc,$be,$e0,$ac,$c8,$cf,$be,$ff,$ff,$ff,$ff,$ae,$cb,$c0,$ba,$c7,$c2,$d3,$be
assert pc() <= $c28000

org $e4e900
MaterialQuantity:
 cpx #$00db
 bcc +
 cpx #$00e3
 bcs +
 jmp BagQuantity
+
 cpx #$00e5
 bne +
 ldx #$010c
+
 cpx #$0100
 bcc .notquest
 cpx #$010d
 bcs .notquest
 txy
 ldx $68
 lda.l $300640,x
 cmp #$09
 bcc .zero
 cmp #$0f
 bcs .zero
 lda.l $300641,x
 cmp #$2b
 bcs .zero
 rep #$20
 and #$00ff
 asl
 tax
 lda.l QuestMasks,x
.loop
 cpy #$0100
 beq .bit
 lsr
 dey
 bra .loop
.bit
 and #$0001
 sep #$20
 ora #$30
 sec
 rts
.zero
 lda #$30
 sec
 rts
.notquest
 clc
 rts
QuestMasks:
 incbin "masks20.bin"
assert pc() <= $e4e9c0

