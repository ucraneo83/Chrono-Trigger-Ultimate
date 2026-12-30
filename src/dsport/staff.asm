; The DS version's staff roll (docs/ENDING.md): the people of the 2008 edition. On the DS the names run on one screen and pictures stand on the other; here the names
; run on the third layer over the darkened picture, which comes from the gallery of the Extras. START ends it. Assembled over the finished ROM by staff.py.
; Called with a dark screen (arena4.asm, Dark), before the completion is counted; comes back with a dark screen.
exhirom
!page = $DCED00      ; NativePage of native22.asm: Y = page, forced blank, A8 X16
!row = $7FF800       ; the next line, 32 words
!ptr = $E0
!y = $E3             ; fraction, then two bytes of dots
!line = $E6
!gap = $E8
!fade = $E9          ; 0 none, 1 down, 2 up
!light = $EA
!pic = $EB
!new = $EC           ; a line is ready
!over = $ED          ; lines left after the last one

org !hook
assert read4(!hook) == $20E210C2
 jsl StaffRoll                     ; for rep #$10 : sep #$20

org !code
StaffRoll:
 phb
 phd
 rep #$30
 lda #$0000
 tcd
 ldx #$000c
-
 sta $E0,x
 dex
 dex
 bpl -
 sep #$20
 pha
 plb
 lda #$80
 sta $2100
 sta $2115
 ldx #$5000                        ; the letters
 stx $2116
 ldx.w #Letters
 stx $4302
 lda.b #Letters>>16
 sta $4304
 ldx #$0800
 stx $4305
 lda #$01
 sta $4300
 lda #$18
 sta $4301
 lda #$01
 sta $420b
 ldx #$7000                        ; an empty layer
 stx $2116
 ldx #$0000
 ldy #$0400
-
 stx $2118
 dey
 bne -
 ldx.w #Lines
 stx !ptr
 lda.b #Lines>>16
 sta !ptr+2
 jsr Picture
 lda #$ff                          ; the song, with the volume up again
 sta $1E02
 sta $1E03
 stz $1E01
 lda #$81
 sta $1E00
 jsl $C70004
 lda.b #!song
 sta $1E01
 lda #$ff
 sta $1E02
 lda #$80
 sta $1E03
 lda #$10
 sta $1E00
 jsl $C70004
 lda #$02
 sta !fade
.frame
 rep #$20
 lda !y
 clc
 adc.w #!speed
 sta !y
 sep #$20
 bcc +
 inc !y+2
+
 rep #$20
 lda !y+1
 lsr
 lsr
 lsr
 cmp !line
 sep #$20
 beq +
 jsr NextLine
+
 lda !fade
 beq .steady
 dec
 beq .down
 lda !light
 inc
 sta !light
 cmp #$0f
 bcc .steady
 stz !fade
 bra .steady
.down
 lda !light
 beq .load
 dec
 sta !light
 bra .steady
.load
 lda #$80
 sta $2100
 jsr Picture
 lda #$02
 sta !fade
.steady
-
 lda $4212
 bmi -
-
 lda $4212
 bpl -
 lda !light
 sta $2100
 lda !y+1
 sta $2112
 lda !y+2
 sta $2112
 lda !new
 beq +
 jsr Send
+
 lda $4219                         ; START
 and #$10
 bne .end
 lda !over
 cmp #$01
 bne .frame
.end
 lda #$81                          ; music and picture fade
 sta $1E00
 lda #$40
 sta $1E01
 stz $1E02
 stz $1E03
 jsl $C70004
.dim
 ldx #$0004
--
-
 lda $4212
 bmi -
-
 lda $4212
 bpl -
 dex
 bne --
 lda !light
 sta $2100
 dec !light
 bpl .dim
 lda #$80
 sta $2100
 stz $2130
 stz $2131
 lda #$e0
 sta $2132
 stz $210c
 pld
 plb
 rep #$10
 sep #$20
 rtl

Picture:                           ; the next one of the list, darkened; the letters' layer stays as it is
 lda !pic
 inc !pic
 rep #$20
 and #$00ff
 asl
 tax
 lda.l Pictures,x
 tay
 sep #$20
 beq .none                         ; behind the last one: black
 jsl !page
 lda #$80                          ; without its title, which stands below the picture
 sta $2115
 ldx #$7f00
 stx $2116
 ldx #$0000
 ldy #$0100
-
 stx $2118
 dey
 bne -
 lda #$05
 bra +
.none
 lda #$04
+
 pha
 lda #$09                          ; mode 1, the letters in front
 sta $2105
 lda #$70
 sta $2109
 lda #$7c                          ; the picture's map (the menu of the Extras sets this once, NativePage does not)
 sta $2107
 stz $420c
 lda #$05
 sta $210c
 pla
 sta $212c
 stz $212d
 stz $212e
 stz $212f
 stz $2106
 stz $2133
 stz $2111
 stz $2111
 lda #$ef                          ; the picture 16 dots down: it is 192 high
 sta $210e
 lda #$03
 sta $210e
 stz $2130
 lda #$c1                          ; the picture alone: a little taken away, then half as bright
 sta $2131
 lda.b #$e0+!dark
 sta $2132
 stz $2121
 ldx #$0000
-
 lda.l Colours,x
 sta $2122
 inx
 cpx #$0010
 bcc -
 lda #$01
 sta $4200
 rts

NextLine:                          ; the line that comes in below; A8 X16
 rep #$20
 lda !y+1
 lsr
 lsr
 lsr
 sta !line
 lda #$0000
 ldx #$003e
-
 sta.l !row,x
 dex
 dex
 bpl -
 sep #$20
 inc !new
 lda !gap
 beq .read
 dec !gap
 rts
.read
 lda !over
 beq +
 dec !over
 rts
+
 jsr Byte
 cmp #$ff
 bne +
 lda #$1e
 sta !over
 rts
+
 cmp #$fe
 bne +
 lda #$01
 sta !fade
 bra .read
+
 cmp #$40
 bcs .text
 dec
 sta !gap
 rts
.text                              ; 40 a name, 41 a role; then column, length, letters
 and #$01
 asl
 asl
 ora #$20
 xba
 jsr Byte
 rep #$20
 pha
 and #$00ff
 asl
 tax
 pla
 sep #$20
 jsr Byte
 sta !new+2
.sign
 jsr Byte
 sta.l !row,x
 xba
 sta.l !row+1,x
 xba
 inx
 inx
 dec !new+2
 bne .sign
 rts
Byte:                              ; keeps B and X
 lda [!ptr]
 ldy !ptr
 iny
 sty !ptr
 rts

Send:                              ; in the blank: line !line + 28 of the layer
 stz !new
 rep #$20
 lda !line
 clc
 adc #$001c
 and #$001f
 asl
 asl
 asl
 asl
 asl
 ora #$7000
 sta $2116
 ldx #$0000
-
 lda.l !row,x
 sta $2118
 inx
 inx
 cpx #$0040
 bcc -
 sep #$20
 rts

incsrc "staff_tables.asm"
print "staff roll ends ",pc
assert pc() <= !codeend
