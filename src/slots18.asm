; Native file screen calls this only for a selected save. No SRAM writes until the second Yes.
; A8, X16, D=0, DB=0. $60 slot $62 choice $64 panel $66 previous keys
; $68 base $6a row $6c checksum $70 prize $72 item position $74 temporary
org $E4E400
SlotSelect:
 rep #$30
 lda $60
 jsr SlotValid
 beq .use
.return
 sep #$20
 rtl
.use
 ldx $7b
 stx $68
 lda $62
 beq +
 inc $14
 sep #$20
 rtl
+
 lda.l $300629,x
 sta.l $7f0026
 lda.l $300632,x
 sta.l $7f002f
 lda $60
 asl
 tax
 lda.l $307ff0,x
 sta $6c
 sep #$20
 lda #$00
 sta.l $7f003c
 jsr SlotBlank
 jsl ArenaFromFile
 lda #$01
 sta $212c
 sta $4200
 rep #$20
 ldx $68
 lda.l $7f0026
 cmp.l $300629,x
 bne .ask
 lda.l $7f002f
 cmp.l $300632,x
 bne .ask
 lda $76
 cmp.l $3005e0,x
 bne .ask
 lda $77
 eor.l $3005e1,x
 and #$ff00
 bne .ask
 jmp .return
.ask
 lda #$1815
 jsr SlotQuestion
 bcs .yes
 jmp .return
.yes
 lda $60
 jsr SlotValid
 bne .error
 lda $7b
 cmp $68
 bne .error
 lda $60
 asl
 tax
 lda.l $307ff0,x
 cmp $6c
 bne .error
 sep #$20
 jsr SlotPrize
 bcc .full
 jsr SlotCommit
 rep #$20
 lda #$1817
 bra .notify
.full
 rep #$20
 lda #$1819
 bra .notify
.error
 rep #$20
 lda #$1818
.notify
 jsr SlotNotice
 sep #$20
 rtl

; Validate against the original game's magic and 0xA00-byte checksum.
; Returns Z when valid. $7B holds the base within bank $30.
SlotValid:
 sta $79
 lda $00
 pha
 jsl $fff9c4
 lda $00
 sta $74
 pla
 sta $00
 lda $74
 rts

SlotPrize:
 stz $70
 lda.l $7f003c
 beq .ok
 sec
 sbc #$e1
 cmp #$0e
 bcs .full
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l PrizeTable,x
 sta $70
 ldx $68
 ldy #$0100
.find
 lda.l $300000,x
 cmp $70
 beq .existing
 inx
 dey
 bne .find
 ldx $68
 ldy #$0100
.space
 lda.l $300000,x
 beq .new
 inx
 dey
 bne .space
.full
 clc
 rts
.existing
 lda.l $300100,x
 cmp #$63
 bcs .full
 inc
 bra .stage
.new
 lda #$01
.stage
 sta $71
 stx $72
.ok
 sec
 rts
PrizeTable:
 db $bf,$c1,$ca,$cd,$ce,$cf,$c3,$c5,$ee,$ef,$f0,$f1,$7b,$bc

; Commit gold, two progress words, optional prize and selected checksum.
; ADC carry chains from the last word down to the first as in $FFFBE7.
SlotCommit:
 lda $70
 beq +
 ldx $72
 sta.l $300000,x
 lda $71
 sta.l $300100,x
+
 rep #$20
 ldx $68
 lda.l $7f0026
 sta.l $300629,x
 lda.l $7f002f
 sta.l $300632,x
 lda $76
 sta.l $3005e0,x
 sep #$20
 lda $78
 sta.l $3005e2,x
 rep #$20
 lda $00
 pha
 lda $68
 sta $00
 phb
 pea $3030
 plb
 plb
 ldy #$09fe
 lda #$0000
 clc
-
 adc ($00),y
 dey
 dey
 bpl -
 plb
 sta $74
 pla
 sta $00
 lda $60
 asl
 tax
 lda $74
 sta.l $307ff0,x
 sep #$20
 rts

SlotBlank:
 lda #$80
 sta $2100
 stz $4200
 stz $420c
 rts
SlotDraw:
 tay
 sep #$20
 jsr SlotBlank
 jsl NativePage
 rep #$20
 rts
SlotShow:
 sep #$20
 jsr SlotSync
 lda #$0f
 sta $2100
 rep #$20
 lda $4218
 sta $66
 rts
SlotSync:
 bit $4212
 bmi SlotSync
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
SlotInput:
 sep #$20
 jsr SlotSync
 rep #$20
 lda $4218
 tay
 eor $66
 and $4218
 sty $66
 beq SlotInput
 rts
SlotQuestion:
 sta $64
 stz $62
.again
 lda $64
 clc
 adc $62
 jsr SlotDraw
 ldx #$7d6d
 stx $2116
 ldx #$0000
 sep #$20
-
 lda.l FileLabel,x
 beq +
 jsr SlotChar
 inx
 bra -
+
 lda $60
 clc
 adc #$31
 jsr SlotChar
 jsr SlotShow
.wait
 jsr SlotInput
 bit #$8000
 bne .cancel
 bit #$1080
 bne .take
 bit #$0300
 beq .wait
 lda $62
 eor #$0001
 sta $62
 bra .again
.take
 lda $62
 bne .ok
.cancel
 clc
 rts
.ok
 sec
 rts
FileLabel:
 db "File ",0
SlotNotice:
 jsr SlotDraw
 jsr SlotShow
-
 jsr SlotInput
 bit #$9080
 beq -
 rts
SlotChar:
 sta $2118
 stz $2119
 rts
; Quantity in the selected SRAM inventory only, excluding equipped gear.
ItemQuantity:
 ldx $00
 cpx #$000a
 bne .end
 ldx #$7ee6
 stx $2116
 lda $60
 clc
 adc #$31
 jsr SlotChar
 ldx #$7ef0
 stx $2116
 ldx $02
 lda.l ItemMap,x
 beq .absent
 sta $74
 ldx $68
 ldy #$0100
.find
 lda.l $300000,x
 cmp $74
 beq .count
 inx
 dey
 bne .find
 lda #$30
 jsr SlotChar
 rtl
.count
 lda.l $300100,x
 ldy #$0000
-
 cmp #$0a
 bcc +
 sec
 sbc #$0a
 iny
 bra -
+
 pha
 cpy #$0000
 beq +
 tya
 clc
 adc #$30
 jsr SlotChar
+
 pla
 clc
 adc #$30
 jsr SlotChar
.end
 rtl
.absent
 jsr MaterialQuantity
 bcc +
 jsr SlotChar
 rtl
+
 lda #$2d
 jsr SlotChar
 jsr SlotChar
 rtl
ItemMap:
 incbin "item18.tbl"
assert pc() <= $E4E900

