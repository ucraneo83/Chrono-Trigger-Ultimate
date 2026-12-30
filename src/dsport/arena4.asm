; After an ending (included by arena.asm). The DS's scripts mark the end of each ending in variable 42 = 7F0182: number 1-13, bit 7 = over, bit 6 = go on
; without a button. Then, as in the DS's own program (overlay 6): film (ending 1: enosp1, 13: enosp2), the first time the three scenes in which the
; Vortex appears on the maps, the result, the completion written into the file that was played. One SNES screen, the game's windows, the pad.
!ended = $7F0182
!cEnd = $307FE3    ; how often finished, endings seen (13 bits), check byte
!eN = $F8          ; number of the ending
!eC = $F9          ; how often
!eF = $FA          ; first time
!eS = $FB          ; the file, $FF none
FieldFrame:                        ; once a picture in every room, before v0.36's own hook
 lda.l !ended
 and #$c0
 beq .no
 and #$40
 bne .over
 lda.l $7E00F6                     ; a button newly pressed
 ora.l $7E00F7
 bne .over
.no
 jml $FF39D3
.over
 jsr Dark
 lda.l !ended
 and #$3f
 sta.l !ended
 cmp #$01
 bne +
 lda #$08
 bra .film
+
 cmp #$0d
 bne .count
 lda #$09
.film
 jsl !checkfilm                    ; only with the film file; the number stays in A
 bcc .count
 jsl !playfilm
.count
 rep #$10
 sep #$20
 lda.l $307FE2                     ; all files erased: count from the start
 beq .new
 lda.l !cEnd
 eor.l !cEnd+1
 eor.l !cEnd+2
 eor #$a5
 cmp.l !cEnd+3
 beq +
.new
 lda #$00
 sta.l !cEnd
 sta.l !cEnd+1
 sta.l !cEnd+2
+
 lda #$ff                          ; the original's mark: New Game +, Extras and Arena
 sta.l $307FE2
 lda.l !cEnd
 cmp #$63
 bcs +
 inc
 sta.l !cEnd
+
 lda.l !ended
 dec
 rep #$20
 and #$000f
 asl
 tax
 lda.l .bits,x
 ora.l !cEnd+1
 sta.l !cEnd+1
 sep #$20
 lda.l !cEnd
 eor.l !cEnd+1
 eor.l !cEnd+2
 eor #$a5
 sta.l !cEnd+3
 lda.l !cEnd
 cmp #$01
 beq +
 jmp Result
+
 lda.l $7F01FA                     ; the world map of 1000 A.D. begins with the first scene
 ora #$01
 sta.l $7F01FA
 rep #$20
 lda.l $000100
 sta.l $000105
 lda #$01F0
 sta.l $000100
 lda #$0000
 sta.l $000102
 sep #$20
 sta.l $000104
 lda #$ff
 jsr Loud
 jml $C00000
.bits
 dw $0001,$0002,$0004,$0008,$0010,$0020,$0040,$0080,$0100,$0200,$0400,$0800,$1000,0,0,0
WorldExit:                         ; at $C223D3: how the map is left; 0A = the last of the three scenes is over
 lda.w $027C
 cmp #$0a
 beq +
 asl
 jml $C223D7
+
 jsr Dark
 jmp Result
Loud:                              ; A = volume of the music, at once
 sta.l $001E02
 sta.l $001E03
 lda #$00
 sta.l $001E01
 lda #$81
 sta.l $001E00
 jsl $C70004
 rts
Dark:                              ; from anywhere: music and picture fade, own stack, page 0, bank 0
 rep #$30
 pla
 ldx #$06ff
 txs
 pha
 lda #$0000
 tcd
 sep #$20
 pha
 plb
 lda #$81
 sta $1E00
 lda #$40
 sta $1E01
 stz $1E02
 stz $1E03
 jsl $C70004
 sei
 stz $4200
 lda #$0f
.dim
 pha
 ldx #$0003
--
 lda $4212
 bmi --
-
 lda $4212
 bpl -
 lda $01,s
 sta $2100
 dex
 bne --
 pla
 dec
 bpl .dim
 lda #$80
 sta $2100
 stz $420c
 stz $420b
 rts
; ---- the completion screen
Result:
 rep #$30
 lda #$0000
 tcd
 sep #$20
 pea $7e7e
 plb
 plb
 jsr Setup
 lda #$ff
 jsr Loud
 lda.l !ended
 sta !eN
 lda.l !cEnd
 sta !eC
 stz !eF
 cmp #$01
 bne +
 inc !eF
+
 lda.l $7E0414                     ; the file that was played: is it in order?
 and #$03
 cmp #$03
 bcs .none
 sta $79
 sta !eS
 jsl $FFF9C4
 cmp #$00
 beq +
.none
 lda #$ff
 sta !eS
+
 stz $79
 %window(3,1,26,3)
 %window(8,13,16,3)
 %window(2,18,28,7)
 %maprow(2,0,0)
 %maprow(14,1,0)
 %maprow(20,2,0)
 %maprow(22,3,0)
 lda #$00
 ldx.w #!x_edone
 ldy.w #!t_edone
 jsr Put
 lda #$01
 ldx #$0050
 ldy.w #!t_ecount
 jsr Put
 rep #$20
 lda !eC
 and #$00ff
 tax
 sep #$20
 lda #$01
 ldy #$00a8
 jsr NumberR
 ldy #$0000                        ; the party, glad
.hero
 phy
 tyx
 lda.l $7E2980,x
 cmp #$07
 bcs .skip
 pha
 tya
 jsr ObjX
 lda #$01
 sta $0000,x
 sta $0029,x
 stz.w !oFlip,x
 lda $01,s
 clc
 adc #!s_hero
 sta $0001,x
 lda $02,s                         ; sprite colours 1-3
 inc
 asl
 ora #$20
 sta $0016,x
 rep #$20
 stz.w !oDX,x
 stz.w !oDY,x
 lda $02,s
 and #$00ff
 phx
 asl
 tax
 lda.l .places,x
 plx
 sta $0009,x
 lda #$0060
 sta $000c,x
 sep #$20
 lda #$0b
 jsr Animate
 pla
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !heropal,x
 pha
 lda $02,s
 inc
 rep #$20
 and #$00ff
 tax
 sep #$20
 pla
 jsr PalObj
.skip
 ply
 iny
 cpy #$0003
 bne .hero
 jsr SendAll
 jsr FadeIn
 lda !eF
 beq +
 ldy.w #!t_earena1
 ldx.w #!x_earena1
 jsr First
 ldy.w #!t_earena2
 ldx.w #!x_earena2
 jsr Second
 jsr Next
 ldy.w #!t_evortex
 ldx.w #!x_evortex
 jsr First
 jsr Next
+
 ldy.w #!t_eno
 ldx.w #!x_eno
 jsr First
 rep #$20
 lda !eN
 and #$00ff
 tax
 sep #$20
 lda #$02
 ldy.w #!x_enoend
 jsr NumberR
 lda !eN
 dec
 pha
 ldx.w #!n_end
 jsr WordOf
 pla
 phy
 ldx.w #!n_endx
 jsr WordOf
 tyx
 ply
 jsr Second
 jsr Next
 lda !eN                           ; as the DS (overlay 6, 2122D10): ending 13 and no Dreamseeker yet: that message; else, the first time, the new option
 cmp #$0d
 bne .option
 phb
 lda #$7e
 pha
 plb
 ldy #$2400                        ; the party's own bag and hands
 sty $7b
 jsr Missing
 plb                               ; leaves the carry alone
 bcc .option
 ldy.w #!t_edream
 ldx.w #!x_edream
 jsr First
 jsr Next
 bra .save
.option
 lda !eF
 beq .save
 ldy.w #!t_eoption
 ldx.w #!x_eoption
 jsr First
 ldy.w #!t_elog
 ldx.w #!x_elog
 jsr Second
 jsr Next
.save
 lda !eS                           ; never saved: nothing to write into
 bmi .title
 ldy.w #!t_esave
 ldx.w #!x_esave
 jsr Ask
 bcc .title
 ldy.w #!t_eover
 ldx.w #!x_eover
 jsr Ask
 bcc .save
 jsr Complete
 ldy.w #!t_esaved
 ldx.w #!x_esaved
 jsr First
 jsr Next
.title
 ldy.w #!t_etitle
 ldx.w #!x_etitle
 jsr Ask
 bcc .save
 jsr FadeOut
 jmp Command_reset
.places
 dw 72,128,184
EndFrame:                          ; the party moves on
 lda #$00
-
 pha
 jsr ObjX
 lda $0000,x
 beq +
 jsr StepAnim
+
 pla
 inc
 cmp #$03
 bne -
 jmp Frame
First:                             ; both lines empty, Y = text and X = place of the upper one
 phx
 phy
 lda #$02
 ldx #$0001
 ldy #$001e
 jsr Wipe
 lda #$03
 ldx #$0001
 ldy #$001e
 jsr Wipe
 ply
 plx
 lda #$02
 jmp Put
Second:
 lda #$03
 jmp Put
Next:                              ; the button goes on
 jsr EndFrame
 lda !new
 ora !new+1
 and #$90
 beq Next
 jmp Yes
Ask:                               ; Y = question, X = its place: carry = yes; begins at No as on the DS
 jsr First
 lda #$03
 ldx #$0058
 ldy.w #!t_yes
 jsr Put
 lda #$03
 ldx #$0098
 ldy.w #!t_no
 jsr Put
 lda #$01
 sta !pick
 sta !page                         ; the hand shows
.show
 lda !pick
 beq +
 lda #$40
+
 clc
 adc #$50
 sta !cur
 lda #$ac
 sta !cur+1
-
 jsr EndFrame
 lda !new+1
 bit #$80
 bne .no
 and #$0f
 beq +
 lda !pick
 eor #$01
 sta !pick
 lda #$00
 jsr Sound
 bra .show
+
 lda !new
 bpl -
 lda !pick
 bne .no
 jsr Hide
 jsr Yes
 sec
 rts
.no
 jsr Hide
 jsr No
 clc
 rts
Hide:                              ; the hand goes away
 stz !page
 rts
Missing:                           ; A8, XY16, data bank and $7b = 242 items, their numbers $100 behind, the heroes $200 behind (a file, or 7E2400): carry = no Dreamseeker there
 ldy $7b
 ldx #$00f2                        ; in the bag?
-
 lda $0000,y
 cmp #!dreamseeker
 bne +
 lda $0100,y
 bne .found
+
 iny
 dex
 bne -
 rep #$20
 lda $7b
 clc
 adc #$0200
 tay
 sep #$20
 ldx #$0008                        ; in somebody's hand?
-
 lda $0029,y
 cmp #!dreamseeker
 beq .found
 rep #$20
 tya
 clc
 adc #$0050
 tay
 sep #$20
 dex
 bne -
 sec
 rts
.found
 clc
 rts
Complete:                          ; the file: Vortex open; ending 13 gives the Dreamseeker
 phb
 rep #$30
 lda !eS
 and #$00ff
 asl
 tax
 lda.l FileSave_files,x
 sta $7b
 tay
 pea $3030
 plb
 plb
 sep #$20
 lda $07fe,y
 ora #$45
 sta $07fe,y
 lda.l !ended
 cmp #$0d
 bne .sum
 jsr Missing
 bcc .sum
 ldy $7b
 ldx #$00f2
-
 lda $0100,y
 beq .here
 iny
 dex
 bne -
 bra .sum
.here
 lda #!dreamseeker
 sta $0000,y
 lda #$01
 sta $0100,y
.sum
 rep #$30
 lda $00                           ; the game's routine uses $00
 pha
 phk
 pea .back-1
 pea $fbc0-1
 jml $FFFBE7
.back
 tay
 pla
 sta $00
 lda !eS
 and #$00ff
 asl
 tax
 tya
 sta.l $307ff0,x
 sep #$20
 plb
 rts
; Three endings close with a scene of the scenes' program (packed at C31313, runs at 7E3000) in which "The End" stands for ever, and no script marks them
; as over: the Dream Project (3, scene 2D) and Beyond Time (1; scene 2E with the Epoch, 2A when it was flown into Lavos). Found by playing them, 2026-12-28;
; the other closing scenes come back. Now, once "The End" stands, a button newly pressed leads on, as behind the mark of every other ending.
SceneStart:                        ; in place of the jump into the program. A8 X16
 php
 rep #$20
 lda.l $7E0384
 and #$0020                        ; the closing scenes (20-2F: the music goes on)
 beq .go
 lda.l $7E3026                     ; the program's waiting loop: jsr (address set by the scene) : lda $00 : beq
 cmp #$00a5
 bne .go
 lda.w #$0022|((TheEnd&$FF)<<8)    ; lda $00 : beq becomes jsl TheEnd; the call before it stays, scene 2E changes its address while it runs
 sta.l $7E3026
 lda.w #TheEnd>>8
 sta.l $7E3028
.go
 plp
 jml $7E3000
TheEnd:                            ; A16; back into the loop while $00 is 0, else behind it. $7E3000 (code that has done its work): the buttons of the last look
 lda.l $004212                     ; the pad is being read
 lsr
 bcs .out
 lda.l $7E3000
 eor #$ffff
 pha
 lda.l $004218
 sta.l $7E3000
 and $01,s
 and #$fff0
 sta $01,s
 pla
 beq .out
 lda.l $7E0A20                     ; how far the scene is: at its last command, which leads to itself
 cmp #$944d
 beq .stands
 cmp #$9314
 bne .out
.stands
 sep #$20
 lda.l !ended
 and #$3f
 beq +
 jmp FieldFrame_over               ; what every other ending does behind its mark; by way of the room its picture would come up again for a second
+
 rep #$20
.out
 lda $00
 bne .leave
 pla                               ; the way back out of the loop is not needed
 sep #$20
 pla
 rep #$20
 jml $7E3023
.leave
 rtl
pushpc
org $C30073
assert read4($C30073) == $7E30005C
 jml SceneStart
org $C00097
assert read4($C00097) == $FF39D322
 jsl FieldFrame
org $C223D3
assert read4($C223D3) == $0A027CAD
 jml WorldExit
pullpc
