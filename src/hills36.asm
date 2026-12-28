 ; Select graphics and bounds only. The local event id stays 0090.
org $C0095B
assert read4($C0095B) == $20E2FE85
jsl MapRecord
org $C056D8
assert read4($C056D8) == $F60008BF
jsl LocalEvent
org $C5FD00
MapRecord:
 sta $FE
 cmp #$1AE8
 beq +
 sep #$20
 rtl
+
 lda.l $7F003F
 and #$00FF
 cmp #$0007
 bcc .normal
 cmp #$0030
 bcs .normal
 cmp #$0029
 bne .checkTower
 lda.l $7F003E
 and #$00ff
 cmp #$0024
 bne .mountStory
 lda #$206c
 bra .set
.mountStory
 lda #$0029
 bra .regular
.checkTower
 cmp #$002c
 bne .regular
 lda.l $7F003E
 and #$00ff
 cmp #$0024
 bne .towerStory
 lda #$1dd0
 bra .set
.towerStory
 lda #$002c
.regular
 cmp #$0020
 bcc +
 asl
 phx
 tax
 lda.l $E4B440,x
 plx
 bra .set
+
 asl
 phx
 tax
 lda.l $E4CC60,x
 plx
 bra .set
.normal
 cmp #$0002
 bne .cave
 lda #$0834  ; $96 * 14, summit
 bra .set
.cave
 cmp #$0004
 bne .tower
 lda #$0762
 bra .set
.tower
 cmp #$0005
 bne .shrine
 lda #$093E
 bra .set
.shrine
 cmp #$0006
 bne .inside
 lda #$1076
 bra .set
.inside
 cmp #$0003
 bne .done
 lda #$0842  ; $97 * 14, shrine
.set
 sta $FE
.done
 sep #$20
 rtl
LocalEvent:
 lda.l $7E0100
 cmp #$01EC
 bne .base
 lda #$0090
 rtl
.base
 lda.l $F60008,x
 rtl
assert pc() < $C5FE00


; Champion Badge uses the same rounded MP discount as Silver Stud.
org $C1CBF6
assert read4($C1CBF6) == $04D0A2C9
jsl Medal
rts
org $C5FE00
Medal:
 cmp #$F3
 beq .half
.standard
 cmp #$A2
 beq .half
 cmp #$A3
 bne .done
 tya
 lsr
 adc #$00
 bra .round
.half
 tya
.round
 lsr
 adc #$00
 tay
.done
 rtl
assert pc() < $C5FF00

; Allow the previously blank armor id in the equipment menu and when unequipping.
org $C29999
assert read2($C29999) == $0CF0
nop #2
org $C2879C
assert read2($C2879C) == $34F0
nop #2
