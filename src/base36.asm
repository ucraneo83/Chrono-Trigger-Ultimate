incsrc "mod35.asm"
org $C1EA87
assert read4($C1EA87) == $CC8D20A5
jsl ModAttack
nop
org $C1ED8C
assert read4($C1ED8C) == $855E72BD
jsl Tear
nop
org $C5FA00
Tear:
 lda $5E72,x
 sta $1C
 cpx #$0180
 bcs .done
 lda $5E57,x
 cmp #$F2
 bne .tear
 lda $5E2D,x
 cmp #$05
 bne .done
 lda $1C
 clc
 adc #$19
 sta $1C
 rtl
.tear
 cmp #$94
 bne .done
 lda $1C
 clc
 adc #$14
 sta $1C
.done
 rtl
ModAttack:
 cpx #$0180
 bcs .orig
 lda $5E56,x
 cmp #$1C
 bne .gun
 phy
 ldy #$0309
 sty $AD89
 ply
 bra .orig
.gun
 cmp #$2B
 bne .orig
 lda $5E34,x
-
 cmp #$0A
 bcc +
 sbc #$0A
 bra -
+
 asl
 asl
 phy
 rep #$20
 and #$00FF
 tay
 lda $5E6A,x
 and #$00FF
 sta $AD89
 lda #$0000
 cpy #$0000
 beq .save
-
 clc
 adc $AD89
 dey
 bne -
.save
 sta $AD89
 sep #$20
 ply
.orig
 lda $20
 sta $B2CC
 rtl
assert pc() < $C5FF00


; Item 94 is a reserved accessory slot. Let the inventory keep it.
org $C299A1
assert read2($C299A1) == $04F0
nop #2
org $C287A4
assert read2($C287A4) == $2CF0
nop #2
; Battle data uses SNES monster IDs. Only the separate forest reads the DS records.
macro stat(addr)
 org <addr>
 assert read4(<addr>) == $CC4700BF
 jsl ReadStat
endmacro
%stat($FDB460)
%stat($FDB46B)
%stat($FDB476)
%stat($FDB48E)
%stat($FDB4B0)
%stat($FDB4C5)
org $CCED4A
assert read4($CCED4A) == $94AB8D7B
jsl Name
org $C5FB00
ReadStat:
 lda.l $7E0100
 cmp #$EC
 bne .normal
 lda.l $7E0101
 cmp #$01
 bne .normal
 lda.l $7F003F
 beq .first
 lda.l $DBC100,x
 rtl
.first
 lda.l $DB8000,x
 rtl
.normal
 lda.l $CC4700,x
 rtl
Name:
 lda.l $7E0100
 cmp #$01EC
 bne .normal
 lda.l $7F003F
 and #$00FF
 beq .first
 !j = 0
 while !j < 12
  lda.l $DBD900+!j,x
  sta $94A0+!j
  !j #= !j+2
 endwhile
 bra .normal
.first
 !i = 0
 while !i < 12
  lda.l $DB9800+!i,x
  sta $94A0+!i
  !i #= !i+2
 endwhile
.normal
 tdc
 sta $94AB
 rtl
assert pc() < $C5FC00
org $C25AEA
assert read4($C25AEA) == $8D650069
jsl NamePointer
nop #2
org $C25AF2
assert read4($C25AF2) == $398DCCA9
nop #5
org $C5FBAD
NamePointer:
 pha
 lda.l $7E0100
 cmp #$01EC
 bne .old
 lda.l $7F003F
 and #$00FF
 beq .first
 pla
 clc
 adc #$D900
 bra .alternate
.first
 pla
 clc
 adc #$9800
.alternate
 sta $0237
 sep #$20
 lda #$DB
 bra .save
.old
 pla
 clc
 adc #$6500
 sta $0237
 sep #$20
 lda #$CC
.save
 sta $0239
 rep #$20
 rtl
assert pc() < $C5FC00

incsrc "hills36.asm"
