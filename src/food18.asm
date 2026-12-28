; Extend lookups without moving the start of any stock weapon, tech or name table.
org $c298e8
 cmp #$00f9
org $ffcf16
 dw $ff30

; Both producers of the battle item list use the new usability flags.
org $fdafee
 lda.l $ccff30,x
org $fdb00a
 lda.l $ccff30,x
org $fdb6e2
 lda.l $ccff30,x
org $fdb6fe
 lda.l $ccff30,x

org $fdafff
 lda.l $e4b400,x
org $fdb6f3
 lda.l $e4b400,x
org $c1c264
 lda.l $e4b400,x
org $c2b0b7
 lda.l $e4b400,x
org $c1bf4f
 adc #$b300
org $c1bf59
 lda.l $e40000,x
org $c1d1e2
 lda.l $e4b303,x
org $c1d1ea
 lda.l $e4b302,x
org $c1d1f2
 lda.l $e4b301,x
org $c1d203
 lda.l $e4b303,x
org $c1d214
 lda.l $e4b301,x
org $c1d21a
 lda.l $e4b302,x

; Use existing SNES animation records, keeping the real ID for targeting,
; decrementing the item and computing the actual recovery amount.
org $c1475b
 jsl FoodAnimation
org $e4b200
FoodAnimation:
 lda.w $ae93
 cmp #$f4
 bcc .done
 cmp #$f9
 bcs .done
 phx
 sec
 sbc #$f4
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l FoodModels,x
 plx
.done
 sec
 rtl
FoodModels:
 db $be,$c6,$c0,$be,$c1
assert pc() < $e4b300

