; Native BB/C1 event handlers reach these writes once, when a textbox closes.
org $C035A9
assert read4($C035A9) == $7F0A009F
jsl CinemaClose
org $C035F0
assert read4($C035F0) == $7F0A009F
jsl CinemaClose
org $FF2A80
CinemaClose:
 sta.l $7F0A00,x
 php
 pha
 phx
 phy
 rep #$20
 lda.l $7e0100
 ldx #$0000
.loop
 cmp.l DialogKeys,x
 beq .map
.next
 inx
 inx
 inx
 inx
 cpx #$0018
 bcc .loop
 bra .exit
.map
 sep #$20
 lda.l $7e012a
 cmp.l DialogKeys+2,x
 beq .matched
 rep #$20
 lda.l $7e0100
 bra .next
.matched
 cpx #$0014
 bne .start
 ; Ayla's second response is the fallback if Marle was absent.
 lda.l $7e2980
 cmp #$01
 beq .exit
 lda.l $7e2981
 cmp #$01
 beq .exit
 lda.l $7e2982
 cmp #$01
 beq .exit
.start
 lda.l DialogKeys+3,x
 jsr MoviePause
.exit
 sep #$20
 ply
 plx
 pla
 plp
 rtl
DialogKeys:
 db $e2,$00,$21,1,$11,$01,$03,2,$a3,$00,$c6,3,$ac,$00,$55,4
 db $a7,$01,$c3,7,$11,$01,$04,2
MoviePause:
 pha
 phb
 phd
 pea $0000
 pld
 lda #$00
 pha
 plb
 jsl CheckFilm
 bcc .none
 ; Game slots are in bank 30. Scratch banks must not mirror that bank.
 lda.l $306000
 eor #$ff
 sta.l $386000
 cmp.l $306000
 bne .separate
 eor #$ff
 sta.l $306000
.none
 pld
 plb
 pla
 rts
.separate
 sei
 stz $4200
 stz $420c
 lda #$80
 sta $2100
 sta $2115
 rep #$20
 lda $0a
 pha
 lda $0c
 pha
 lda $0e
 pha
 sep #$20
 ldx #$0000
.save
 lda $4300,x
 pha
 inx
 cpx #$000b
 bcc .save
 ; Back up VRAM and CGRAM while the field simulation is stopped.
 ldx #$0000
 stx $2116
 lda $2139
 lda $213a
 ldx #$3981
 stx $4300
 jsr VideoBanks
 stz $2121
 ldx #$3b80
 stx $4300
 jsr Colors
 lda $15,s
 jsl PlayInline
 lda #$80
 sta $2115
 ldx #$0000
 stx $2116
 ldx #$1801
 stx $4300
 jsr VideoBanks
 stz $2121
 ldx #$2200
 stx $4300
 jsr Colors
 ; Do not leave field graphics in the persistent save image.
 rep #$20
 lda #$0000
 ldx #$1ffe
-
 sta.l $316000,x
 sta.l $326000,x
 sta.l $336000,x
 sta.l $346000,x
 sta.l $356000,x
 sta.l $366000,x
 sta.l $376000,x
 sta.l $386000,x
 dex
 dex
 bpl -
 ldx #$01fe
-
 sta.l $396000,x
 dex
 dex
 bpl -
 sep #$20
 ldx #$000a
.restore
 pla
 sta $4300,x
 dex
 bpl .restore
 lda #$09
 sta $2105
 lda #$11
 sta $210b
 lda $1d7d
 ora $1d84
 sta $2107
 lda $1d87
 sta $210d
 lda $1d88
 sta $210d
 lda $1d89
 sta $210e
 lda $1d8a
 sta $210e
 lda $0bd7
 sta $212c
 lda $0bd8
 sta $212d
 lda $0bdf
 sta $2131
 lda #$02
 sta $2130
 lda #$d3
 sta $4209
 stz $420a
 rep #$20
 pla
 sta $0e
 pla
 sta $0c
 pla
 sta $0a
 sep #$20
-
 bit $4212
 bmi -
 lda $4210
 lda $4211
 lda #$81
 sta $4200
 pld
 plb
 pla
 rts
VideoBanks:
 ldy #$0031
.next
 tya
 sta $4304
 ldx #$6000
 stx $4302
 ldx #$2000
 stx $4305
 lda #$01
 sta $420b
 iny
 cpy #$0039
 bcc .next
 rts
Colors:
 lda #$39
 sta $4304
 ldx #$6000
 stx $4302
 ldx #$0200
 stx $4305
 lda #$01
 sta $420b
 rts
WorldFilm:
 cpx #$01f3
 bne +
 php
 jsl Field
 plp
 ldx $0100
+
 jml $c20000
assert pc() < $FF2F60
org $C0006E
assert read4($C0006E) == $C200005C
jml WorldFilm

