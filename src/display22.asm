; Extended pointer tables in the upper half of bank 7D, after the journal.
org $DCF100
ClassIndex22:
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 tax
 sep #$20
 rts
Variant22:
 ; A = form number. Neutral forms keep their trainer's affinity.
 jsr ClassIndex22
 lda.l $7db502,x
 cmp #$04
 bne +
 lda $00
 bra ++
+
 lda #$00
++
 clc
 adc.l $7db508,x
 rep #$20
 and #$00ff
 asl
 tax
 lda.l $7dba00,x
 sta $4c
 sep #$20
 rts
ClassPage22:
 lda $2b
 jsr Variant22
 rep #$20
 lda $4c
 clc
 adc #$0006
 sta $4c
 sep #$20
 rts
Hero22:
 lda $19
 cmp #$14
 bne +
 lda $2b
 bra .manual
+
 lda $2a
 bne .manual
 lda $08
 clc
 adc #$b0
 ldy #$6000
 jml Actor09
.manual
 rep #$20
 and #$00ff
 asl
 sta $4c
 asl
 clc
 adc $4c
 adc #$bc00
 sta $4c
 sep #$20
 jsr Chunk09
 ldx #$6000
 stx $2116
 ldx #$1000
 jsr ToVram09
 lda #$80
 sta $2121
 ldx #$0020
 jsr Colors09
 lda $1a
 bne .pair
 lda $19
 cmp #$88
 bcc .done
 cmp #$ac
 bcc .win
 cmp #$dc
 bcc .done
 cmp #$f0
 bcs .done
.win
 jsr Chunk09
 ldx #$0810
 stx $2116
 ldx #$03c0
 jsr ToVram09
 ldx #$0a10
 stx $2116
 ldx #$03c0
 jsr ToVram09
.done
 rtl
.pair
 lda $2a
 rep #$20
 and #$00ff
 sta $4c
 asl
 asl
 asl
 clc
 adc $4c
 adc #$27a6
 sta $4c
 sep #$20
 jsr Chunk09
 lda $19
 cmp #$60
 bcc .home
 cmp #$84
 bcs .home
 ldx #$8740
 stx $4302
 ldx #$0810
 stx $2116
 ldx #$01c0
 jsr ToVram09
 lda $2a
 jsr Variant22
 ldx $4c
 inx
 inx
 inx
 stx $4c
 jsr Chunk09
 ldx #$3de0
 stx $2116
 ldx #$03c0
 jsr ToVram09
 rtl
.home
 ldx #$83c0
 stx $4302
 ldx #$0810
 stx $2116
 ldx #$01c0
 jsr ToVram09
 ldx #$0a10
 stx $2116
 ldx #$01c0
 jsr ToVram09
 lda $2a
 jsr Variant22
 jsr Chunk09
 ldx #$2810
 stx $2116
 ldx #$03c0
 jsr ToVram09
 ldx #$2a10
 stx $2116
 ldx #$03c0
 jsr ToVram09
 rtl
assert pc() < $DCF500
