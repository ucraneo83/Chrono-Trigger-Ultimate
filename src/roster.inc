; The palette selector is separate from the animation table. Each DS palette
; contributes the same twelve ink indices used by the SNES sprite engine.
org $C0472B
assert read4($C0472B) == $184216AD
jsl Palette06
nop
nop
nop
org $FF2800
Palette06:
 lda.l $7E0100
 cmp #$01EC
 bne .stock
 lda.l $7F003F
 and #$00FF
 bne .lookup
 lda.l $7F003D
 and #$00FF
 cmp #$0009
 bcs .stock
 cpx #$0488
 bne .lookup
 lda #$1878
 rtl
.lookup
 phx
 lda $6D
 tax
 lda $1101,x
 and #$00FF
 asl
 tax
 lda.l $FF2600,x
 plx
 cmp #$0000
 bne .found
.stock
 lda.w $4216
.found
 rtl
assert pc() < $FF2900

