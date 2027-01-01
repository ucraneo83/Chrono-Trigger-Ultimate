hirom
; Chrono Trigger USA, unheadered, NTSC. This bank is assembled before the ExHiROM extension.
org $C0FF03
assert read4($C0FF03) == $FDC0005C
jml Boot
org $C0007D
assert read4($C0007D) == $00A920C2
jsl Field
nop

org $C5F370
Boot:
 sei
 rep #$10
 sep #$20
 ldx #$06FF
 txs
 rep #$20
 lda #$0000
 tcd
 sep #$20
 sta.l $7fffc0
 jsr Setup
 jsr Detect
 bcc .normal
 ; Reject an empty MSU image before the opening.
 stz $2000
 stz $2001
 lda #$FF
 sta $2002
 lda #$10
 sta $2003
 jsr Ready
 lda $2001
 cmp #$43
 bne .normal
 lda $2001
 cmp #$54
 bne .normal
 lda $2001
 cmp #$4D
 bne .normal
 lda #$00
 jsr Film
.normal
 jsr Blank
 jsr ResetStream
 jml $FDC000

; Re-enter via the native save selection screen, retaining its cursor.
MenuReturn:
 sep #$20
 lda #$00
 jsr Song
 jsr Blank
 jsr ResetStream
 lda $60
 ora #$a0
 sta.l $7fffc0
 jml $FDC000

MenuEnter:
 sei
 sep #$20
 lda #$00
 pha
 plb
 jsr Blank
 rep #$30
 ldx #$06ff
 txs
 lda #$0000
 tcd
 stz $00
 stz $02
 stz $10
 stz $12
 stz $14
 stz $16
 stz $18
 stz $1a
 stz $1c
 lda $54
 and #$00ff
 sta $60
 lda $f0
 and #$0040
 sta $62
 sep #$20
 lda #$00
 jsr Volume
 jsr Setup
 jsr MenuSong
 jsl SlotSelect
 lda $14
 beq MenuReturn
 jmp Browse

Detect:
 lda.l $002002
 cmp #$53
 bne .no
 lda.l $002003
 cmp #$2D
 bne .no
 lda.l $002007
 cmp #$31
 bne .no
 sec
 rts
.no
 clc
 rts

; $00 = section x2. $02 = index. $04 = previous controller.
Browse:
 ldx $00
 rep #$20
 ldy $1c
 beq +
 lda #$180e
 jmp .screen
+
 cpx #$0000
 bne .section
 lda #$0008
 sta $06
 lda #$1805
 bra .draw
.section
 lda.l Pages+2,x
 sec
 sbc.l Pages,x
 cpx #$000a
 bne +
 lda #$010c
+
 sta $06
 lda.l Pages,x
 ldy $12
 beq +
 lda #$161A
+
.draw
 clc
 adc $02
.screen
 tay
 sep #$20
 jsr Blank
 jsl NativePage
 jsl ItemQuantity
 jsr Vblank
 lda #$0F
 sta $2100
 rep #$20
 lda $4218
 sta $04
 sep #$20
.loop
 jsr Vblank
 jsr ReadPad
 beq .loop
 ldx $1c
 beq +
 stz $1c
 sep #$20
 jmp Browse
+
 bit #$1080
 beq +
 jmp .choose
+
 bit #$8000
 bne .back
 bit #$4040
 beq +
 ldx $06
 cpx #$0064
 bcc .ignore
 ldy #$0064
 bra .move
+
 bit #$0030
 bne .jump
 bit #$0F00
 beq .ignore
 ldy #$0001
 bra .move
.jump
 ldy #$000A
 ldx $00
 bne .move
.ignore
 sep #$20
 bra .loop
.move
 bit #$4A20
 bne .minus
 tya
 clc
 adc $02
 cmp $06
 bcc .set
 sbc $06
 bra .set
.minus
 sty $08
 lda $02
 sec
 sbc $08
 bcs .set
 adc $06
.set
 sta $02
 sep #$20
 jmp Browse
.back
 lda $12
 beq +
 stz $12
 sep #$20
 jmp Browse
+
 lda $00
 bne .sectionback
 jmp MenuReturn
.sectionback
 cmp #$0012
 bne +
 lda #$000e
 sta $00
 lda $1a
 sta $02
 bra .redraw
+
 cmp #$0010
 bne +
 sep #$20
 jsr MenuSong
 rep #$20
+
 lda $16
 sta $02
 stz $00
.redraw
 sep #$20
 jmp Browse
.choose
 lda $00
 beq .home
 cmp #$000e
 bne +
 lda $02
 sta $1a
 lda #$0012
 sta $00
 stz $02
 bra .redraw
+
 cmp #$0008
 bne +
 jsr Detail
 sep #$20
 jmp Browse
+
 cmp #$0010
 bne +
 sep #$20
 ldx $02
 lda.l Songs,x
 jsr Song
 jmp Browse
+
 cmp #$0002
 beq +
 sep #$20
 jmp .loop
+
 sep #$20
 jsr Detect
 bcs +
 inc $1c
 jmp Browse
+
 lda #$00                          ; the film has its own sound
 jsr Volume
 lda $02
 jsr Film
 jsr MenuSong
 jmp Browse
.home
 ldx $02
 stx $16
 lda.l ExtraSections,x
 and #$00ff
 sta $00
 stz $02
 jmp .redraw
MenuSong:                          ; one of the DS's three new pieces by chance, as in its Extras (overlay 9, 2123E50); it does not count as heard there
 sep #$30
 lda $2137
 lda $213C
 xba
 lda $213C
 xba
-
 cmp #$03
 bcc +
 sbc #$03
 bra -
+
 adc #$53
 rep #$10
 jsr SongSetup
 jsl $C70140                       ; past the hook that marks songs
 rts
Song:
 jsr SongSetup
 jsl $C70004
 rts
SongSetup:
 pha
 lda $10
 bne +
 ldx #$01FF
-
 stz $1E00,x
 dex
 bpl -
 jsl $C70000
 inc $10
+
 pla
 sta $1E01
 lda #$10
 sta $1E00
 rts

ReadPad:
 rep #$20
 lda $4218
 tay
 eor $04
 and $4218
 sty $04
 cmp #$0000
 bne .new
 sep #$20
 lda #$00
.new
 rts

Blank:
 lda #$80
 sta $2100
 stz $4200
 stz $420C
 rts
Setup:
 jsr Blank
 stz $2106
 stz $212D
 stz $212E
 stz $212F
 stz $2130
 stz $2131
 stz $2133
 lda #$80
 sta $2115
 lda #$03
 sta $2105
 lda #$7C
 sta $2107
 lda #$01
 sta $212C
 stz $2007
 rts

PageMap:
 lda #$01
 sta $4200
 stz $210B
 stz $210D
 stz $210D
 lda #$FF
 sta $210E
 sta $210E
 ldx #$7C00
 stx $2116
 ldx #$0000
-
 stx $2118
 inx
 cpx #$0400
 bne -
 rts
Vblank:
 bit $4212
 bmi Vblank
-
 bit $4212
 bpl -
 ldx #$0040
-
 dex
 bne -
-
 lda $4212
 lsr
 bcs -
 rts
Ready:
 lda $2000
 bmi Ready
 rts
Tiles:
 lda #$09
 sta $4300
 lda #$18
 bra Source
Pal:
 stz $2121
 lda #$08
 sta $4300
 ldx #$0200
 lda #$22
Source:
 sta $4301
 stx $4305
 ldx #$2001
 stx $4302
 stz $4304
 lda #$01
 sta $420B
 rts

; Mode 3. 464 tiles per buffer, 4 DMA bursts per movie frame.
Film:
 sta $0C
 lda #$01
 sta $212c
 lda #$03
 sta $2105
 jsr Blank
 stz $2007
 lda $0C
 rep #$20
 and #$00FF
 asl
 asl
 asl
 tax
 lda.l Videos,x
 sta $2000
 lda.l Videos+2,x
 sta $2002
 lda.l Videos+4,x
 sta $0E
 lda.l Videos+6,x
 sta $2004
 sep #$20
 jsr Ready
-
 lda $2000
 bit #$40
 bne -
 lda #$FF
 sta $2006
 lda #$F4
 sta $210D
 stz $210D
 lda #$CF
 sta $210E
 stz $210E
 ldx #$7C00
 stx $2116
 ldx #$0000
.row
 ldy #$001D
-
 stx $2118
 inx
 dey
 bne -
 ldy #$01D0
 sty $2118
 sty $2118
 sty $2118
 cpx #$01D0
 bne .row
 ldx #$0200
-
 sty $2118
 dex
 bne -
 ldx #$3A00
 jsr BlackTile
 ldx #$7A00
 jsr BlackTile
 stz $0A
 stz $0B
 lda #$FF
 sta $0D
 ldx #$00BA
 stx $4209
 lda $4211
 lda #$21
 sta $4200
 lda $4211
.frame
 stz $2116
 lda $0A
 sta $2117
 ldy #$0004
.part
 jsr Tick
 bcs .stop
 lda #$80
 sta $2100
 ldx #$1D00
 jsr Tiles
 dey
 beq .flip
 lda $0B
 sta $2100
 bra .part
.flip
 jsr Pal
 lda $0A
 lsr
 lsr
 lsr
 lsr
 sta $210B
 lda $0A
 eor #$40
 sta $0A
 lda $0B
 bne .show
 lda #$01
 sta $2007
.show
 lda #$0F
 sta $0B
 sta $2100
 rep #$20
 dec $0E
 sep #$20
 bne .frame
 ldy #$0004
-
 jsr Tick
 dey
 bne -
.stop
 stz $2007
 jsr Blank
 lda $4211
 rts

BlackTile:
 stx $2116
 ldx #$0020
-
 stz $2118
 stz $2119
 dex
 bne -
 rts
Tick:
 lda $4211
 bpl Tick
 lda $4219
 and #$90
 tax
 eor $0D
 and $4219
 and #$90
 beq .ok
 sec
 rts
.ok
 txa
 sta $0D
 clc
 rts

ResetStream:
 stz $2000
 stz $2001
 stz $2002
 stz $2003
 stz $4209
 stz $420A
 stz $2007
 rts

CheckFilm:
 pha
 jsr Detect
 pla
 bcc .no
 pha
 asl
 asl
 sta $2000
 stz $2001
 lda #$ff
 sta $2002
 lda #$10
 sta $2003
 jsr Ready
 lda $2001
 cmp #$43
 bne .bad
 lda $2001
 cmp #$54
 bne .bad
 lda $2001
 cmp #$4d
 bne .bad
 lda $2001
 cmp $01,s
 bne .bad
 pla
 sec
 rtl
.bad
 pla
.no
 clc
 rtl
PlayInline:
 pha
 lda #$00
 jsr Volume
 jsr Setup
 pla
 jsr Film
 jsr ResetStream
 lda #$ff
 jsr Volume
 rtl


Field:
 ldx $0100
 cpx #$01b1
 bne +
 lda.l $7fffc0
 and #$fc
 cmp #$a0
 bne +
 lda #$01
 sta.l $7f0060
+
 cpx #$01eb
 bne .normal
 lda.l $7F003F
 cmp #$1e
 bne .normal
 jsr Setup
 jsl Arena09
 jmp .done
.normal
 cpx #$01f3
 bne .epoch
 ldx $0105
 cpx #$0127
 bne .done
 lda #$05
 bra .play
.epoch
 cpx #$01b0
 bne .done
 ldx $0105
 cpx #$00f3
 bne .done
 lda #$06
.play
 jsl CheckFilm
 bcc .done
 pha
 phd
 rep #$20
 lda #$0000
 tcd
 lda $0A
 pha
 lda $0C
 pha
 lda $0E
 pha
 sep #$20
 lda #$00
 jsr Volume
 jsr Setup
 lda $09,s
 jsr Film
 jsr ResetStream
 lda #$FF
 jsr Volume
 rep #$20
 pla
 sta $0E
 pla
 sta $0C
 pla
 sta $0A
 pld
 sep #$20
 pla
.done
 rep #$20
 lda #$0100
 rtl

Volume:
 sta $1E02
 sta $1E03
 stz $1E01
 lda #$81
 sta $1E00
 jsl $C70004
 rts


Pages:
 incbin "pages.tbl"
ExtraSections:
 db 2,4,16,12,8,10,6,14
Songs:
 incbin "songs09.tbl"
Videos:
 incbin "video.tbl"
; A or Start toggles the second set of 246 pages.
; Expanded pages are native.
Detail:
 lda $12
 eor #$0001
 sta $12
 rts
assert pc() <= $C5FA00

org $C2E7CF
assert read4($C2E7CF) == $307FE0AF
 jsl SavedCursor
org $C2E61B
assert read4($C2E61B) == $C90420AD
 jsl MenuButtons
 nop
org $C2E805
assert read4($C2E805) == $A90D15EE
 jsl ButtonHint
 nop
org $DCF500
SavedCursor:
 lda.l $7fffc0
 and #$fc
 cmp #$a0
 bne .last
 lda.l $7fffc0
 and #$03
 pha
 lda #$00
 sta.l $7fffc0
 pla
 rtl
.last
 lda.l $307fe0
 rtl
MenuButtons:
 lda.w $0100
 ora.w $0101
 bne .original
 lda $54
 cmp #$03
 bcs .original
 lda $f0
 and #$44
 beq .original
 php
 rep #$10
 phx
 sep #$10
 ldx $54
 lda.w $0d49,x
 rep #$10
 plx
 plp
 cmp #$00
 beq .original
 jml MenuEnter
.original
 lda.w $0420
 cmp #$30
 rtl
ButtonHint:
 php
 rep #$30
 phx
 ldx #$0026
-
 lda.l HintText,x
 sta.l $7e548c,x
 dex
 dex
 bpl -
 plx
 plp
 inc.w $0d15
 lda #$1b
 rtl
HintText:
 incbin "hint11.bin"
assert pc() < $DCF700
