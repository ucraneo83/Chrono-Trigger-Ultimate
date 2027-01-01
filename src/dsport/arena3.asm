; ==== the Pit ====
!mtime = $70       ; how long the message stays
!fx = $72          ; a fighter's sprite while an action runs
!msx = $73
!tier = $76
!foemon = $77
!going = $79       ; 1 an action runs
!winner = $7B      ; (shares the number's x while no number is shown)
!pal3 = $F8        ; -$FC
!w0 = $FD
!hush = $65F0      ; pictures until the healing's sound is stopped (behind the fighters; cleared with the rest of the work memory)
!w1 = $FE
Battle:
 jsr HeroName
 lda.l $7F010D
 and #$07
 sta !tier
 jsr Fighters
 jsr DrawPit
 jsr SendAll
 lda #$51                          ; the DS's songs (overlay 13): the fight 51, the winner's jump 1C, the win 1B, the defeat 4F
 jsr Song
 jsr FadeIn
 stz !side                         ; they step in, one after the other
 jsr StepIn
 lda #$01
 sta !side
 jsr StepIn
 lda #$5a                          ; the start signal (the DS: 2138DEC), still one of the field's sounds
 jsr Sound
 ldx #$002a
 jsr Pause
 lda #$01                          ; from here on the battle's
 jsr SoundSet
 jsr NoMessage
 ldx.w #!OB
 lda #$02
 jsr Animate
 ldx.w #!OB+$30
 lda #$02
 jsr Animate
 lda #$01
 sta !page                         ; the hand shows: items can be passed
.gauges
 jsr Wander
 jsr Habits
 jsr Gauges
 bcs .turn
 jsr BFrame
 bra .gauges
.turn                              ; !side is on
 jsr Resolve
 jsr Act
 jsr After
 lda.w !FT+!fHP
 ora.w !FT+!fHP+1
 beq .over
 lda.w !FT+$30+!fHP
 ora.w !FT+$30+!fHP+1
 bne .gauges
.over
 stz !page
 jsr NoMessage
 stz !side
 lda.w !FT+!fHP
 ora.w !FT+!fHP+1
 bne +
 inc !side
+
 ldx.w #!OB
 lda #$00
 jsr Animate
 ldx.w #!OB+$30
 lda #$00
 jsr Animate
 ldy.w #!t_won
 jsr Message
 ldx #$00b4
 jsr Pause
 jsr NoMessage
 jsr SideObj                       ; the winner goes to the middle (128, 104) in 92 pictures and is glad
 lda #$02
 jsr Animate
 jsr SideObj
 lda $0009,x
 sta !ax+1
 lda $000c,x
 sta !ay+1
 stz !ax
 stz !ay
 lda #$68
 sec
 sbc $000c,x
 sta.l $004202
 lda #$b2
 sta.l $004203
 nop
 nop
 nop
 rep #$20
 lda.l $004216                     ; x 178 / 64 = x 256 / 92
 lsr
 lsr
 lsr
 lsr
 lsr
 lsr
 sta !vy
 lda !side
 lsr
 lda #$00b2
 bcc +
 lda #$ff4e
+
 sta !vx
 sep #$20
 lda #$5c
 sta !cnt
-
 jsr SideObj
 rep #$20
 lda !vx
 clc
 adc !ax
 sta !ax
 xba
 and #$00ff
 sta $0009,x
 lda !vy
 clc
 adc !ay
 sta !ay
 xba
 and #$00ff
 sta $000c,x
 sep #$20
 jsr BFrame
 dec !cnt
 bne -
 jsr SideObj
 lda #$07
 jsr Animate
 lda #$1c
 jsr Song
 ldx #$0152
 jsr Pause
 jsr FadeOut
 jmp Prize
SoundSet:                          ; A = 1: the chip gets the battle's sound effects, 0: those of the field (engine command 70, as C01BDA and C01C84 do it).
 pha                               ; The DS plays battle sounds by a flag of its own (20FCDB4), which its Arena sets when the fight begins (2138E80) and clears with the next screen
 lda #$ff                          ; what sounds on is stopped on both channels
 jsr Sound
 lda #$ff
 xba
 lda #$19
 jsr Sound2
 stz.w !hush
 stz.w !hush+1
 pla
 sta.l $001e01
 lda #$70
 sta.l $001e00
 jsl $C70004
 rts
Song:                              ; A = number
 sta.l $001e01
 lda #$10
 sta.l $001e00
 lda #$ff
 sta.l $001e02
 jsl $C70004
 rts
Pause:                             ; X pictures; A ends it
 stx !msx
-
 jsr BFrame
 lda !new
 bmi +
 rep #$20
 dec !msx
 sep #$20
 bne -
+
 rts
SideObj:                           ; X = sprite of !side
 lda !side
 jmp ObjX
SideFT:                            ; X = fighter of !side, Y = the other
 lda !side
 beq +
 ldx.w #!FT+$30
 ldy.w #!FT
 rts
+
 ldx.w #!FT
 ldy.w #!FT+$30
 rts
Fighters:
 lda.w !rForm                      ; ours
 ldx.w #!VA
 jsr Values
 stz $0e
 ldx #$0002
-
 lda.w !rTec,x
 beq +
 phx
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .bits-1,x
 tsb $0e
 plx
+
 dex
 bpl -
 ldx.w #!FT
 lda.w !rForm
 sta !w0
 ldy.w #!VA
 jsr .fill
 lda $0e
 sta.w !FT+!fKnown
 jsr Opponent
 ; its grade and habits: by stage and tier
 lda.w !rForm
 jsr FormX
 lda.l !forms+3,x                  ; our stage x 7 + tier (6 for the masters)
 sta $00
 asl
 asl
 asl
 sec
 sbc $00
 clc
 adc !tier
 ldx !foemon
 cpx #$0032
 lda !foemon
 cmp #$32
 bcc +
 lda $00
 asl
 asl
 asl
 sec
 sbc $00
 clc
 adc #$06
 bra ++
+
 lda $00
 asl
 asl
 asl
 sec
 sbc $00
 clc
 adc !tier
++
 rep #$20
 and #$00ff
 asl
 asl
 tax
 sep #$20
 lda.l !tiers,x
 sta $40
 lda.l !tiers+1,x
 sta $41
 lda.l !tiers+2,x
 sta $42
 lda.l !tiers+3,x
 sta $43
 lda $41                           ; between the two, both included
 sec
 sbc $40
 inc
 jsr Rnd
 clc
 adc $40
 sta $40
 lda $43
 sec
 sbc $42
 inc
 jsr Rnd
 clc
 adc $42
 sta.w !FT+$30+!fRow
 lda !foemon                       ; its values
 jsr FormX
 rep #$20
 txa
 sta $42
 lda $40
 and #$00ff
 sta $00
 asl
 asl
 adc $00
 asl
 sta $44                           ; grade x 10
 tax
 lda.l !grades,x
 ldx $42
 clc
 adc.l !base,x
 sta.w !VB
 sep #$20
 ldy #$0000
.v
 ldx $44
 lda.l !grades+2,x
 ldx $42
 clc
 adc.l !base+2,x
 sta.w !VB+2,y
 rep #$20
 inc $42
 inc $44
 sep #$20
 iny
 cpy #$0008
 bne .v
 lda !foemon
 sta !w0
 ldx.w #!FT+$30
 ldy.w #!VB
 jsr .fill
 lda #$0f
 sta.w !FT+$30+!fKnown
 rts
.fill                              ; X = fighter, Y = values, !w0 = form
 lda !w0
 sta $0000,x
 phx
 jsr FormX
 lda.l !forms+2,x
 plx
 sta $0002,x
 rep #$20
 lda $0000,y
 sta $0004,x
 sta $0006,x
 sta $0022,x
 sep #$20
 lda #$08
 sta $0016,x
 sta $0c
 phx
-
 lda $0002,y
 sta $0008,x
 inx
 iny
 dec $0c
 bne -
 plx
 rep #$20                          ; gauge limit: 444 + 2280 / (1 + speed)
 lda #$08e8
 sta.l $004204
 sep #$20
 lda $0009,x
 inc
 sta.l $004206
 rep #$20
 nop
 nop
 nop
 nop
 nop
 nop
 lda.l $004214
 clc
 adc #$01bc
 sta $001a,x
 sep #$20
 rts
.bits
 db $01,$02,$04,$08
Opponent:                          ; -> !foemon
 lda.w !rForm
 jsr FormX
 lda.l !forms+3,x
 sta !w0
 rep #$20
 and #$00ff
 tax
 lda.w !rRow
 sta $0c
 sep #$20
 lda.l .needs,x
 sta $0e
 stz $0f
 lda.l .odds,x
 ldy $0c
 cpy $0e
 bcc .common
 sta $0e
 jsr Chance2
 bcc .common
 lda !w0
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .master,x
 sta !foemon
 cpx #$0000
 beq +
 cpx #$0003
 beq +
 lda #$02                          ; one of two
 jsr Rnd
 clc
 adc !foemon
 sta !foemon
+
 rts
.common
 lda !tier
 asl
 asl
 clc
 adc !w0
 rep #$20
 and #$00ff
 tax
 lda.l !foes,x
 and #$00ff
 tax
 sep #$20
 lda.l !foes,x
 jsr Rnd
 sta $0c
 stz $0d
 rep #$20
 txa
 sec
 adc $0c
 tax
 sep #$20
 lda.l !foes,x
 sta !foemon
 rts
.needs
 db 3,3,5,5
.odds
 db 75,60,60,50
.master
 db $32,$33,$35,$37
DrawPit:
 jsr ClearMaps
 rep #$20                          ; the picture: tiles, map, colours 2-6
 lda #$0000
 ldx.w #!pittiles
 ldy.w #!pitsize
 sep #$20
 sta $00
 lda.b #!pittiles>>16
 sta $02
 rep #$20
 lda #$0000
 jsr VRamFar
 lda #$2400
 ldx.w #!pitmap
 ldy #$0400
 sep #$20
 sta $00
 lda.b #!pitmap>>16
 sta $02
 rep #$20
 lda #$2400
 jsr VRamFar
 lda #$2600                        ; nothing behind the lower windows
 sta.l $002116
 ldx #$0200
 lda.w #!pitblank
-
 sta.l $002118
 dex
 bne -
 ldx #$009e
-
 lda.l !pitcolours,x
 sta.w !PB+$40,x
 dex
 dex
 bpl -
 sep #$20
 lda #$17                          ; with the picture behind
 sta.l $00212c
 %window(0,16,16,5)
 %window(16,16,16,5)
 %window(0,21,32,7)
 %maprow(1,1,0)
 %maprow(2,2,0)
 %maprow(17,3,0)
 %maprow(18,4,0)
 %maprow(19,5,0)
 %maprow(22,6,0)
 %maprow(23,7,0)
 %maprow(24,8,0)
 %maprow(25,9,0)
 %maprow(26,10,0)
 ldx.w #19*32+1                    ; the bars have their own colours
 ldy #$0007
 lda #$03
 jsr Colour
 ldx.w #19*32+17
 ldy #$0007
 lda #$03
 jsr Colour
 ldx #$03fe                        ; the upper four rows are empty until a message comes
 rep #$20
 lda #$1c14
-
 sta.w !M2,x
 dex
 dex
 bpl -
 sep #$20
 lda.w !FT                         ; names
 jsr MonName
 lda #$03
 ldx #$000c
 jsr Put
 lda.w !FT+$30
 jsr MonName
 lda #$03
 ldx #$008c
 jsr Put
 jsr HPs
 lda #$06
 jsr Items
 lda #$16
 jsr Grey
 stz !pick
 jsr DuelHelp
 jsr DuelHand
 lda.w !FT                         ; the two monsters, outside
 ldx.w #!OB
 jsr MonSprite
 lda.w !FT+$30
 ldx.w #!OB+$30
 jsr MonSprite
 ldx.w #!OB
 rep #$20
 lda #$ffe0
 sta $0009,x
 lda #$005a
 sta $000c,x
 ldx.w #!OB+$30
 sta $000c,x
 lda #$0120
 sta $0009,x
 sep #$20
 lda #$40
 sta $0007,x
 ldy #$0000                        ; four torches
.torch
 tya
 clc
 adc #$02
 phy
 jsr ObjX
 ply
 lda #$01
 sta $0000,x
 lda #!s_flame
 sta $0001,x
 lda #$2e
 sta $0016,x
 lda #$03
 sta $0029,x
 rep #$20
 phx
 tya
 asl
 asl
 tax
 lda.l .places,x
 sta $0c
 lda.l .places+2,x
 plx
 sta $000c,x
 lda $0c
 sta $0009,x
 sep #$20
 lda #$00
 phy
 jsr Animate
 ply
 iny
 cpy #$0004
 bne .torch
 lda.l !flamepal
 ldx #$0007
 jsr PalObj
 rts
.places
 dw $0018,$0024,$00e8,$0024,$0018,$0074,$00e8,$0074
HPs:                               ; "HP 1500/ 1500" twice
 lda #$04
 ldx #$0001
 ldy #$001e
 jsr Wipe
 %put(4,12,hp)
 %put(4,140,hp)
 %put(4,66,slash)
 %put(4,194,slash)
 ldx.w !FT+!fShownHP
 ldy #$0040
 lda #$04
 jsr NumberR
 ldx.w !FT+!fMax
 ldy #$0060
 lda #$04
 jsr NumberR
 ldx.w !FT+$30+!fShownHP
 ldy #$00c0
 lda #$04
 jsr NumberR
 ldx.w !FT+$30+!fMax
 ldy #$00e0
 lda #$04
 jmp NumberR
Held:                              ; what the two hold: names right of the bars
 lda #$05
 ldx #$0008
 ldy #$0007
 jsr Wipe
 lda #$05
 ldx #$0018
 ldy #$0007
 jsr Wipe
 lda.w !FT+!fHeld
 cmp #$08
 bcs +
 ldx.w #!n_trn
 jsr WordOf
 lda #$05
 ldx #$0042
 jsr Put
+
 lda.w !FT+$30+!fHeld
 cmp #$08
 bcs +
 %put(5,194,unknown)
+
 rts
Bar:                               ; X = fighter, Y = its first tile in the text memory: 48 dots
 rep #$20
 lda $0018,x                       ; gauge x 48 / limit, by twelve steps of a table is not exact: divide
 cmp $001a,x
 bcc +
 lda $001a,x
+
 sta $40
 lda $001a,x
 sta $42
 stz $44                           ; quotient
 lda $40
 sta $46
 asl                               ; x 48 = x 32 + x 16
 clc
 adc $46
 sta $46                           ; x 3 (up to 7200)
 lda #$0000
 ldx #$0010                        ; $46 x 16 / $42
 lda $46
 stz $44
 ldx #$0004
-
 asl
 rol $44
 dex
 bne -
 sta $46                           ; 20 bits: $44-$46
 lda $44
 ldx #$0010
-
 asl $46
 rol
 cmp $42
 bcc +
 sbc $42
 inc $46
+
 dex
 bne -
 lda $46                           ; dots, 0-48
 sep #$20
 sta $40
 lda #$06
 sta $41
.tile
 lda $40
 cmp #$08
 bcc +
 lda #$08
+
 sta $42
 stz $43
 lda $40
 sec
 sbc $42
 sta $40
 ldx $42
 lda.l .part,x
 sta $43
 lda #$ff
 sta $0002,y
 lda #$00
 sta $0003,y
 lda #$ff
 sta $0004,y
 sta $0006,y
 sta $0008,y
 lda $43
 sta $0005,y
 sta $0007,y
 sta $0009,y
 lda #$ff
 sta $000a,y
 lda #$00
 sta $000b,y
 rep #$20
 tya
 clc
 adc #$0010
 tay
 sep #$20
 dec $41
 bne .tile
 rts
.part
 db $00,$80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
Bars:
 ldx.w #!FT
 ldy.w #!TB+(5*$200)+$10
 jsr Bar
 ldx.w #!FT+$30
 ldy.w #!TB+(5*$200)+$110
 jsr Bar
 lda #$01
 sta !rowd+5
 rts
DuelHelp:
 lda #$0a
 ldx #$0001
 ldy #$001e
 jsr Wipe
 lda !pick
 ldx.w #!duelwords
 jsr WordOf
 lda #$0a
 ldx #$000c
 jmp Put
DuelHand:
 jsr Hand8
 lda !cur+1
 clc
 adc #$20
 sta !cur+1
 rts
; ---- a message over the upper edge
Message:                           ; Y = text: names of !side go in
 phy
 jsr NamesIn
 jsr NoMessage
 lda #$03
 jsr .box
 ply
 lda #$01
 ldx #$000c
 jsr Put
.shown
 lda #$b4
 sta !mtime
 lda #$01
 sta !mq
 rts
.box                               ; A = height
 sta $03
 lda #$20
 sta $02
 stz $00
 stz $01
 jmp Window
Message2:                          ; X = first line, Y = second
 phy
 phx
 jsr NamesIn
 jsr NoMessage
 lda #$04
 jsr Message_box
 ply
 lda #$01
 ldx #$000c
 jsr Put
 ply
 lda #$02
 ldx #$000c
 jsr Put
 bra Message_shown
NamesIn:
 lda !side
NamesOf:                           ; A = side
 pha
 bne .npc
 jsr HeroIns
 bra +
.npc
 ldy.w #!t_npc
 lda #$00
 jsr Insert
+
 pla
 beq +
 lda.w !FT+$30
 bra ++
+
 lda.w !FT
++
 jsr LowName
 lda #$03
 jmp Insert
NoMessage:
 stz !mtime
 lda #$01
 ldx #$0001
 ldy #$001e
 jsr Wipe
 lda #$02
 ldx #$0001
 ldy #$001e
 jsr Wipe
 rep #$20
 ldx #$00fe
 lda #$1c14
-
 sta.w !M2,x
 dex
 dex
 bpl -
 sep #$20
 lda #$01
 sta !mq
 rts
; ---- one picture of the battle
BFrame:
 lda #$17
 sta !w1
 lda #$00                          ; all sprites step on
-
 pha
 jsr ObjX
 lda $0000,x
 beq +
 jsr StepAnim
+
 pla
 inc
 cmp #$18
 bne -
 rep #$20                          ; the signs go with their monsters
 lda.w !OB+$09
 sta.w !OB+$120+$09
 lda.w !OB+$0c
 sta.w !OB+$120+$0c
 lda.w !OB+$27
 sta.w !OB+$120+$27
 lda.w !OB+$39
 sta.w !OB+$150+$09
 lda.w !OB+$3c
 sta.w !OB+$150+$0c
 lda.w !OB+$57
 sta.w !OB+$150+$27
 lda.w !hush
 beq .calm
 dec
 sta.w !hush
 bne .calm
 sep #$20
 lda #$ff
 jsr Sound
.calm
 sep #$20
 lda !mtime
 beq +
 dec !mtime
 bne +
 jsr NoMessage
+
 lda !page
 beq .out
 jsr Move8                         ; the player chooses and passes items
 bcc +
 jsr DuelHelp
 jsr DuelHand
+
 lda !new
 bpl .out
 lda !going
 beq +
 lda !side                         ; not while the own monster acts
 beq .bad
+
 lda !pick
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rItems,x
 beq .bad
 dec.w !rItems,x
 lda !pick
 sta.w !FT+!fHeld
 jsr Yes
 jsr Held
 lda !pick                         ; the row with its number anew
 lsr
 clc
 adc #$06
 ldx #$0001
 ldy #$001e
 jsr Wipe
 lda #$06
 jsr Items
 lda #$16
 jsr Grey
 lda !new
 and #$7f
 sta !new
 jsr Frame
 rep #$20
 lda #$2e00                        ; colours of the lower map rows
 ldx.w #!M3+$400
 ldy #$0300
 jsr WaitVRam
 sep #$20
 rts
.bad
 jsr Buzz
.out
 jmp Frame
; ---- before the gauges are full
Wander:
 ldx.w #!FT
 ldy.w #!OB
 jsr .one
 ldx.w #!FT+$30
 ldy.w #!OB+$30
.one
 lda $0020,x
 inc
 cmp #$2d
 bcc +
 lda #$03
 phx
 jsr Rnd
 plx
 cmp #$01
 beq .down
 bcs .same
 lda $001d,x
 cmp #$fe
 beq .same
 dec
 bra .set
.down
 lda $001d,x
 cmp #$02
 beq .same
 inc
.set
 sta $001d,x
.same
 lda #$00
+
 sta $0020,x
 lda $001d,x                       ; walk there, a dot a picture: 90 + 5 x level
 sta $00
 asl
 asl
 clc
 adc $00
 clc
 adc #$5a
 cmp $000c,y
 beq +
 bcs .more
 lda $000c,y
 dec
 bra ++
.more
 lda $000c,y
 inc
++
 sta $000c,y
+
 rts
Habits:                            ; the house's monster takes an item now and then
 lda.w !FT+$30+!fWait
 lda !msx+1
 beq .draw
 dec !msx+1
 rts
.draw
 lda #$78
 jsr Rnd
 sta !msx+1
 lda #$64
 jsr Rnd
 sta $0e
 lda.w !FT+$30+!fRow
 rep #$20
 and #$00ff
 asl
 asl
 asl
 tax
 sep #$20
 ldy #$0000
-
 lda $0e
 sec
 sbc.l !chances,x
 bcc .this
 sta $0e
 inx
 iny
 cpy #$0008
 bne -
 rts
.this
 tya
 cmp.w !FT+$30+!fHeld
 beq +
 sta.w !FT+$30+!fHeld
 jsr Held
+
 rts
Gauges:                            ; carry = someone is ready, !side who
 ldx.w #!FT
 jsr .fill
 ldx.w #!FT+$30
 jsr .fill
 lda !fr                           ; the bars every second picture
 lsr
 bcs +
 jsr Bars
+
 rep #$20
 lda.w !FT+!fLimit
 cmp.w !FT+!fGauge                 ; full when above the limit
 lda #$0000
 rol
 eor #$0001
 sta $00
 lda.w !FT+$30+!fLimit
 cmp.w !FT+$30+!fGauge
 lda #$0000
 rol
 eor #$0001
 sta $02
 sep #$20
 lda $00
 and $02
 bne .both
 lda $00
 bne .first
 lda $02
 bne .second
 clc
 rts
.both
 lda.w !FT+$30+!fAb+1
 cmp.w !FT+!fAb+1
 beq .draw
 bcc .first
.second
 lda #$01
 sta !side
 sec
 rts
.first
 stz !side
 sec
 rts
.draw
 lda #$02
 jsr Rnd
 sta !side
 sec
 rts
.fill
 rep #$20
 lda $001a,x
 cmp $0018,x
 bcc +
 inc $0018,x
 lda $0010,x
 and #$0004                        ; slowed
 bne +
 inc $0018,x
+
 sep #$20
 rts
; ---- what the turn brings: !act 0 strike, 1 critical, 2-5 tech, 6 an item for itself; !dmg, !miss
Resolve:
 jsr SideFT
 stz $0018,x
 stz $0019,x
 stz !miss
 stz !crit
 stz !used
 stz !heal
 stz !act
 stz !dmg
 stz !dmg+1
 lda !side
 beq +
 lda #$1e                          ; the house waits up to half a second
 jsr Rnd
 sta !msx+1
 jsr SideFT
+
 lda $0008,x                       ; strength, 5 more with a Hawk Talon
 sta $40
 lda $0014,x
 cmp #$02
 bne +
 lda $40
 clc
 adc #$05
 sta $40
+
 lda $000c,x                       ; accuracy
 sta $41
 lda $0010,x
 and #$01
 beq +
 stz $41
+
 lda $000a,y                       ; the other's evasion
 sta $42
 lda $0010,y
 and #$01
 beq +
 stz $42
+
 lda $0016,x                       ; does it use what it holds?
 cmp #$08
 bcs .strike
 sta !item
 lda $0010,x
 and #$02
 bne .strike
 lda $000f,x
 sta.l $004204
 lda #$00
 sta.l $004205
 lda #$03
 sta.l $004206
 nop
 nop
 nop
 nop
 nop
 nop
 lda.l $004214
 clc
 adc #$3c
 sta $0e
 jsr Chance2
 bcc .strike
 inc !used
 lda !item
 beq .slops
 cmp #$05
 bcs .self
 dec                               ; a tech of that kind?
 sta $43
 phx
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l Fighters_bits,x
 plx
 and $0003,x
 bne .tech
 lda #$02                          ; no: a plain strike
 sta !used
 bra .strike
.self
 lda #$06
 sta !act
 rts
.slops                             ; most HP x (100 + trust) / 1000
 lda #$06
 sta !act
 inc !heal
 rep #$20
 lda $0006,x
 sta $44
 sep #$20
 lda $000f,x
 clc
 adc #$64
 jsr Times
 jsr Thousandth
 rep #$20
 lda $44
 sta !dmg
 sep #$20
 rts
.strike
 jsr .hit
 bcs +
 inc !miss
 rts
+
 stz $47
 lda !used
 cmp #$02
 beq +
 jsr .sharp
 bcc +
 inc !act
+
 lda #$15                          ; 60-80
 jsr Rnd
 clc
 adc #$3c
 sta $46
 lda $000e,y                       ; the other's stamina
 sta $48
 lda $40
 jsr .damage
 bra .shield
.tech
 lda $43
 clc
 adc #$02
 sta !act
 jsr .hit
 bcs +
 inc !miss
 rts
+
 stz $47
 jsr .sharp
 phx                               ; its class: the form's tech of that kind
 phy
 lda $0000,x
 jsr FormX
 rep #$20
 lda $43
 and #$00ff
 sta $0c
 txa
 clc
 adc $0c
 tax
 sep #$20
 lda.l !forms+5,x
 rep #$20
 and #$00ff
 sta $0c
 asl
 adc $0c
 tax
 sep #$20
 lda.l !techs+2,x
 asl
 sta $46
 asl
 asl
 clc
 adc $46
 sta $46                           ; x 10
 lda #$15
 jsr Rnd
 clc
 adc $46
 sta $46
 ply
 plx
 lda $000b,y                       ; the other's magic defense
 sta $48
 lda $000d,x
 jsr .damage
 lda $0002,x                       ; elements
 cmp $43
 bne +
 rep #$20
 asl !dmg
 sep #$20
+
 lda $0002,y
 cmp $43
 bne .shield
 rep #$20
 lsr !dmg
 sep #$20
.shield
 lda $0014,y
 cmp #$03
 bne +
 rep #$20                          ; two thirds
 lda !dmg
 asl
 sta.l $004204
 sep #$20
 lda #$03
 sta.l $004206
 rep #$20
 nop
 nop
 nop
 nop
 nop
 nop
 lda.l $004214
 sta !dmg
 sep #$20
+
 ldx !dmg
 bne +
 inx
 stx !dmg
+
 rts
.hit                               ; (1000 - 4 x evasion) / 10 in a hundred
 lda $42
 rep #$20
 and #$00ff
 asl
 asl
 eor #$ffff
 sec
 adc #$03e8
 sta.l $004204
 sep #$20
 lda #$0a
 sta.l $004206
 nop
 nop
 nop
 nop
 nop
 nop
 lda.l $004214
 sta $0e
 jmp Chance2
.sharp                             ; a critical hit? doubles once more with a Feral Wrath
 lda $41
 sta $0e
 jsr Chance2
 bcc +
 inc $47
 inc !crit
 lda $0014,x
 cmp #$04
 bne ++
 inc $47
++
 sec
+
 rts
.damage                            ; $46 x A x (200 - $48) x 2^$47 / 1000 -> !dmg
 sta.l $004202
 lda $46
 sta.l $004203
 nop
 rep #$20
 lda.l $004216
 sta $44
 sep #$20
 lda #$c8
 sec
 sbc $48
 jsr Times
-
 lda $47
 beq +
 dec $47
 asl $44
 rol $45
 rol $46
 bra -
+
 jsr Thousandth
 rep #$20
 lda $44
 sta !dmg
 sep #$20
 rts
Times:                             ; $44 (16) x A -> $44-$46
 pha
 sta.l $004202
 lda $44
 sta.l $004203
 nop
 rep #$20
 lda.l $004216
 sta $0c
 stz $0e
 sep #$20
 pla
 sta.l $004202
 lda $45
 sta.l $004203
 nop
 lda $0c
 sta $44
 rep #$20
 lda.l $004216
 clc
 adc $0d
 sep #$20
 xba
 sta $46
 xba
 sta $45
 rts
Thousandth:                        ; $44-$46 / 1000 -> $44
 phx
 rep #$20
 lda #$0000
 ldx #$0018
-
 asl $44
 sep #$20
 rol $46
 rep #$20
 rol
 cmp #$03e8
 bcc +
 sbc #$03e8
 inc $44
+
 dex
 bne -
 sep #$20
 plx
 rts
; ---- the action as the DS's file for this monster tells it
Act:
 inc !going
 lda !act
 cmp #$06
 bne +
 jmp Itself
+
 jsr Announce
 jsr SideFT
 lda $0000,x                       ; (form - 1) x 12 + action x 2
 dec
 rep #$20
 and #$00ff
 asl
 asl
 sta $00
 asl
 adc $00
 sta $00
 lda !act
 and #$00ff
 asl
 adc $00
 tax
 lda.l !actions,x
 tax
 sep #$20
 lda.l !actions,x                  ; effect files: colours 3-6
 sta $0e
 inx
 ldy #$0003
-
 lda $0e
 beq +
 dec $0e
 lda.l !actions,x
 inx
 phx
 phy
 pha
 lda #$00
 xba
 pla
 tax
 lda.l !efpal,x
 plx
 phx
 jsr PalObj
 ply
 plx
 iny
 bra -
+
 stx !ev
 ldx #$0000
 stx !t
 stx !ax
 stx !ay
 stx !aw
 stx !vx
 stx !vy
 stx !vw
 stx !ja
 stx !js
 stz !ay+2
 stz !ax+2
 lda #$40
 sta !ax+1
.picture
 jsr Step                          ; first a step on the running lines, then what begins or ends now
 jsr Effects
 jsr Events
 bcs .done
 jsr Place
 jsr BFrame
 rep #$20
 inc !t
 sep #$20
 bra .picture
.done
 lda #$09                          ; everything of it goes
-
 pha
 jsr ObjX
 stz $0000,x
 pla
 inc
 cmp #$18
 bne -
 jsr SideObj                       ; back in its place, turned as before
 rep #$20
 stz.w !oDX,x
 stz.w !oDY,x
 lda !side
 lsr
 lda #$0040
 bcc +
 lda #$00c0
+
 sta $0009,x
 sep #$20
 stz.w !oFlip,x
 lda !side
 beq +
 lda #$40
 sta $0007,x
+
 lda #$02
 jsr Animate
 stz !going
 rts
Announce:                          ; the name of the attack
 lda !used
 cmp #$02
 bne +
 lda !item                         ; it does not know such a tech
 dec
 ldx.w #!nowords
 jsr WordOf
 jmp Message
+
 jsr SideFT
 lda $0000,x
 jsr FormX
 lda !act
 cmp #$02
 bcs .tech
 lda.l !forms+4,x
 bra +
.tech
 rep #$20
 and #$00ff
 sta $0c
 txa
 clc
 adc $0c
 tax
 sep #$20
 lda.l !forms+3,x                  ; + 5 + kind
+
 ldx.w #!n_tec
 jsr WordOf
 phy
 jsr NoMessage
 lda #$03
 sta !w0
 lda !miss
 ora !crit
 beq +
 inc !w0
+
 lda !w0
 jsr Message_box
 ply
 lda #$00
 jsr Insert
 %put(1,12,tech)
 lda !w0
 cmp #$04
 bne .one
 lda !miss
 beq +
 %put(2,12,miss)
 jmp Message_shown
+
 %put(2,12,crit)
.one
 jmp Message_shown
Itself:                            ; an item for the monster itself
 jsr SideObj
 stz.w !oLoop,x
 lda #$07
 jsr Animate
 jsr SideObj
 stz.w !oLoop,x
-
 jsr BFrame
 jsr SideObj
 lda.w !oDone,x
 beq -
 lda !item
 bne .boost
 jsr .sparkle
 jmp .end
.boost
 sec
 sbc #$05
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .sounds,x
 jsr Sound
 stz.w !hush
 stz.w !hush+1
 lda.l .turns,x
 pha
 txa
 inc
 inc
 pha
 jsr SideFT
 pla
 sta $0014,x
 pla
 sta $0015,x
 jsr SideObj                       ; its outline (colour 12) glows red, green or blue: up in 16 steps and down again
 rep #$20
 lda $0016,x
 and #$000e
 asl
 asl
 asl
 asl
 sta !digx
 lda !item
 and #$00ff
 sec
 sbc #$0005
 asl
 tax
 lda.l .glow,x
 sta !digy
 sep #$20
 stz !cnt
 ldx #$0000
-
 phx
 stx $00
 lda !cnt
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .when,x
 cmp $00
 bne ++
 inc !cnt
 cpx #$0010
 rep #$20
 ldx !digx
 lda.w !PB+$118,x
 bcs +
 adc !digy
 bra +++
+
 sbc !digy
+++
 sta.w !PB+$118,x
 sep #$20
 inc !pald
++
 jsr BFrame
 plx
 inx
 cpx #$0078
 bne -
.end
 jsr SideObj
 lda #$02
 jsr Animate
 stz !going
 rts
.glow
 dw $0001,$0020,$0400
.when                              ; pictures at which the colour takes a step, as on the DS
 db 2,7,11,15,19,22,25,28,30,33,35,38,40,43,45,47
 db 48,50,52,55,57,60,62,65,68,70,73,77,80,84,88,94,$ff
.sounds
 db $71,$da,$8c
.turns
 db 7,4,3
.sparkle                           ; the healing lights
 lda.l !flamepal+2
 ldx #$0003
 jsr PalObj
 jsr SideObj
 rep #$20
 lda $0009,x
 sta $40
 lda $000c,x
 sta $42
 sep #$20
 lda #$08
 jsr ObjX
 lda #$01
 sta $0000,x
 lda #!s_heal
 sta $0001,x
 lda #$36
 sta $0016,x
 stz.w !oLayer,x
 stz.w !oFlip,x
 rep #$20
 lda $40
 sec
 sbc #$0018
 sta $0009,x
 lda $42
 sec
 sbc #$0030
 sta $000c,x
 sep #$20
 lda #$00
 jsr Animate
 lda #$08
 jsr ObjX
 stz.w !oLoop,x
 lda #$a2
 jsr Sound
 rep #$20
 lda #$010b                        ; the SNES's A2 never ends by itself, the DS's recording lasts that long
 sta.w !hush
 sep #$20
-
 jsr BFrame
 lda #$08
 jsr ObjX
 lda.w !oDone,x
 beq -
 stz $0000,x
 rts
; events of the timeline
Events:                            ; carry = over
 ldx !ev
 rep #$20
 lda.l !actions,x
 cmp !t
 sep #$20
 beq +
 bcc +
 clc
 rts
+
 lda.l !actions+2,x
 rep #$20
 and #$00ff
 txy
 tax
 lda.l .jumps,x
 sta $00
 tya
 clc
 adc #$0003
 tax
 sep #$20
 jmp ($0000)
.jumps
 dw .end,.move,.stop,.sound,.hurt,.effect,.flash,.turn,.level
.next                              ; X behind its bytes
 stx !ev
 jmp Events
.end
 sec
 rts
.move
 lda.l !actions,x                  ; animation, flags (1 new start, 2 repeats)
 sta $0c
 lda.l !actions+1,x
 sta $0d
 rep #$20
 lda.l !actions+2,x
 sta !vx
 lda.l !actions+4,x
 sta !vy
 lda.l !actions+6,x
 sta !vw
 lda.l !actions+8,x
 cmp #$ffff
 beq +                             ; who stays keeps the height of the last jump
 sta !js
 lda #$0001                        ; it is over with the first step of the next way
 sta !jn
+
 txa
 clc
 adc #$000a
 tax
 sep #$20
 phx
 jsr SideObj
 lda $0d
 lsr
 bcc +
 lda $0c
 jsr Animate
+
 jsr SideObj
 lda $0d
 lsr
 and #$01
 sta $0003,x
 plx
 bra .next
.stop
 rep #$20
 lda.l !actions,x
 sta !ax
 lda.l !actions+2,x
 sta !ay
 lda.l !actions+4,x
 sta !aw
 stz !vx
 stz !vy
 stz !vw
 lda !ja                           ; the step of this picture does not count
 sec
 sbc !js
 sta !ja
 stz !js
 lda.l !actions+6,x                ; at home: no height is left
 and #$00ff
 beq +
 stz !ja
+
 txa
 clc
 adc #$0007
 tax
 sep #$20
 stz !ax+2
 stz !ay+2
 lda !ay+1
 bpl +
 dec !ay+2
+
 jmp .next
.sound
 lda.l !actions,x
 xba
 lda.l !actions+1,x
 inx
 inx
 cmp #$18
 bne +
 stz.w !hush
 stz.w !hush+1
+
 jsr Sound2
 jmp .next
.hurt
 lda.l !actions,x
 inx
 phx
 sta $0c
 lda !miss
 bne .nohurt
 lda !side
 eor #$01
 jsr ObjX
 lda $0c
 beq .better
 lda #$06
 jsr Animate
 jsr White
 bra .nohurt
.better
 lda #$02
 jsr Animate
 jsr Coloured
.nohurt
 plx
 jmp .next
.flash
 lda.l !actions+1,x
 sta !flash
 inx
 inx
 jmp .next
.turn
 phx
 jsr SideObj
 lda $0007,x
 eor #$40
 sta $0007,x
 plx
 jmp .next
.level                             ; ends on the other's height
 phx
 jsr SideFT
 lda $001d,y
 sta $001d,x
 plx
 jmp .next
.effect
 stx $40
 lda #$09                          ; a free sprite
-
 pha
 jsr ObjX
 lda $0000,x
 beq .free
 pla
 inc
 cmp #$18
 bne -
 jmp .none
.free
 pla
 stx $42
 txy
 ldx $40
 lda.l !actions,x
 sta $0001,y
 lda.l !actions+1,x
 clc
 adc #$03
 asl
 ora #$20
 sta $0016,y
 lda.l !actions+2,x
 sta $0017,y
 lda.l !actions+3,x                ; layer x 2 + anchor
 sta $0c
 lsr
 beq +
 cmp #$01
 beq +
 lda #$02
 bra ++
+
 lda #$00
++
 sta $0029,y
 lda.l !actions+4,x
 sta $0024,y
 rep #$20
 lda.l !actions+5,x
 sta $001e,y
 lda.l !actions+7,x
 sta $0020,y
 lda.l !actions+9,x
 sta $0022,y
 lda.l !actions+11,x
 sta $0009,y
 lda.l !actions+13,x
 sta $000c,y
 lda.l !actions+15,x
 sta $000e,y
 lda.l !actions+17,x
 sta $0010,y
 lda.l !actions+19,x
 sta $0018,y
 lda.l !actions+21,x
 sta $001a,y
 lda.l !actions+23,x
 sta $001c,y
 lda #$0000
 sta $002a,y
 sta $0027,y
 sep #$20
 lda #$00
 sta $0008,y
 sta $000b,y
 lda $0017,y
 cmp #$03
 bne +
 lda $001c,y                       ; a radius with fractions
 sta $001d,y
 lda #$00
 sta $001c,y
+
 lda $0c                           ; heights count from the anchor's feet
 lsr
 lda !side
 bcc +
 eor #$01
+
 jsr ObjX
 stx $44
 ldy $44
 ldx $42
 rep #$20
 lda $000c,y
 clc
 adc $000c,x
 sta $000c,x
 lda !side                         ; seen from the right side
 lsr
 bcc +
 lda #$0100
 sec
 sbc $0009,x
 sta $0009,x
 lda #$0000
 sec
 sbc $000e,x
 sta $000e,x
+
 sep #$20
 lda !side
 lsr
 lda #$00
 bcc +
 lda #$40
+
 sta $0007,x
 lda $0017,x                       ; (circles: vx is the shrinking, never mirrored)
 cmp #$03
 bne +
 rep #$20
 lda $000e,x
 bpl ++
 eor #$ffff
 inc
 sta $000e,x
++
 sep #$20
+
 lda #$01
 sta $0000,x
 lda #$00
 jsr Animate
 ldx $42
 jsr Bend
.none
 rep #$20
 lda $40
 clc
 adc #$0019
 tax
 sep #$20
 jmp .next
White:                             ; X = sprite: all white
 rep #$20
 lda $0016,x
 and #$000e
 asl
 asl
 asl
 asl
 tax
 ldy #$000f
 lda #$7fff
-
 sta.w !PB+$102,x
 inx
 inx
 dey
 bne -
 sep #$20
 inc !pald
 rts
Coloured:                          ; the monsters' colours again
 lda !side
 eor #$01
 pha
 beq +
 lda.w !FT+$30
 bra ++
+
 lda.w !FT
++
 jsr FormX
 lda.l !forms+1,x
 sta $0e
 pla
 inc
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda $0e
 jmp PalObj
Step:                              ; the one who acts
 rep #$20
 lda !vx
 ldx #$0000
 jsr Step_add
 lda !vy
 ldx.w #!ay-!ax
 jsr Step_add
 lda !aw
 clc
 adc !vw
 sta !aw
 lda !jn                           ; the arc begins with the first step and is then one ahead of the way
 beq +
 stz !jn
 lda !js
 sta !ja
+
 lda !ja
 clc
 adc !js
 sta !ja
 sep #$20
 rts
Place:
 jsr SideObj
 rep #$20
 lda !side
 lsr
 lda !ax+1
 bcc +
 eor #$ffff
 inc
 clc
 adc #$0100
+
 sta $0009,x
 sep #$20
 ; height: own + ay + (the other's - own) x aw - the jump
 lda !side
 eor #$01
 phx
 jsr ObjX
 lda $000c,x
 plx
 sec
 sbc $000c,x
 sta $0c                           ; difference, -20 to 20
 bpl +
 eor #$ff
 inc
+
 sta.l $004202
 rep #$20
 lda !aw
 lsr
 sep #$20
 sta.l $004203
 nop
 rep #$20
 lda.l $004216
 asl
 xba
 and #$00ff
 sta $0e
 sep #$20
 lda $0c
 bpl +
 lda $0e
 eor #$ff
 inc
 sta $0e
+
 phx
 rep #$20
 lda !ja
 clc
 adc #$0080
 xba
 and #$00ff
 tax
 sep #$20
 lda.l !arc,x                      ; a jump of sixteen dots
 plx
 sta $0d
 lda !ay+1
 clc
 adc $0e
 sec
 sbc $0d
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+
 sta $0027,x
 sep #$20
 rts
Step_add:                          ; signed 8.8 onto 16.8 at !ax,x
 sta $00
 stz $02
 cmp #$8000
 bcc +
 dec $02
+
 lda !ax,x
 clc
 adc $00
 sta !ax,x
 sep #$20
 lda !ax+2,x
 adc $02
 sta !ax+2,x
 rep #$20
 rts
Effects:
 lda #$09
-
 pha
 jsr ObjX
 lda $0000,x
 %lbeq(.next)
 rep #$20
 dec $001e,x
 bne +
 sep #$20
 stz $0000,x
 jmp .next
+
 lda $0020,x
 beq +
 dec $0020,x
 sep #$20
 bra .next
+
 lda $0022,x
 beq .still
 dec $0022,x
 sep #$20
 lda $0017,x
 cmp #$02
 bne +
 jsr Bend                          ; a wave is a step behind
+
 rep #$20
 lda $0018,x
 clc
 adc $001a,x
 sta $0018,x
 sep #$20
 lda $0017,x
 cmp #$03
 beq .round
 rep #$20
 lda $000e,x                       ; on its line
 stz $02
 ora #$0000
 bpl +
 dec $02
+
 clc
 adc $0008,x
 sta $0008,x
 sep #$20
 lda $000a,x
 adc $02
 sta $000a,x
 rep #$20
 stz $02
 lda $0010,x
 bpl +
 dec $02
+
 clc
 adc $000b,x
 sta $000b,x
 sep #$20
 lda $000d,x
 adc $02
 sta $000d,x
 jmp .still
.round
 rep #$20
 lda $001c,x
 sec
 sbc $000e,x
 bcs +
 lda #$0000
+
 sta $001c,x
 sep #$20
 jsr Bend
.still
 sep #$20
.next
 pla
 inc
 cmp #$18
 %lbne(-)
 rts
Bend:                              ; the wave or circle over the line -> oDX, oDY
 lda $0017,x
 cmp #$02
 bcc .no
 bne .circle
 lda $001c,x
 sta $0c
 lda $0019,x
 jsr SineTimes
 sta $0027,x
 sep #$20
 rts
.circle
 rep #$20
 lda $001c,x
 clc
 adc #$0080
 xba
 sep #$20
 sta $0c
 lda $0019,x
 clc
 adc #$80                          ; half a turn on: the negative value
 jsr SineTimes
 sta $0027,x
 sep #$20
 lda $0019,x
 clc
 adc #$c0
 jsr SineTimes
 sta $002a,x
 sep #$20
.no
 rts
SineTimes:                         ; sine of A (with $18 of the object as its lower part) x $0C -> A (16 bits), rounded down as the DS does
 phx
 xba
 lda $0018,x
 asl                               ; the nearest of 256 angles
 xba
 adc #$00
 rep #$20
 and #$00ff
 asl
 tax
 sep #$20
 lda.l !sine,x
 sta.l $00211b
 lda.l !sine+1,x
 plx
 sta.l $00211b
 lda $0c
 sta.l $00211c
 rep #$20
 lda.l $002135
 bpl +                             ; towards zero, as the DS does
 clc
 adc #$007f
+
 asl
 xba
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+
 rts
; ---- the number, the HP, the end of the turn
After:
 inc !going
 lda !act
 cmp #$06
 bne .hit
 lda !heal
 bne +
 jmp .turns
+
 jsr SideObj
 jsr .number
 jsr SideFT
 rep #$21
 lda $0004,x
 adc !dmg
 cmp $0006,x
 bcc +
 lda $0006,x
+
 sta $0004,x
 sta $0022,x
 sep #$20
 jsr HPs
 bra .turns
.hit
 lda !miss
 bne +
 ldx !dmg
 stx !num
 jsr .words
+
 lda !side
 eor #$01
 jsr ObjX
 jsr .number
 lda !miss
 bne .turns
 jsr SideFT
 rep #$20
 lda $0004,y
 sec
 sbc !dmg
 beq .zero
 bcs +
.zero
 lda #$0000
+
 sta $0004,y
 sta $0022,y
 sep #$20
 jsr HPs
.turns
 jsr SideFT
 lda !used
 beq +
 lda #$08
 sta $0016,x
+
 lda $0015,x                       ; its effects and states wear off
 beq +
 dec
 sta $0015,x
 bne +
 stz $0014,x
+
 stz $0010,x
 lda $0011,x
 beq +
 dec
 sta $0011,x
 beq +
 lda #$01
 tsb $0c
 lda $0010,x
 ora #$01
 sta $0010,x
+
 lda $0012,x
 beq +
 dec
 sta $0012,x
 beq +
 lda $0010,x
 ora #$02
 sta $0010,x
+
 lda $0013,x
 beq +
 dec
 sta $0013,x
 beq +
 lda $0010,x
 ora #$04
 sta $0010,x
+
 jsr Held
 jsr Signs
 stz !going
 rts
.words                             ; "313 damage!", and what else it did
 jsr SideFT
 phy
 lda $0000,x
 jsr FormX
 lda !act
 cmp #$02
 bcs +
 lda.l !forms+4,x
 bra ++
+
 rep #$20
 and #$00ff
 sta $0c
 txa
 clc
 adc $0c
 tax
 sep #$20
 lda.l !forms+3,x
++
 rep #$20
 and #$00ff
 sta $0c
 asl
 adc $0c
 tax
 sep #$20
 plx
 phx
 lda $0c
 rep #$20
 and #$00ff
 sta $0c
 asl
 adc $0c
 tax
 sep #$20
 lda.l !techs+1,x                  ; the state it causes
 plx
 sta $0c
 cmp #$00
 beq .plain
 rep #$20                          ; three turns
 and #$00ff
 phx
 clc
 adc $01,s
 tax
 sep #$20
 lda #$03
 sta $0010,x
 lda $0c
 plx
 cmp #$03
 bne +
 lda #$04
+
 ora $0010,x
 sta $0010,x
 lda !side
 eor #$01
 sta !side
 jsr NamesIn
 lda !side
 eor #$01
 sta !side
 jsr NoMessage
 lda #$04
 jsr Message_box
 lda $0c
 lda !w1
 jsr .which
 lda #$02
 ldx #$000c
 jsr Put
 %put(1,12,damage)
 jsr Signs
 jmp Message_shown
.plain
 jsr NoMessage
 lda #$03
 jsr Message_box
 %put(1,12,damage)
 jmp Message_shown
.which                             ; Y = the sentence for the newest state
 lda !side
 beq +
 ldx.w #!FT
 bra ++
+
 ldx.w #!FT+$30
++
 ldy.w #!t_blind
 lda $0011,x
 cmp #$03
 beq +
 ldy.w #!t_conf
 lda $0012,x
 cmp #$03
 beq +
 ldy.w #!t_slow
+
 rts
.number                            ; X = sprite: the number rises over it and falls back
 rep #$20
 lda $0009,x
 sta !digx
 lda $000c,x
 sec
 sbc #$000c
 sta !digy
 sep #$20
 lda #$01
 sta !digt
 stz !cnt
-
 lda !cnt
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .rise,x
 clc
 adc !digy
 sta !digy
 jsr BFrame
 inc !cnt
 lda !cnt
 cmp #$38
 bne -
 stz !digt
 rts
.rise
 db $f8,$f8,$fa,$fd,$fe,$ff,$ff,$ff,$ff,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 fillbyte 0
 fill 40
Signs:                             ; the small pictures over a monster in a bad state
 ldx.w #!FT
 lda #$06
 jsr .one
 ldx.w #!FT+$30
 lda #$07
.one
 pha
 lda $0010,x
 sta $0c
 pla
 pha
 jsr ObjX
 pla
 sec
 sbc #$06
 sta $0d
 lda $0c
 bne +
 stz $0000,x
 rts
+
 bit #$04                          ; slowed goes before confused, confused before blinded
 beq +
 lda #$05
 bra ++
+
 bit #$02
 beq +
 lda #$01
 bra ++
+
 lda #$04
++
 sta $0e
 lda #$01
 sta $0000,x
 lda #!s_state
 sta $0001,x
 lda #$2e
 sta $0016,x
 stz.w !oLayer,x
 stz.w !oFlip,x
 rep #$20
 lda $0d
 lsr
 lda #$0040
 bcc +
 lda #$00c0
+
 sta $0009,x
 lda #$0044
 sta $000c,x
 sep #$20
 lda $0e
 jmp Animate
StepIn:
 ldx.w #!t_step1a
 ldy.w #!t_step1b
 lda !side
 beq +
 ldy.w #!t_step2b
+
 jsr Message2
 jsr SideObj
 lda #$02
 jsr Animate
 lda #$60
 sta !cnt
-
 jsr SideObj
 rep #$20
 lda !side
 lsr
 lda $0009,x
 bcs +
 inc
 bra ++
+
 dec
++
 sta $0009,x
 sep #$20
 jsr BFrame
 dec !cnt
 bne -
 jsr SideObj
 lda #$07
 jsr Animate
 ldx #$0078
 jmp Pause
; ==== the prize ====
Prize:
 lda #$00
 jsr SoundSet
 jsr HeroName
 stz !going
 stz !page
 lda #$00                          ; no sprites
-
 pha
 jsr ObjX
 stz $0000,x
 pla
 inc
 cmp #$18
 bne -
 lda.w !rForm                      ; what the record keeps
 jsr FormX
 lda.l !forms+3,x
 sta !w0
 ldx #$0008
-
 stz.w !rDHP,x
 dex
 bpl -
 stz.w !rDHP+9
 lda.l $7F010D
 ora #$80
 sta.l $7F010D
 lda !side
 beq .won
 lda #$0d
 sta.w !rState
 lda.w !rLost
 cmp #$ff
 beq +
 inc.w !rLost
+
 stz.w !rRow
 stz.w !rRow+1
 lda !w0
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !trust,x
 sta.w !rDAb+7
 lda #$1b
 jsr FromList
 bra .show
.won
 lda #$0c
 sta.w !rState
 rep #$20
 lda.w !rWins
 cmp #$03e7
 bcs +
 inc.w !rWins
+
 lda.w !rRow
 cmp #$03e7
 bcs +
 inc.w !rRow
+
 sep #$20
 lda !w0
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !trust+4,x
 sta.w !rDAb+7
 lda !foemon
 cmp #$32
 bcc +
 stz.w !rRow
 stz.w !rRow+1
 lda #$1a
 bra ++
+
 lda !tier
 clc
 adc #$14
++
 jsr FromList
.show
 jsr Give
 jsr ClearMaps
 rep #$20
 ldx #$1ffe
 lda #$0000
-
 sta.w !TB,x
 dex
 dex
 bpl -
 lda #$0000
 ldx.w #!prizetiles
 ldy.w #!prizesize
 sep #$20
 sta $00
 lda.b #!prizetiles>>16
 sta $02
 rep #$20
 lda #$0000
 jsr VRamFar
 lda #$2400
 ldx.w #!prizemap
 ldy #$0500
 sep #$20
 sta $00
 lda.b #!prizemap>>16
 sta $02
 rep #$20
 lda #$2400
 jsr VRamFar
 lda #$2680                        ; and empty rows below it
 sta.l $002116
 ldx #$0180
 lda.l !prizemap
-
 sta.l $002118
 dex
 bne -
 ldx #$009e
-
 lda.l !prizecolours,x
 sta.w !PB+$40,x
 dex
 dex
 bpl -
 sep #$20
 lda #$17                          ; with the picture behind
 sta.l $00212c
 %window(4,18,24,6)
 %window(7,24,18,3)
 %maprow(20,1,0)
 %maprow(22,2,0)
 %maprow(25,3,0)
 %put(1,56,prize)
 lda.w !rGiftT
 beq .bag
 lda.w !rGift
 ldx.w #!n_trn
 bra +
.bag
 lda.w !rGift
 ldx.w #!n_item
+
 jsr WordOf
 lda #$02
 ldx #$0068
 jsr Put
 %put(3,68,back)
 lda.w !rForm
 ldx.w #!OB
 jsr MonSprite
 ldx.w #!OB
 rep #$20
 lda #$0098
 sta $0009,x
 lda #$0072
 sta $000c,x
 sep #$20
 lda #$01
 ldy !side
 lda #$00
 jsr Animate
 ldx.w #!OB+$30                    ; the leader
 lda #$01
 sta $0000,x
 lda.l $7e2980
 cmp #$07
 bcc +
 lda #$00
+
 pha
 clc
 adc #!s_hero
 sta $0001,x
 lda #$24
 sta $0016,x
 lda #$01
 sta $0029,x
 stz.w !oFlip,x
 rep #$20
 lda #$005c
 sta $0009,x
 lda #$0070
 sta $000c,x
 stz.w !oDX,x
 stz.w !oDY,x
 sep #$20
 pla
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !heropal,x
 ldx #$0002
 jsr PalObj
 ldx.w #!OB+$30
 lda #$00
 jsr Animate
 jsr SendAll
 lda !side
 beq +
 lda #$34                          ; 1B + 34 = 4F
+
 clc
 adc #$1b
 jsr Song
 jsr FadeIn
 stz !cnt
-
 ldx.w #!OB
 lda !side
 bne .calm
 lda.w !oDone,x                    ; the winner hops every 121 pictures
 beq +
 lda $0002,x
 beq +
 lda #$00
 jsr Animate
 ldx.w #!OB
+
 inc !cnt
 lda !cnt
 cmp #$79
 bne +
 stz !cnt
+
 cmp #$5c
 bne .calm
 lda #$07
 jsr Animate
 ldx.w #!OB
.calm
 jsr StepAnim
 ldx.w #!OB+$30
 jsr StepAnim
 jsr Frame
 lda !new
 ora !new+1
 and #$80
 beq -
 jsr Yes
 jmp FadeOut
incsrc "arena4.asm"
