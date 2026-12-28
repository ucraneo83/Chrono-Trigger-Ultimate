; Native Arena of the Ages. A8 X16, D=0, NMI and HDMA off during the arena.
; $00 element $01 wins $02..06 speed magic attack vitality defense
; $07 era $08 creature $09 enemy $0a entry $0b selection
; $10 hp $11 max $12 enemy hp $13 energy $14 potion $15 turn
; $16 block $17 power $18 incoming $19 page $1a second shown
; $1b hero x $1c hero y $1d foe x $1e foe y $1f idle clock
; $20..21 previous pad $22..23 edges $24..2f tmp
org $E4DE00
Arena09:
 php
 clc
 bra +
ArenaFromFile:
 php
 sec
+
 phd
 phb
 phx
 phy
 rep #$30
 lda #$0000
 tcd
 sep #$20
 pha
 plb
 ldx #$005f
-
 lda $00,x
 pha
 stz $00,x
 dex
 bpl -
 jsr LoadGold
 lda #$27
 sta $0b
 jsl Backup09
.new
 lda #$01
 sta $2105
 stz $210b
 sta $4200
 stz $210d
 stz $210d
 lda #$ff
 sta $210e
 stz $210e
 lda #$43
 sta $2101
 lda #$11
 sta $212c
 lda #$ff
 sta $20
 sta $21
 jsl Load22
 bcc Pick
.old
 jsr LoadBag
 lda.l $7F0026
 pha
 and #$03
 sta $00
 pla
 lsr
 lsr
 and #$03
 sta $02
 lda.l $7F002F
 and #$03
 sta $03
 lda.l $7F002F
 lsr
 lsr
 and #$03
 sta $04
 lda.l $7F0030
 and #$03
 sta $05
 lda.l $7F0030
 lsr
 lsr
 and #$03
 sta $06
 jmp Home
Pick:
 lda $00
 sta $08
 clc
 adc #$10
 jsr Single
.wait
 jsr Poll
 lda $23
 bit #$80
 beq +
 jmp Leave
+
 and #$03
 beq .button
 cmp #$02
 bne +
 dec $00
 dec $00
+
 inc $00
 lda $00
 and #$03
 sta $00
 bra Pick
.button
 lda $22
 bpl .wait
 lda $00
 jsr I8
 lda.l Initial,x
 jsr I8
 inc $02,x
Home:
 jsr State
 lda $0a
 clc
 adc #$20
 ldx #$00c8
 jsr PrizeScreen
 jsr Pair
.wait
 jsr Poll
 jsr Choose21
 bcs Home
 lda $23
 bpl +
 jmp Leave
+
 bit #$40
 beq +
 stz $37
 jsr Supply
 jmp Home
+
 lda $22
 bit #$40
 bne Training
 bpl .wait
 jmp Battle
Initial:
 db $02,$03,$00,$01
Training:
 lda $07
 clc
 adc #$50
 jsr Single
 jsr Rating
.wait
 jsr Poll
 lda $23
 bmi Home
 bit #$40
 beq +
 jsr PickClass22
 bcc Training
 jmp Home
+
 and #$03
 beq .check
 cmp #$02
 bne .right
 dec $07
 bpl Training
 lda #$04
 sta $07
 bra Training
.right
 inc $07
 lda $07
 cmp #$05
 bcc Training
 stz $07
 bra Training
.check
 lda $22
 bpl .wait
 lda $07
 jsr I8
 lda $02,x
 cmp #$03
 bcs .wait
 inc $02,x
 jsr State
 jsr Rating
 jsr Jump
 bra .wait
Battle:
 stz $3a
 lda $05
 asl
 clc
 adc $05
 asl
 sta $11
 lda $01
 asl
 asl
 clc
 adc $11
 adc #$20
 sta $10
 sta $11
 lda $01
 jsr I8
 jsr Rival21
 sta $12
 lda $02
 sta $13
 jsl Boost22
 lda #$01
 sta $14
 stz $15
 lda $0a
 clc
 adc #$60
 jsr Pair
.next
 jsr Hud
.wait
 jsr Poll
 lda $23
 bit #$20
 beq +
 jmp Home
+
 stz $16
 lda $22
 bit #$20
 beq +
 lda #$08
 sta $37
 jsr Supply
 cmp #$02
 beq .strike
 cmp #$01
 bne .next
 jmp .counter
+
 lda $22
 bmi .hit
 bit #$40
 bne .tech
 lda $23
 bit #$40
 bne .cover
 bpl .wait
 lda $14
 beq .wait
 lda $10
 cmp $11
 beq .wait
 stz $14
 clc
 adc #$16
 cmp $11
 bcc +
 lda $11
+
 sta $10
 jsr Jump
 bra .counter
.cover
 jsr Charge
 lda #$0e
 sta $16
 bra .counter
.tech
 lda $13
 cmp #$03
 bcc .wait
 stz $13
 lda #$01
 sta $28
 lda $00
 sta $3f
 lda $03
 asl
 clc
 adc $01
 asl
 adc #$10
 sta $17
 jsr Tech22
 jsr Jump
 bra .strike
.hit
 stz $28
 jsr Charge
 lda $04
 asl
 clc
 adc $01
 adc #$06
 jsl Attack22
 jsr Strength16
 sta $17
.strike
 jsr Dash
 lda $12
 sec
 sbc $17
 bcc Victory
 beq Victory
 sta $12
.counter
 jsr Hud
 jsr Counter21
 sec
 sbc $06
 sec
 sbc $16
 bcs +
 lda #$00
+
 jsl Defend22
 jsr Protect16
 sta $18
 jsr Counter
 lda $10
 sec
 sbc $18
 bcc Loss
 beq Loss
 sta $10
 jmp .next
Loss:
 lda #$ad
 jsr Single
-
 jsr Poll
 lda $23
 bmi +
 lda $22
 bpl -
+
 jmp Home
Victory:
 lda $0a
 clc
 adc #$88
 ldx #$00dc
 jsr PrizeScreen
 pha
 lda $01
 cmp #$08
 bcc .initial
 lda $30
 clc
 adc #$e9
 inc $30
 pha
 lda $30
 cmp #$06
 bcc +
 stz $30
+
 pla
 bra .grant
.initial
 inc $01
 lda $01
 ora #$e0
.grant
 sta.l $7F003C
+
 jsr State
 pla
 jsr Single
 jsr Jump
-
 jsr Poll
 lda $22
 bpl -
 jmp Leave
RivalHP:
 db 20,31,43,55,69,81,92,99,99
Charge:
 lda $13
 cmp #$03
 bcs +
 inc $13
+
 rts
I8:
 rep #$20
 and #$00ff
 tax
 sep #$20
 rts

; BG1 896 tiles, digits and marker tiles, map, then CGRAM.
Single:
 stz $1a
 ldx #$0060
 stx $1b
 bra DrawPage
Pair:
 pha
 lda #$01
 sta $1a
 pla
 ldx #$0020
 stx $1b
DrawPage:
 sta $19
 lda #$e8
 sta $27
 lda #$80
 sta $2100
 lda #$3e
 sta $1c
 sta $1e
 lda #$a0
 sta $1d
 lda $19
 jsr Template22
 jsl Panel09
 jsl Hero22
 jsl Render21
 stz $2102
 stz $2103
 ldx #$0080
-
 stz $2104
 lda #$e0
 sta $2104
 stz $2104
 stz $2104
 dex
 bne -
 lda $1a
 beq .one
 lda #$0a
 bra .size
.one
 lda #$06
.size
 sta $2104
 ldx #$001f
-
 stz $2104
 dex
 bne -
 jsr Position
 jsr Sync
 lda #$0f
 sta $2100
 rts
Position:
 stz $2102
 stz $2103
 lda $1b
 sta $2104
 lda $1c
 sta $2104
 lda $1f
 and #$10
 lsr
 sta $2104
 lda #$30
 sta $2104
 lda $1d
 sta $2104
 lda $1a
 beq +
 lda $1e
 bra ++
+
 lda #$e0
++
 sta $2104
 jsr Pose21
 sta $2104
 ; Two small particles, following the two large fighters in OAM.
 lda $26
 sta $2104
 lda $27
 sta $2104
 lda #$88
 sta $2104
 lda #$34
 sta $2104
 lda $26
 clc
 adc #$09
 sta $2104
 lda $27
 sec
 sbc #$08
 sta $2104
 lda #$89
 sta $2104
 lda #$34
 sta $2104
 stz $2102
 stz $2103
 rts
Sync:
 bit $4212
 bmi Sync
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
Poll:
 jsr Sync
 inc $1f
 lda $1f
 and #$10
 beq +
 lda #$02
+
 clc
 adc #$3d
 sta $1c
 eor #$02
 sta $1e
 jsr Position
 rep #$20
 lda $4218
 tay
 eor $20
 and $4218
 sty $20
 sta $22
 sep #$20
 rts
; Digit tiles at 0380. Color bank 3. Display both HP values without division registers.
Digits:
 stx $2116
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
 tya
 ora #$80
 sta $2118
 lda #$0f
 sta $2119
 pla
 ora #$80
 sta $2118
 lda #$0f
 sta $2119
 rts
Marks:
 stx $2116
 sta $24
 ldy #$0000
-
 tya
 cmp $24
 bcc +
 lda #$a1
 bra ++
+
 lda #$a0
++
 sta $2118
 lda #$0f
 sta $2119
 iny
 cpy #$0003
 bne -
 rts
Hud:
 jsr Sync
 jsr Warning21
 ldx #$7cc4
 lda $10
 jsr Digits
 ldx #$7cd4
 lda $12
 jsr Digits
 ldx #$7e87
 lda $13
 jsr Marks
 ldx #$7e91
 stx $2116
 lda $14
 beq +
 lda #$9e
 bra ++
+
 lda #$a1
++
 sta $2118
 lda #$0f
 sta $2119
 ldx #$7e9a
 lda $15
 inc
 jsr Marks
 jmp BuffIcons16
Jump:
 ldy #$0000
-
 jsr Sync
 tyx
 lda.l JumpY,x
 sta $1c
 jsr Position
 iny
 cpy #$0010
 bne -
 rts
JumpY:
 db 61,58,55,52,50,48,47,47,47,47,48,50,52,55,58,62
Dash:
 stz $25
 bra Strike
Counter:
 jsr Cast21
 lda #$01
 sta $25
Strike:
 jsr CastColor16
 ldy #$0000
-
 jsr Sync
 tyx
 lda $25
 beq .left
 lda #$a0
 sec
 sbc.l StepX,x
 sta $1d
 lda.l Shake,x
 clc
 adc #$20
 sta $1b
 bra .ready
.left
 lda.l StepX,x
 clc
 adc #$20
 sta $1b
 lda #$a0
 sec
 sbc.l Shake,x
 sta $1d
.ready
 lda #$e8
 sta $27
 cpx #$0008
 bcs .contact
 lda $28
 beq .place
 jsr Weapon21
 sta $26
 lda #$5f
 sta $27
 bra .place
.contact
 cpx #$000f
 bcs .place
 lda $25
 beq .right
 lda #$43
 bra .spark
.right
 lda #$af
.spark
 clc
 adc.l Shake,x
 sta $26
 txa
 asl
 eor #$ff
 clc
 adc #$78
 sta $27
.place
 jsr Position
 iny
 cpy #$0014
 bne -
 rts
StepX:
 db 0,3,10,19,30,44,60,76,86,88,88,76,62,48,35,24,15,8,3,0
Shake:
 db 0,0,0,0,0,0,0,0,0,6,2,5,1,4,0,2,0,0,0,0
Leave:
 jsr StoreGold
 lda #$80
 sta $2100
 jsl Restore09
 stz $4200
 stz $2101
 stz $212c
 stz $2102
 stz $2103
 ldx #$0000
-
 pla
 sta $00,x
 inx
 cpx #$0060
 bne -
 ply
 plx
 plb
 pld
 plp
 rtl
assert pc() <= $E4E400



org $E4E9C0
Rating:
 lda $07
 jsr I8
 lda $02,x
 ldx #$7e93
 jmp Marks
State:
 lda $02
 asl
 asl
 ora $00
 ora #$a0
 sta.l $7F0026
 lda $32
 and #$f0
 ora $01
 sta.l $7F0027
 lda $04
 asl
 asl
 ora $03
 sta $31
 lda $30
 asl
 asl
 asl
 asl
 ora $31
 sta.l $7F002F
 lda $32
 asl
 asl
 asl
 asl
 sta $31
 lda $06
 asl
 asl
 ora $05
 ora $31
 sta.l $7F0030
 jsl Save22
 lda $01
 cmp #$08
 bcc +
 lda #$07
+
 pha
 clc
 adc #$10
 sta $09
 pla
 and #$06
 asl
 ora $00
 sta $08
 lda $01
 asl
 asl
 ora $00
 sta $0a
 rts

PrizeScreen:
 pha
 lda $01
 cmp #$08
 bne .old
 lda $30
 beq .old
 pla
 txa
 sta $31
 lda $30
 dec
 asl
 asl
 ora $00
 clc
 adc $31
 rts
.old
 pla
 rts
assert pc() <= $E4EA80
