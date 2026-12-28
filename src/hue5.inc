; Isolate the red shell from the original Lavos battle.
org $C07086
assert read4($C07086) == $F60003BF
jsl EclipsePalette
org $FF3F00
EclipsePalette:
 lda.l $7E0100
 cmp #$EC
 bne .stock
 lda.l $7E0101
 cmp #$01
 bne .stock
 lda.l $7F003F
 cmp #$1A
 bne .stock
 lda #$59
 rtl
.stock
 lda.l $F60003,x
 rtl
assert pc() <= $FF3FB0

