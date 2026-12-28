; Each guide's save byte contains an itinerary (low nibble) and next
; encounter (high nibble $8..$C), then reverts to the fixed episode ID.
org $C0007D
 jsl Choose19

org $E42C00
Choose19:
 ldx.w $0100
 cpx #$01ec
 bne .stock
 lda.l $7f003f
 cmp #$40
 bcc .stock
 cmp #$43
 beq .advance
 bcs .stock
 and #$03
 sta.l $7f0038
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l $7f0039,x
 cmp #$80
 bcc .fresh
 cmp #$d0
 bcc .room
.fresh
 lda.l $7e01f8
 eor.l $7e0026
 eor.l $7e29ad
 eor.l $7f003c
 eor.l $7f0038
 and #$0f
 ora #$80
 bra .room
.stock
 jml Field
.advance
 lda.l $7f0038
 and #$03
 cmp #$03
 bcs .fallback
 sta.l $7f0038
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l $7f0039,x
 cmp #$80
 bcc .fallback
 cmp #$d0
 bcs .fallback
 clc
 adc #$10
 cmp #$d0
 bcs .main
.room
 sta.l $7f0039,x
 rep #$20
 and #$007f
 tax
 sep #$20
 lda.l $e4b500,x
 jml PickQuiz
.main
 lda.l $e4b4c8,x
 sta.l $7f0039,x
 sta.l $7f003f
 rep #$20
 txa
 asl
 tax
 lda.l $e4b4c0,x
 sta.w $0102
 sep #$20
 jml Field
.fallback
 lda #$07
 sta.l $7f003f
 ldx #$0c07
 stx.w $0102
 jml Field

; Field pad polling, A8 X16. In the hall, sample time spent choosing a
; guide. In the two seals read shoulder-button edges only while armed.
Scan19:
 lda.l $7e0100
 cmp #$ec
 bne .old
 lda.l $7e0101
 cmp #$01
 bne .old
 lda.l $7f003f
 cmp #$07
 bne +
 lda.l $7f003c
 inc
 and #$7f
 sta.l $7f003c
 bra .return
+
 cmp #$25
 beq .seal
 cmp #$26
 beq .seal
.old
 jml OldScan
.seal
 lda.l $7f003c
 beq .return
 cmp #$05
 bcs .return
 lda.l $004218
 and #$30
 beq .release
 lda.l $7f0038
 bmi .return
 ora #$80
 sta.l $7f0038
 phx
 lda.l $7f003c
 dec
 rep #$20
 and #$0003
 tax
 sep #$20
 lda.l Combi19,x
 plx
 ; Use the opposite shoulder button for the second lock.
 pha
 lda.l $7f003f
 cmp #$26
 pla
 bcc +
 eor #$30
+
 eor.l $004218
 and #$30
 bne .miss
 lda.l $7f003c
 inc
 bra .save
.miss
 lda #$01
.save
 sta.l $7f003c
 bra .return
.release
 lda.l $7f0038
 and #$03
 sta.l $7f0038
.return
 lda.w $00f0
 tsb $51
 rtl
Combi19:
 db $20,$10,$10,$20
assert pc() <= $e42d60
org $e4dd00
PickQuiz:
 cmp #$27
 beq .quiz
 cmp #$28
 bne .picked
.quiz
 pha
 lda.l $7e01f8
 eor.l $7e0026
 eor.l $7f003c
 and #$7f
.reduce
 cmp #$23
 bcc .chosen
 sbc #$23
 bra .reduce
.chosen
 sta.l $7f003c
 pla
.picked
 sta.l $7f003f
 jml Field
assert pc() <= $e4de00


