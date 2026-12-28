; The DS rooms use their own list of graphics packs and their own table of how map pieces are built (chips.py), one per room.
; $FE = offset of the room's record ($C000 up: a DS room). Record byte 7 = the DS's tile set; byte 1 = the original set it comes
; from, which decides the animated tiles.
org $C00983
assert read4($C00983) == $D885F6A9
 jsl PackList
macro pack(site,n,name)
 org <site>
 assert read4(<site>) == $F62200BF+(<n><<8)
 jsl <name>
endmacro
%pack($C06D42,$20,PackPointer)
%pack($C06D51,$22,PackBank)
%pack($C06DE8,$20,PackPointer)    ; the third layer's pack
%pack($C06DF7,$22,PackBank)
org $C009F4
assert read4($C009F4) == $F62100BF
 jsl ChipPointer
org $C00A03
assert read4($C00A03) == $F62102BF
 jsl ChipBank

org $C00A2F
assert read4($C00A2F) == $F621C0BF
 jsl ThirdPointer
org $C00A3E
assert read4($C00A3E) == $F621C2BF
 jsl ThirdBank

org !sets
assert !sets&$FF == 0          ; the engine steps through a list with INC on the low byte: no list may cross a page
DsLists:
 incbin "ds_lists.bin"
PackList:                      ; A8 X16: $D6 = list address so far
 ldx $FE
 cpx #$C000
 bcs +
 lda #$F6
 sta $D8
 rtl
+
 rep #$20
 lda.l DsRecords+7-$C000,x
 and #$00FF
 asl #3
 clc
 adc.w #DsLists
 sta $D6
 sep #$20
 lda.b #DsLists>>16
 sta $D8
 rtl
PackPointer:                   ; A16, X = pack * 3
 cpx #$027F
 bcs +
 lda.l $F62220,x
 rtl
+
 lda.l DsPacks-$027F,x
 rtl
PackBank:                      ; A8
 cpx #$027F
 bcs +
 lda.l $F62222,x
 rtl
+
 lda.l DsPacks+2-$027F,x
 rtl
ChipPointer:                   ; A16, X = set * 3
 ldy $FE
 cpy #$C000
 bcs +
 lda.l $F62100,x
 rtl
+
 lda.l !room
 and #$00FF
 sta $D9
 asl a
 adc $D9
 tax
 lda.l DsChips,x
 rtl
ChipBank:                      ; A8, X as ChipPointer left it
 ldy $FE
 cpy #$C000
 bcs +
 lda.l $F62102,x
 rtl
+
 lda.l DsChips+2,x
 rtl
ThirdPointer:                  ; A16, X = third-layer set * 3
 ldy $FE
 cpy #$C000
 bcs +
.old
 lda.l $F621C0,x
 rtl
+
 phx
 lda.l !room
 and #$00FF
 sta $D9
 asl a
 adc $D9
 tax
 lda.l DsThirds+2,x
 and #$00FF
 beq .none                     ; no table of its own: the original set's
 lda.l DsThirds,x
 ply
 rtl
.none
 plx
 bra .old
ThirdBank:                     ; A8, X as ThirdPointer left it
 ldy $FE
 cpy #$C000
 bcc .old
 rep #$20
 phx
 lda.l !room
 and #$00FF
 sta $D9
 asl a
 adc $D9
 tax
 sep #$20
 lda.l DsThirds+2,x
 plx
 cmp #$00
 beq .old
 rtl
.old
 lda.l $F621C2,x
 rtl
DsThirds:
 incbin "ds_thirds.bin"
DsPacks:
 incbin "ds_packs.bin"
DsChips:
 incbin "ds_chips.bin"
print "tile sets end ",pc
assert pc() <= !setsend
