; Unpacker for the Extras' pictures (packer: zpack.cjs, reader for the build: zpack.py). Bit stream after ZX0 by Einar Saukas.
; In: A8 X16, D=0, source at [$40],y inside one bank. Out: $7F8000 up. Uses $40-$47; $46/$47 are given back.
exhirom
!dict = $0000                  ; dictionary for page layouts, bank $42 (extend36.py)
org $419B00
 jmp Block                     ; $419B00: any block
 jmp Page                      ; $419B03: page layout: colours, then the low and the high bytes of the tile map
Block:
 phb
 lda #$7f
 pha
 plb
 ldx #$8000
 jsr Unpack
 plb
 rtl
Page:
 phb
 phy
 rep #$20
 lda #$08ff
 ldx #!dict
 ldy #$8000
 db $54,$7f,$42                ; mvn: $42:0000 -> $7F:8000
 sep #$20                      ; the bank register is $7F now
 ply
 ldx #$8900                    ; behind the dictionary: copies may reach back into it
 jsr Unpack
 rep #$20
 lda #$00ff
 ldx #$8900
 ldy #$8000
 db $54,$7f,$7f
 sep #$20
 ldx #$0000
 txy
-
 lda.w $8a00,x
 sta.w $8100,y
 iny
 lda.w $8e00,x
 sta.w $8100,y
 iny
 inx
 cpx #$0400
 bne -
 plb
 rtl

macro bit()                    ; next bit in carry
 asl $43
 bne ?ok
 jsr Refill
?ok:
endmacro
Refill:
 pha
 lda [$40],y
 iny
 sec
 rol a
 sta $43
 pla
 rts
Gamma:                         ; number in $46
 stz $47
 lda #$01
.next
 %bit()
 bcs .done
.in
 %bit()
 rol a
 rol $47
 bra .next
.done
 sta $46
 rts
Unpack:
 rep #$20
 lda $46
 pha
 lda #$0001
 sta $44                       ; last distance
 sep #$20
 lda #$80
 sta $43
.literals
 jsr Gamma
 rep #$20
 lsr $46
 bcc .even
 sep #$20
 lda [$40],y
 iny
 sta.w $0000,x
 inx
 rep #$20
.even
 lda $46
 beq .copied
-
 lda [$40],y
 iny
 iny
 sta.w $0000,x
 inx
 inx
 dec $46
 bne -
.copied
 sep #$20
 %bit()
 bcs .new
 jsr Gamma                     ; the last distance again
 rep #$20
 lda $46
 dec a
 bra .copy
.new
 jsr Gamma                     ; upper part of the distance + 1; 256 ends the block
 lda $47
 bne .end
 lda $46
 xba
 lda #$00
 rep #$20
 lsr a
 sta $44
 sep #$20
 lda [$40],y
 iny
 lsr a                         ; first bit of the length in carry
 php
 sta $46
 stz $47
 rep #$20
 lda $44
 sec
 sbc $46
 sta $44
 sep #$20
 plp
 stz $47
 lda #$01
 bcs .one
 jsr Gamma_in
 bra .length
.one
 sta $46
.length
 rep #$20
 lda $46                       ; length - 1, as mvn wants it
.copy
 phy
 pha
 txy
 txa
 sec
 sbc $44
 tax
 pla
 db $54,$7f,$7f
 tyx
 ply
 sep #$20
 %bit()
 bcs .new
 brl .literals
.end
 rep #$20
 pla
 sta $46
 sep #$20
 rts
print "unpacker ends ",pc
assert pc() <= $41A000
