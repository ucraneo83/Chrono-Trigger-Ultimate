; Native asset pages. Index: two 24-bit data pointers per menu page.
; Each record stays inside one physical ExHiROM bank.
org $DCED00
NativePage:
 rep #$30
 sty $5c
 tya
 sec
 sbc #$1100
 asl
 sta $4a
 asl
 clc
 adc $4a
 tax
 lda.l $410000,x
 sta $40
 lda.l $410001,x
 sta $41
 lda.l $410003,x
 sta $50
 lda.l $410004,x
 sta $51
 ldy #$0000
 lda [$40],y
 sta $54
 iny
 iny
 lda [$40],y
 clc
 asl
 adc #$8100
 sta $56
 iny
 iny
 lda [$40],y
 sta $58
 iny
 iny
 sep #$20
 jsl $419B03                   ; page layout, zpack.asm
 lda $58
 beq .noimage
 rep #$20
 ldx $56
 lda #$1080
.row
 ldy $58
 pha
 tya
 and #$00ff
 tay
 pla
.col
 sta.l $7f0000,x
 inc
 inx
 inx
 dey
 bne .col
 pha
 lda $56
 clc
 adc #$0040
 sta $56
 tax
 pla
 sep #$20
 dec $59
 rep #$20
 bne .row
 sep #$20
.noimage
 lda #$01
 sta $2105
 sta $4200
 jsr MenuWindows
 stz $210d
 stz $210d
 lda #$ff
 sta $210e
 stz $210e
 stz $2121
 lda #$00
 sta $4300
 lda #$22
 sta $4301
 lda #$7f
 sta $4304
 ldx #$8000
 stx $4302
 ldx #$0100
 jsr RunDMA09
 ldx #$7c00
 stx $2116
 ldx #$8100
 stx $4302
 ldx #$0800
 jsr ToVram09
 ldx #$0000
 stx $2116
 lda #$41
 sta $4304
 ldx #$6800
 stx $4302
 ldx #$1000
 jsr ToVram09
 ldx $54
 beq .end
 bmi .direct
 ldx $50
 stx $40
 lda $52
 sta $42
 ldy #$0000
 jsr Unpack09
 lda #$7f
 sta $4304
 ldx #$8000
 stx $4302
 ldx #$0800
 stx $2116
 ldx $54
 jsr ToVram09
.end
 rtl
.direct
 lda $52
 sta $4304
 ldx $50
 stx $4302
 ldx #$0800
 stx $2116
 rep #$20
 lda $54
 and #$7fff
 tax
 sep #$20
 jsr ToVram09
 rtl
ToVram09:
 lda #$01
 sta $4300
 lda #$18
 sta $4301
RunDMA09:
 stx $4305
 lda #$01
 sta $420b
 rts
; Long source at [$40],Y. WRAM output at 7F:8000.
Unpack09:
 jsl $419B00                   ; zpack.asm
 rts

; Arena pages are split into 1 KiB strips, shared across matchups.
Panel09:
 cmp #$14
 bne +
 jsr ClassPage22
 bra ++
+
 jsr Pointer09
++
 ldx #$0000
 stx $2116
 lda #$20
 sta $4e
.loop
 jsr Chunk09
 lda $4e
 cmp #$02
 bne +
 ldx #$7c00
 stx $2116
+
 ldx #$0400
 jsr ToVram09
 dec $4e
 bne .loop
 jsr Chunk09
 stz $2121
 ldx #$0200
 jsr Colors09
 rtl
Actor09:
 ; A is the actor page, Y is VRAM base. Palette slot is 128 or 144.
 sty $56
 jsr Pointer09
 jsr Chunk09
 ldx $56
 stx $2116
 ldx #$1000
 jsr ToVram09
 lda $57
 cmp #$68
 beq +
 lda #$80
 bra ++
+
 lda #$90
++
 sta $2121
 ldx #$0020
 jsr Colors09
 rtl
Colors09:
 stz $4300
 lda #$22
 sta $4301
 jmp RunDMA09
Pointer09:
 rep #$20
 and #$00ff
 asl
 tax
 lda.l $413000,x
 sta $4c
 sep #$20
 rts
Chunk09:
 rep #$20
 ldx $4c
 bpl +
 lda.l $7d0000,x
 sta $40
 lda.l $7d0001,x
 bra ++
+
 lda.l $410000,x
 sta $40
 lda.l $410001,x
++
 sta $41
 inx
 inx
 inx
 stx $4c
 sep #$20
 ldy #$0000
 jsr Unpack09
 lda #$7f
 sta $4304
 ldx #$8000
 stx $4302
 rts
Backup09:
 ldx #$4800
 stx $2116
 lda #$7f
 sta $4304
 ldx #$8000
 stx $4302
 ldx #$1020
 jsr ToVram09
 rtl
Restore09:
 ldx #$4800
 stx $2116
 lda $2139
 lda $213a
 lda #$81
 sta $4300
 lda #$39
 sta $4301
 lda #$7f
 sta $4304
 ldx #$8000
 stx $4302
 ldx #$1020
 jsr RunDMA09
 rtl
assert pc() < $DCF500
org $DCF700
MenuWindows:
 lda #$40
 sta $210b
 lda #$78
 sta $2108
 stz $210f
 stz $210f
 lda #$ff
 sta $2110
 stz $2110
 lda #$03
 sta $212c
 lda #$41
 sta $4304
 ldx #$4000
 stx $2116
 ldx #$c800
 stx $4302
 ldx #$1fe0
 jsr ToVram09
 ldx #$7800
 stx $2116
 ldx #$e800
 ldy $5c
 cpy #$180e
 bcs .prompt
 cpy #$1114
 bcc .send
 cpy #$1133
 bcs .send
 ldx #$f000
 bra .send
.prompt
 ldx #$f800
.send
 stx $4302
 ldx #$0800
 jsr ToVram09
 rts
assert pc() < $DCFE00


