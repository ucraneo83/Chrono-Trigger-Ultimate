; ==== numbers of the monster ====
!VB = $66A0        ; before: HP, eight abilities
!VA = $66B0        ; after
!w7 = $F8
!w8 = $F9
!w9 = $FA
!w10 = $FB
!w11 = $FC
!fresh = $FD       ; the monster was chosen just now: only a look at it
!sel = $4E
!pick = $50
!mode = $51
!shown = $52
Values:                            ; the monster's values -> X = !VB or !VA
 stx $0c
 lda.w !rForm
 jsr FormX
 rep #$20
 lda.l !base,x
 clc
 adc.w !rHP
 ldy $0c
 sta $0000,y
 sep #$20
 lda #$08
 sta $0e
 stz $0f
 ldy #$0000
.n
 lda.l !base+2,x
 clc
 adc.w !rAb,y
 phy
 pha
 rep #$20
 tya
 clc
 adc $0c
 tay
 sep #$20
 pla
 sta $0002,y
 ply
 inx
 iny
 dec $0e
 bne .n
 rts
Apply:                             ; add the changes, inside the limits
 lda.w !rForm
 jsr FormX
 rep #$20
 lda.w !rHP
 clc
 adc.w !rDHP
 clc
 adc.l !base,x
 bmi .low
 bne +
.low
 lda #$0001
+
 cmp #$2710
 bcc +
 lda #$270f
+
 sec
 sbc.l !base,x
 sta.w !rHP
 stz.w !rDHP
 sep #$20
 ldy #$0000
.n
 lda.w !rAb,y
 clc
 adc.w !rDAb,y
 clc
 adc.l !base+2,x
 cmp #$c0
 bcc +
 lda #$00
+
 cmp #$64
 bcc +
 lda #$63
+
 sec
 sbc.l !base+2,x
 sta.w !rAb,y
 lda #$00
 sta.w !rDAb,y
 inx
 iny
 cpy #$0008
 bne .n
 rts
; ==== the stable: abilities, training, release ====
Stable:
 lda.w !rForm
 bne +
 ldx #$0025                        ; none yet: a new one (its items stay)
-
 stz.w !RC,x
 dex
 bpl -
 lda.l $7F010B
 and #$3f
 sta.w !rForm
 sta !fresh
 bne +
 rts
+
 ldx.w #!VB
 jsr Values
 stz !shown
 stz !mode
 stz !sel
 lda.w !rState
 beq .now
 cmp #$02
 bne .battle
 jsr Seconds                       ; still away?
 lda $02
 cmp.w !rEnd+2
 bne +
 ldx $00
 cpx.w !rEnd
+
 bcs +
 rts
+
 lda.w !rRes                       ; back from training
 sta !shown
 cmp #$04
 bne +
 lda.w !rNewT                      ; a new tech
 lsr
 lsr
 lsr
 lsr
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rNewT
 and #$0f
 sta.w !rTec,x
 bra .apply
+
 cmp #$0b
 bne +
 jsr Give
 bra .apply
+
 cmp #$05
 bcc .apply
 lda.w !rNext
 sta.w !rForm
 lda !shown
 cmp #$09
 bcc .apply
 stz.w !rLost
 stz.w !rTrain
 stz.w !rRow
 stz.w !rRow+1
 bra .apply
.battle
 sta !shown
.apply
 jsr Apply
.now
 stz.w !rState
 stz.w !rNext
 ldx.w #!VA
 jsr Values
 jsr HeroName
 jsr DrawStable
 jsr SendAll
 jsr FadeIn
.menu
 lda #$01
 sta !page
 lda !sel
 asl
 asl
 asl
 asl
 clc
 adc #$8f
 sta !cur+1
 lda #$60
 sta !cur
 jsr HelpMenu
-
 jsr StableFrame
 lda !new+1
 bit #$80                          ; B
 bne .leave
 bit #$08
 bne .up
 bit #$04
 bne .down
 lda !new
 bpl -
 lda !sel
 beq .train
 cmp #$01
 beq .toggle
 jmp Release
.up
 lda !sel
 beq -
 dec !sel
 bra .moved
.down
 lda !sel
 cmp #$02
 bcs -
 inc !sel
.moved
 lda #$00
 jsr Sound
 bra .menu
.toggle
 jsr Yes
 lda !mode
 eor #$01
 sta !mode
 jsr DrawMiddle
 bra -
.leave
 jsr No
 jmp FadeOut
.train
 jsr Allowed
 bcs +
 jsr Buzz
 bra -
+
 jsr Yes
 jmp PickItem
Yes:
 lda #$00
 jmp Sound
No:
 lda #$01
 jmp Sound
Buzz:
 lda #$02
 jmp Sound
Allowed:                           ; not at the first look, not before the starter's kit was handed over
 lda !fresh
 bne .no
 lda.l $7F010C
 and #$08
 beq .no
 sec
 rts
.no
 clc
 rts
StableFrame:
 ldx.w #!OB
 jsr StepAnim
 jmp Frame
Give:                              ; the gift or prize: training items count here, others go into the bag at the end
 lda.w !rGiftT
 bne .training
 lda.w !rGift
 beq +
 sta.l $7E6401
 lda #$01
 sta.l $7E6400
+
 rts
.training
 lda.w !rGift
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rItems,x
 cmp #$63
 bcs +
 inc.w !rItems,x
+
 rts
DrawStable:
 jsr ClearMaps
 %window(0,0,32,10)
 %window(0,10,32,6)
 %window(0,16,32,9)
 %window(0,25,32,3)
 %maprow(1,1,0)
 %maprow(2,2,0)
 %maprow(3,3,0)
 %maprow(5,4,0)
 %maprow(6,5,0)
 %maprow(11,6,0)
 %maprow(12,7,0)
 %maprow(13,8,0)
 %maprow(14,9,0)
 %maprow(18,10,0)
 %maprow(19,11,0)
 %maprow(20,12,0)
 %maprow(21,13,0)
 %maprow(22,14,0)
 %maprow(26,15,0)
 lda.w !rForm                      ; the monster itself
 ldx.w #!OB
 jsr MonSprite
 ldx.w #!OB
 lda #$2a
 sta $0009,x
 lda #$44
 sta $000c,x
 lda #$32                          ; in front of the window
 sta $0016,x
 lda #$01
 jsr Animate
 lda.w !rForm
 jsr MonName
 lda #$01
 ldx #$0060
 jsr Put
 lda.w !rForm                      ; its element
 jsr FormX
 lda.l !forms+2,x
 ldx.w #!t_el0
 stx $0c
 jsr ElementWord
 lda #$01
 ldx #$00d0
 jsr Put
 %put(2,96,wins)
 ldx.w !rWins
 ldy #$00c8
 lda #$02
 jsr NumberR
 %put(3,96,hp)
 lda !shown
 beq .plain
 ldx.w !VB
 ldy #$0098
 lda #$03
 jsr NumberR
 %put(3,158,arrow)
.plain
 ldx.w !VA
 ldy #$00c8
 lda #$03
 jsr NumberR
 rep #$20
 lda.w !VA
 cmp.w !VB
 sep #$20
 beq +
 bcc +
 ldx.w #3*32+20
 ldy #$0006
 lda #$01
 jsr Colour
+
 jsr News
DrawMiddle:
 lda #$06
-
 pha
 ldx #$0001
 ldy #$001e
 jsr Wipe
 pla
 inc
 cmp #$0a
 bne -
 %maprow(11,6,0)
 %maprow(12,7,0)
 %maprow(13,8,0)
 %maprow(14,9,0)
 lda !mode
 beq .abilities
 jmp .techs
.abilities
 stz !cnt+1
.ab
 lda !cnt+1                        ; 0-3 on the left, 4-7 on the right
 ldx.w #!abwords
 jsr WordOf
 lda !cnt+1
 and #$03
 clc
 adc #$06
 sta !w7
 ldx #$000c
 lda !cnt+1
 cmp #$04
 bcc +
 ldx #$0088
+
 lda !w7
 jsr Put
 rep #$20
 lda !cnt+1
 and #$00ff
 tax
 sep #$20
 lda.w !VA+2,x
 sta $40
 stz $41
 lda.w !VB+2,x
 sta $42
 stz $43
 lda !shown
 beq .one
 ldx $42
 ldy #$0060
 lda !cnt+1
 cmp #$04
 bcc +
 ldy #$00d6
+
 lda !w7
 jsr NumberR
 ldx #$0064
 lda !cnt+1
 cmp #$04
 bcc +
 ldx #$00da
+
 lda !w7
 ldy.w #!t_arrow
 jsr Put
.one
 ldx $40
 ldy #$007a
 lda !cnt+1
 cmp #$04
 bcc +
 ldy #$00f0
+
 lda !w7
 jsr NumberR
 lda !shown
 beq .next
 lda $42
 cmp $40
 bcs .next
 lda !cnt+1                        ; risen: blue
 and #$03
 clc
 adc #$0b
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 asl
 clc
 adc #$000d
 sta $0c
 sep #$20
 lda !cnt+1
 cmp #$04
 bcc +
 rep #$20
 lda $0c
 clc
 adc #$000f
 sta $0c
 sep #$20
+
 ldx $0c
 ldy #$0003
 lda #$01
 jsr Colour
.next
 inc !cnt+1
 lda !cnt+1
 cmp #$08
 beq +
 jmp .ab
+
 lda #$01
 sta !mq
 rts
.techs
 %put(6,12,techs)
 stz !cnt+1
.te
 lda !cnt+1
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rTec,x
 beq .nt
 dec
 pha
 rep #$20
 and #$00ff
 sta $0c
 sep #$20
 lda.w !rForm
 jsr FormX
 rep #$20
 txa
 clc
 adc $0c
 tax
 sep #$20
 lda.l !forms+5,x                  ; the form's tech of that kind
 ldx.w #!n_tec
 jsr WordOf
 lda !cnt+1
 clc
 adc #$07
 ldx #$0018
 jsr Put
 pla
 jsr ElementWord
 lda !cnt+1
 clc
 adc #$07
 ldx #$0098
 jsr Put
.nt
 inc !cnt+1
 lda !cnt+1
 cmp #$03
 bne .te
 lda #$01
 sta !mq
 rts
ElementWord:                       ; A = element -> Y
 ldx.w #!elwords
 jmp WordOf
MonSprite:                         ; A = form, X = sprite: picture and colours (palette 1 or 2 by the sprite)
 pha
 phx
 jsr FormX
 lda.l !forms,x
 sta $08
 lda.l !forms+1,x
 sta $09
 plx
 lda #$01
 sta $0000,x
 sta $0029,x
 lda $08
 sta $0001,x
 stz.w !oFlip,x
 lda #$22
 cpx.w #!OB
 beq +
 lda #$24
+
 sta $0016,x
 cpx.w #!OB
 beq +
 ldx #$0002
 bra ++
+
 ldx #$0001
++
 lda $09
 jsr PalObj
 pla
 rts
News:                              ; what happened
 lda !shown
 bne +
 rts
+
 cmp #$0c
 bne +
 %put(4,96,won1)
 %put(5,96,won2)
 rts
+
 cmp #$0d
 bne +
 %put(4,96,lost1)
 %put(5,96,lost2)
 rts
+
 %put(4,96,returned)
 lda !shown
 cmp #$03
 bne +
 %put(5,96,res3)
 rts
+
 cmp #$04
 bne +
 %put(5,96,res4)
 rts
+
 cmp #$09
 bcc .element
 cmp #$0b
 bcs .gift
 %put(5,96,res9)
 rts
.element
 sec
 sbc #$05
 jsr ElementWord
 lda #$00
 jsr Insert
 %put(5,96,res5)
 rts
.gift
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
 lda #$00
 jsr Insert
 %put(5,96,res11)
 rts
HelpMenu:                          ; the three choices and the line below
 lda #$0a
-
 pha
 ldx #$0001
 ldy #$001e
 jsr Wipe
 pla
 inc
 cmp #$10
 bne -
 %maprow(18,10,0)
 %maprow(19,11,0)
 %maprow(20,12,0)
 %maprow(21,13,0)
 %maprow(22,14,0)
 %put(10,96,train)
 %put(12,96,toggle)
 %put(14,96,free)
 jsr Allowed
 bcs +
 %maprow(18,10,2)
 %maprow(22,14,2)
+
 lda !sel
 beq .a
 cmp #$01
 beq .b
 %put(15,12,hfree)
 bra .c
.a
 %put(15,12,htrain)
 bra .c
.b
 %put(15,12,htoggle)
.c
 jmp LowMap
LowMap:                            ; the lower map rows, over two pictures
 jsr Frame
 rep #$20
 lda #$2e00
 ldx.w #!M3+$400
 ldy #$0300
 jsr WaitVRam
 sep #$20
 rts
WaitVRam:                          ; the same as VRam, at the next blank
 sta $40
 stx $42
 sty $0e
 sep #$20
-
 lda.l $004212
 bmi -
-
 lda.l $004212
 bpl -
 rep #$20
 lda $40
 ldx $42
 ldy $0e
 jmp VRam
ClearLow:
 lda #$0a
-
 pha
 ldx #$0001
 ldy #$001e
 jsr Wipe
 pla
 inc
 cmp #$10
 bne -
 rts
Release:
 jsr Allowed
 bcs +
 jsr Buzz
 jmp Stable_menu
+
 jsr Yes
 jsr ClearLow
 %maprow(18,10,0)
 %maprow(22,14,0)
 %put(10,12,sure1)
 %put(11,12,sure2)
 %put(13,112,yes)
 %put(14,112,no)
 jsr LowMap
 lda #$01
 sta !pick
.show
 lda #$68
 sta !cur
 lda !pick
 asl
 asl
 asl
 adc #$a4
 sta !cur+1
-
 jsr StableFrame
 lda !new+1
 bit #$80
 bne .no
 and #$0c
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
 jsr Yes
 ldx #$0025                        ; gone
-
 stz.w !RC,x
 dex
 bpl -
 lda.l $7F010C
 ora #$10
 sta.l $7F010C
 jmp FadeOut
.no
 jsr No
 jmp Stable_menu
Items:                             ; the eight training items with their numbers, text rows 10-13; A = first row
 sta !w8
 stz !cnt+1
.n
 lda !cnt+1
 ldx.w #!n_trn
 jsr WordOf
 lda !cnt+1
 lsr
 clc
 adc !w8
 sta !w7
 ldx #$0018
 lda !cnt+1
 lsr
 bcc +
 ldx #$0094
+
 lda !w7
 jsr Put
 lda !cnt+1
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rItems,x
 sta $40
 stz $41
 ldx $40
 ldy #$0074
 lda !cnt+1
 lsr
 bcc +
 ldy #$00f0
+
 lda !w7
 jsr NumberR
 inc !cnt+1
 lda !cnt+1
 cmp #$08
 bne .n
 rts
Grey:                              ; items that are used up; A = first screen row
 sta !w8
 stz !cnt+1
.n
 lda !cnt+1
 rep #$20
 and #$00ff
 tax
 sep #$20
 stz $0c
 lda.w !rItems,x
 bne +
 lda #$02
 sta $0c
+
 lda !cnt+1
 lsr
 clc
 adc !w8
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 asl
 inc
 sta $0e
 sep #$20
 lda !cnt+1
 lsr
 bcc +
 rep #$20
 lda $0e
 clc
 adc #$0010
 sta $0e
 sep #$20
+
 ldx $0e
 ldy #$000e
 lda $0c
 jsr Colour
 inc !cnt+1
 lda !cnt+1
 cmp #$08
 bne .n
 rts
Move8:                             ; the hand over two columns of four: !pick by the pad; carry = moved
 lda !new+1
 bit #$08
 beq +
 lda !pick
 sec
 sbc #$02
 bra .set
+
 bit #$04
 beq +
 lda !pick
 clc
 adc #$02
 bra .set
+
 bit #$03
 beq .no
 lda !pick
 eor #$01
.set
 and #$07
 sta !pick
 lda #$00
 jsr Sound
 sec
 rts
.no
 clc
 rts
PickItem:
 jsr ClearLow
 %maprow(18,10,0)
 %maprow(22,14,0)
 lda #$0a
 jsr Items
 lda #$12
 jsr Grey
 %put(14,24,pick1)
 stz !pick
 bra .again
.help
 lda #$0f
 ldx #$0001
 ldy #$001e
 jsr Wipe
.again
 lda !pick
 ldx.w #!hwords
 jsr WordOf
 lda #$0f
 ldx #$000c
 jsr Put
 jsr LowMap
 jsr Hand8
-
 jsr StableFrame
 jsr Move8
 bcs .help
 lda !new+1
 bpl +
 jsr No
 jmp Stable_menu
+
 lda !new
 bpl -
 lda !pick
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rItems,x
 bne +
 jsr Buzz
 bra -
+
 jsr Yes
 lda !pick
 sta !item
 jmp PickEra
Hand8:                             ; hand for the grid at screen row 18
 lda !pick
 lsr
 lda #$16
 bcc +
 lda #$92
+
 sta !cur
 lda !pick
 and #$06
 asl
 asl
 adc #$8f
 sta !cur+1
 rts
Visited:                           ; A = era (0 future ... 4 prehistory): carry = the party has been there
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .bits,x
 beq .yes
 and.l $7F010F
 bne .yes
 clc
 rts
.yes
 sec
 rts
.bits
 db $04,$00,$02,$10,$08
PickEra:                           ; from the top: prehistory ... future
 jsr ClearLow
 stz !cnt+1
.n
 lda #$04
 sec
 sbc !cnt+1
 pha
 jsr Visited
 pla
 bcc +
 ldx.w #!erawords
 jsr WordOf
 bra ++
+
 ldy.w #!t_unknown
++
 lda !cnt+1
 clc
 adc #$0a
 ldx #$0070
 jsr Put
 inc !cnt+1
 lda !cnt+1
 cmp #$05
 bne .n
 lda #$03                          ; the present
 sta !pick
.help
 lda #$0f
 ldx #$0001
 ldy #$001e
 jsr Wipe
 lda #$04
 sec
 sbc !pick
 sta !w7
 jsr Visited
 bcc +
 lda !w7
 ldx.w #!herawords
 jsr WordOf
 bra ++
+
 ldy.w #!t_unknown
++
 lda #$0f
 ldx #$000c
 jsr Put
 %maprow(18,10,0)
 %maprow(19,11,0)
 %maprow(20,12,0)
 %maprow(21,13,0)
 %maprow(22,14,0)
 jsr LowMap
 lda #$6e
 sta !cur
 lda !pick
 asl
 asl
 asl
 clc
 adc #$8f
 sta !cur+1
-
 jsr StableFrame
 lda !new+1
 bit #$80
 beq +
 jsr No
 jmp PickItem
+
 bit #$08
 bne .up
 bit #$04
 bne .down
 lda !new
 bpl -
 lda #$04
 sec
 sbc !pick
 sta !w7
 jsr Visited
 bcs +
 jsr Buzz
 bra -
+
 jsr Yes
 lda !item
 rep #$20
 and #$00ff
 tax
 sep #$20
 dec.w !rItems,x
 lda !w7
 jsr Train
 lda.l $7F010C
 ora #$20
 sta.l $7F010C
 jmp FadeOut
.up
 lda !pick
 beq -
 dec !pick
 bra .moved
.down
 lda !pick
 cmp #$04
 bcs -
 inc !pick
.moved
 lda #$00
 jsr Sound
 jmp .help
; ---- training: everything is drawn when the monster leaves
Nine:                              ; A = row -> X = 9 x A
 rep #$20
 and #$00ff
 sta $00
 asl
 asl
 asl
 clc
 adc $00
 tax
 sep #$20
 rts
Train:                             ; A = era, !item
 sta !w7
 asl
 asl
 asl
 asl
 ora !item
 sta.w !rGone
 jsr Stage
 lda !w9
 jsr Nine
 stx $40                           ; by stage
 lda !w7
 jsr Nine
 stx $42                           ; by era
 lda !item
 jsr Nine
 stx $0c                           ; by item
 lda #$14
 jsr Rnd
 sta $0e                           ; HP: 0-19 on top
 stz $0f
 ldx $40
 lda.l !train,x
 jsr .add
 ldx $42
 lda.l !train+36,x
 jsr .add
 ldx $0c
 lda.l !train+81,x
 jsr .add
 ldx $0e
 stx.w !rDHP
 ldy #$0000
.n
 inc $40
 inc $42
 inc $0c
 lda #$00
 cpy #$0007                        ; trust: era and item only
 beq +
 lda #$03
 jsr Rnd
 ldx $40
 clc
 adc.l !train,x
+
 ldx $42
 clc
 adc.l !train+36,x
 ldx $0c
 clc
 adc.l !train+81,x
 sta.w !rDAb,y
 iny
 cpy #$0008
 bne .n
 stz.w !rNext
 lda #$03
 sta.w !rRes
 jsr Evolve
 bcs .done
 jsr Learn
 bcs .done
 jsr Affinity
 bcs .done
 jsr Gift
.done
 lda.w !rTrain
 cmp #$ff
 beq +
 inc.w !rTrain
+
 jsr Seconds                       ; ten minutes from now
 rep #$21
 lda $00
 adc #$0258
 sta.w !rEnd
 sep #$20
 lda $02
 adc #$00
 sta.w !rEnd+2
 lda #$02
 sta.w !rState
 rts
.add                               ; signed A to $0E
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+
 clc
 adc $0e
 sta $0e
 sep #$20
 rts
Stage:                             ; -> !w9 stage, !w10 element, !w11 home era
 lda.w !rForm
 jsr FormX
 lda.l !forms+3,x
 sta !w9
 lda.l !forms+2,x
 sta !w10
 lda.l !forms+9,x
 sta !w11
 rts
Chance:                            ; A = in a hundred, 35 more with Feral Wrath: carry = yes
 sta $0e
 lda !item
 cmp #$07
 bne +
 lda $0e
 clc
 adc #$23
 sta $0e
+
Chance2:
 lda #$64
 jsr Rnd
 cmp $0e
 bcs .no
 sec
 rts
.no
 clc
 rts
Five:                              ; X = element x 5 + era
 lda !w10
 asl
 asl
 clc
 adc !w10
 clc
 adc !w7
 rep #$20
 and #$00ff
 tax
 sep #$20
 rts
Evolve:
 lda !w9
 bne .one
 ldx #$0005
 lda #$1e
 jsr .wins
 bcc .no
 jsr Five
 lda.l !evolve,x
 bra .new
.one
 cmp #$01
 bne .two
 ldx #$000f
 lda #$14
 jsr .wins
 bcc .no
 jsr Five
 lda.l !evolve+20,x
.new
 sta.w !rNext
 lda #$09
 sta.w !rRes
 sec
 rts
.two
 cmp #$02
 bne .three
 ldx #$001e
 lda #$14
 jsr .wins
 bcc +
 lda !w7
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !evolve+40,x
 bra .new
+
 lda #$14
 jsr .early
 bcc .no
 jsr Five
 lda.l !evolve+45,x
 bra .old
.three
 lda #$0a
 jsr .early
 bcc .no
 lda #$04
 jsr Rnd
 sta !w10
 jsr Five
 lda.l !evolve+65,x
.old
 sta.w !rNext
 lda #$0a
 sta.w !rRes
 sec
 rts
.no
 clc
 rts
.wins                              ; X = wins needed, A = chance
 pha
 stx $0c
 rep #$20
 lda.w !rWins
 cmp $0c
 sep #$20
 pla
 bcc .no
 jmp Chance
.early                             ; tired or beaten, in its home era
 pha
 lda.w !rTrain
 cmp #$0f
 bcs +
 lda.w !rLost
 cmp #$05
 bcc .pno
+
 lda !w11
 cmp !w7
 bne .pno
 pla
 jmp Chance
.pno
 pla
 clc
 rts
Learn:                             ; items 1-4 teach a tech of kind 0-3
 lda !item
 beq .no
 cmp #$05
 bcs .no
 lda !w7
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l .odds,x
 sta $0e
 jsr Chance2
 bcc .no
 ldx #$0002                        ; one of that kind is enough
-
 lda.w !rTec,x
 cmp !item
 beq .no
 dex
 bpl -
 ldx #$0000                        ; an empty place, or any
-
 lda.w !rTec,x
 beq .put
 inx
 cpx #$0003
 bne -
 lda #$03
 jsr Rnd
 rep #$20
 and #$00ff
 tax
 sep #$20
.put
 txa
 asl
 asl
 asl
 asl
 ora !item
 sta.w !rNewT
 lda #$04
 sta.w !rRes
 sec
 rts
.no
 clc
 rts
.odds
 db 5,35,35,50,5
Affinity:
 lda !w9
 cmp #$03
 beq .no
 lda !item
 beq .no
 cmp #$05
 bcs .no
 dec
 cmp !w10
 beq .no
 bcc +
 dec                               ; its place among the other three
+
 sta $0c
 lda !w9                           ; one in ten, 15 in a hundred at stage 2
 cmp #$02
 lda #$0a
 bcc +
 lda #$0f
+
 sta $0e
 jsr Chance2
 bcc .no
 lda !w9                       ; stage x 60 + element x 15 + era x 3 + place
 asl
 asl
 clc
 adc !w10
 sta $00
 asl
 asl
 asl
 asl
 sec
 sbc $00
 clc
 adc !w7
 adc !w7
 adc !w7
 adc $0c
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !affinity,x
 sta.w !rNext
 jsr FormX
 lda.l !forms+2,x
 clc
 adc #$05
 sta.w !rRes
 sec
 rts
.no
 clc
 rts
Gift:
 lda !w9
 asl
 asl
 clc
 adc !w9
 clc
 adc !w7
 jsr FromList
 bcc +
 lda #$0b
 sta.w !rRes
+
 rts
FromList:                          ; A = list: draws -> !rGift, !rGiftT; carry = something
 rep #$20
 and #$00ff
 asl
 tax
 lda.l !lists,x
 tax
 sep #$20
 lda #$64
 jsr Rnd
 sta $0e
.n
 lda.l !lists,x
 beq .none
 sta $0f
 lda $0e
 cmp $0f
 bcc .this
 sbc $0f
 sta $0e
 inx
 inx
 inx
 bra .n
.this
 lda.l !lists+1,x
 sta.w !rGift
 lda.l !lists+2,x
 sta.w !rGiftT
 sec
 rts
.none
 clc
 rts
; ==== the merchant ====
Shop:
 jsr ClearMaps
 %window(0,0,32,5)
 %window(0,5,32,20)
 %window(0,25,32,3)
 %maprow(2,1,0)
!i = 0
while !i < 8
 %maprow(7+(!i*2),!i+2,0)
!i #= !i+1
endwhile
 %maprow(26,15,0)
 stz !mode
 stz !pick
 jsr .texts
 jsr SendAll
 jsr FadeIn
.again
 lda #$01
 sta !page
 lda #$16
 sta !cur
 lda !pick
 asl
 asl
 asl
 asl
 adc #$37
 sta !cur+1
 lda #$0f
 ldx #$0001
 ldy #$001e
 jsr Wipe
 lda !pick
 ldx.w #!duelwords
 jsr WordOf
 lda #$0f
 ldx #$000c
 jsr Put
-
 jsr Frame
 lda !new+1
 bit #$80
 beq +
 jsr No
 jmp FadeOut
+
 bit #$08
 bne .up
 bit #$04
 bne .down
 bit #$43                          ; Y, left, right: buying or selling
 bne .turn
 lda !new
 bpl -
 jmp .deal
.up
 lda !pick
 dec
 bra .set
.down
 lda !pick
 inc
.set
 and #$07
 sta !pick
 lda #$00
 jsr Sound
 bra .again
.turn
 lda !mode
 eor #$01
 sta !mode
 jsr Yes
 jsr .texts
 bra .again
.price                             ; X = item x 2 -> $40 (half when sold)
 rep #$20
 lda.l !prices,x
 sta $40
 sep #$20
 lda !mode
 beq +
 lsr $41
 ror $40
+
 rts
.deal
 lda !pick
 rep #$20
 and #$00ff
 asl
 tax
 sep #$20
 jsr .price
 lda !pick
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda !mode
 bne .sell
 lda.w !rItems,x
 cmp #$63
 bcs .bad
 lda.l $7e2c55
 bne +
 rep #$20
 lda.l $7e2c53
 cmp $40
 sep #$20
 bcc .bad
+
 inc.w !rItems,x
 rep #$20
 lda.l $7e2c53
 sec
 sbc $40
 sta.l $7e2c53
 sep #$20
 lda.l $7e2c55
 sbc #$00
 sta.l $7e2c55
 bra .done
.sell
 lda.w !rItems,x
 beq .bad
 dec.w !rItems,x
 rep #$21
 lda.l $7e2c53
 adc $40
 sta.l $7e2c53
 sep #$20
 lda.l $7e2c55
 adc #$00
 sta.l $7e2c55
.done
 lda #$b0
 jsr Sound
 jsr .texts
 jmp .again
.bad
 jsr Buzz
 jmp .again
.texts
 lda #$01
-
 pha
 ldx #$0001
 ldy #$001e
 jsr Wipe
 pla
 inc
 cmp #$0a
 bne -
 lda !mode
 bne +
 %put(1,16,buy)
 bra ++
+
 %put(1,16,sell)
++
 %put(1,120,funds)
 ldy #$00e4
 jsr Gold
 %put(1,232,g)
 stz !cnt+1
.n
 lda !cnt+1
 ldx.w #!n_trn
 jsr WordOf
 lda !cnt+1
 clc
 adc #$02
 ldx #$0018
 jsr Put
 lda !cnt+1
 rep #$20
 and #$00ff
 asl
 tax
 sep #$20
 jsr .price
 ldx $40
 ldy #$00a8
 lda !cnt+1
 clc
 adc #$02
 jsr NumberR
 lda !cnt+1
 clc
 adc #$02
 ldx #$00ac
 ldy.w #!t_g
 jsr Put
 lda !cnt+1
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.w !rItems,x
 sta $40
 stz $41
 ldx $40
 ldy #$00e4
 lda !cnt+1
 clc
 adc #$02
 jsr NumberR
 inc !cnt+1
 lda !cnt+1
 cmp #$08
 bne .n
 rts
Gold:                              ; Y = right edge, text row 1: up to 9,999,999
 sty $70
 rep #$20                          ; / 1000
 lda.l $7e2c53
 sta $40
 lda.l $7e2c55
 and #$00ff
 sta $42
 lda #$0000
 ldx #$0020
.div
 asl $40
 rol $42
 rol
 cmp #$03e8
 bcc +
 sbc #$03e8
 inc $40
+
 dex
 bne .div
 sta $72
 sep #$20
 ldx $40
 bne +
 ldx $72
 ldy $70
 lda #$01
 jmp NumberR
+
 phx
 lda #$03
 sta $74
.three                             ; the last three digits, zeros too
 rep #$20
 lda $72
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
 rep #$20
 lda.l $004214
 sta $72
 lda.l $004216
 tax
 ldy $70
 tya
 sec
 sbc #$0006
 sta $70
 sep #$20
 lda #$01
 jsr NumberR
 dec $74
 bne .three
 plx
 ldy $70
 lda #$01
 jmp NumberR
incsrc "arena3.asm"
