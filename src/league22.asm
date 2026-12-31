; $0B chosen exhibition opponent, $0C element, $0D active, $0E normal, $0F special increment
; 55 entries. The selection is local to this visit. No additional SRAM.
org $E4DB00
Choose21:
 lda $01
 cmp #$08
 bne .stay
 lda $22
 and #$30
 beq .pad
 cmp #$20
 beq .previous
 bra .next
.pad
 lda $23
 and #$0f
 beq .stay
 bit #$08
 bne .back10
 bit #$04
 bne .skip10
 bit #$02
 bne .previous
.next
 lda #$01
 bra .move
.previous
 lda #$36
 bra .move
.back10
 lda #$2d
 bra .move
.skip10
 lda #$0a
.move
 clc
 adc $0b
 cmp #$37
 bcc +
 sbc #$37
+
 sta $0b
 sec
 rts
.stay
 clc
 rts
Rival21:
 lda $01
 cmp #$08
 bne .old
 lda $0b
 asl
 asl
 jsr I8
 lda.l League21+1,x
 sta $0e
 lda.l League21+2,x
 sta $0f
 lda.l League21+3,x
 sta $0c
 lda.l League21,x
 rts
.old
 lda.l RivalHP,x
 rts
Counter21:
 ldx $0d
 lda $0d
 bne .new
 lda $15
 cmp #$02
 bne .weak
 stz $15
 lda #$0c
 bra .add
.weak
 inc $15
 lda #$00
.add
 clc
 adc $01
 adc #$06
 rts
.new
 lda $15
 cmp #$02
 beq .cast
 inc $15
 lda $0e
 rts
.cast
 stz $15
 lda $0c
 sta $3f
 lda $0e
 clc
 adc $0f
 sta $24
 lda $00
 eor $0c
 beq .resist
 cmp #$01
 bne .neutral
 inc $24
 inc $24
.neutral
 lda $24
 rts
.resist
 lda $24
 sec
 sbc #$04
 rts
; Replace the title for the Danger turn. The normal title remains in tiles 33..62.
Warning21:
 ldx #$0021
 lda $0d
 beq .write
 lda $15
 cmp #$02
 bne +
 ldx #$03c0
+
.write
 ldy #$7c21
 sty $2116
 ldy #$001e
 rep #$20
-
 txa
 sta $2118
 inx
 dey
 bne -
 sep #$20
.done
 rts
Cast21:
 stz $28
 lda $0d
 beq .normal
 lda $15
 bne .normal
 inc $28
.normal
 rts
Weapon21:
 lda $25
 beq .ready
 lda $0d
 beq .ready
 txa
 asl
 asl
 asl
 asl
 sta $24
 lda #$bf
 sec
 sbc $24
 clc
 rts
.ready
 txa
 asl
 asl
 asl
 asl
 clc
 adc #$39
 rts
Pose21:
 lda $1f
 and #$10
 bne .other
.first
 lda #$80
 sta $2104
 lda #$72
 rts
.other
 stz $2104
 lda #$73
 rts
League21:
 fillbyte 0 : fill 220      ; the rivals of v0.36's Arena: nothing calls it any more (src/dsport/arena.asm)
assert pc() <= $E4DE00

; Pack two 64x64 OBJ sheets plus the window text for each challenger.
org $DCF000
Render21:
 stz $0d
 lda $1a
 bne +
 rtl
+
 lda $01
 cmp #$08
 beq .champ
 jsr LeagueIndex21
 lda.l LeagueFoes21,x
 bra .sheets
.champ
 inc $0d
 lda $0b
.sheets
 rep #$20
 and #$00ff
 sta $4c
 asl
 asl
 asl
 clc
 adc $4c
 adc #$27a0
 sta $4c
 sep #$20
 jsr Chunk09
 ldx #$6800
 stx $2116
 ldx #$1000
 jsr ToVram09
 lda #$90
 sta $2121
 ldx #$0020
 jsr Colors09
 jsr Chunk09
 ldx #$7000
 stx $2116
 ldx #$1000
 jsr ToVram09
 lda $0d
 bne +
 rtl
+
 jsr Chunk09
 lda $19
 cmp #$80
 bcc .home
 cmp #$84
 bcs .home
 ldx #$8740
 stx $4302
 jsr .name
 ldx #$3c00
 stx $2116
 ldx #$03c0
 jsr ToVram09
 rtl
.home
 ldx #$0210
 stx $2116
 ldx #$03c0
 jsr ToVram09
 jsr .name
 ldx #$0b10
 stx $2116
 ldx #$01c0
 jsr ToVram09
 rtl
.name
 ldx #$0910
 stx $2116
 ldx #$01c0
 jmp ToVram09
LeagueIndex21:
 rep #$20
 and #$00ff
 tax
 sep #$20
 rts
LeagueFoes21:
 db 45,19,22,31,38,27,26,39
assert pc() <= $DCF100
