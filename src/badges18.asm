; $F2 Valor Crest and $F3 Champion's Badge. Cache the additional two
; item names outside the table that borders Crono's technique data.
org $c299a3
 assert read2($c299a3) == $f2c9
 cmp #$f9
org $c28995
 cpy #$f9
org $c2adf6
 ldy #$00f9
org $c2def4
 cmp #$f9
org $c2b091
 jsl BadgeType
org $c2f317
 jsl BadgeDesc
 nop #2
org $c25bb8
 jsl BadgeName
org $c109ce
 jsl BadgeBattleName

org $e4b000
BadgeType:
 cpx #$01e4
 bcc +
 cpx #$01f2
 bcs +
 cpx #$01e8
 bcc .accessory
 lda #$b513
 rtl
.accessory
 lda #$b509
 rtl
+
 lda.l $ffb310,x
 rtl
BadgeDesc:
 ldx #$2eb1
 cmp #$f2
 bcc +
 cmp #$f9
 bcs +
 ldx #$fc94
+
 stx.w $020d
 rtl
BadgeName:
 clc
 adc #$0b5f
 cmp #$15c5
 bcc +
 cmp #$1612
 bcs +
 clc
 adc #$e7ac
+
 rtl
BadgeBattleName:
 ; A is 11*ID - 1, carry from the subtraction selects the first letter.
 adc #$0b5e
 cmp #$15c5
 bcc +
 cmp #$1612
 bcs +
 clc
 adc #$e7ac
+
 tax
 rtl

BadgeCache:
 ; Called after the original item cache was populated. DB=7E, A8 X16.
 ; CC:FD70 starts the relocated seven-name block.
 ldx #$fd70
 ldy #$01e4
-
 rep #$20
 txa
 sta.w $7d00,y
 clc
 adc #$000b
 tax
 sep #$20
 iny
 iny
 cpy #$01f2
 bcc -
 lda #$04
 sta.w $77f2
 sta.w $77f3
 ldx #$0002
 stx.w $79e4
 stx.w $79e6
 ; Earlier builds gave abilities to existing items at these hand-ins.
 ; Supply the unlocked, unsellable rewards only when absent from both
 ; the bag and every equipment slot. A full bag defers the grant.
 lda.l $7f0000
 cmp #$d4
 bcc .done
 lda.l $7f003d
 cmp #$09
 bcc .done
 cmp #$0f
 bcs .done
 lda.l $7f003e
 cmp #$26
 beq .champ
 cmp #$25
 bcs .done
 cmp #$19
 bcc .done
.champ
 lda #$f3
 jsr EnsureBadge
 lda.l $7f003e
 cmp #$23
 bcc .done
 cmp #$25
 bcs .done
 lda #$f2
 jsr EnsureBadge
.done
 rtl
EnsureBadge:
 ldx #$0000
-
 cmp.w $262a,x
 beq .out
 pha
 rep #$20
 txa
 clc
 adc #$0050
 tax
 sep #$20
 pla
 cpx #$0230
 bcc -
 ldx #$0000
-
 cmp.w $2400,x
 beq .out
 inx
 cpx #$0100
 bcc -
 ldx #$0000
-
 pha
 lda.w $2400,x
 beq .insert
 pla
 inx
 cpx #$0100
 bcc -
.out
 rts
.insert
 pla
 sta.w $2400,x
 lda #$01
 sta.w $2500,x
 rts
assert pc() < $e4b500

