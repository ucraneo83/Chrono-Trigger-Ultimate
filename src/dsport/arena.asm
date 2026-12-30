; The Arena of the Ages by the DS's rules (docs/ARENA.md). Opened by script command C8 with 04 (stable: abilities,
; training), 06 (prize match), 0A (merchant) in place of the game's menu, whose work memory ($7E2E00-7EFF) it uses;
; the field comes back as after a menu. Data: arena.py, arenafx.py.
exhirom
!TB = $3000        ; text: 16 rows of 32 tiles, 2 bits a dot
!SLOTOF = $5000    ; block number -> its place in video memory + 1
!SLOTUSE = $5D00   ; place -> frame in which it was last needed
!SLOTID = $5C00    ; place -> block number
!STILE = $5B00     ; place -> tile number
!OAM = $5E00
!XHI = $6020
!OB = $6100        ; 24 sprites of $30 bytes
!OBEND = $6580
!FT = $6580        ; the two fighters, $30 bytes each
!RC = $6600        ; the monster (saved)
!STR = $6680
!M3 = $6800
!M2 = $7000
!PB = $7800
!SAVA = $7F01B2    ; 27 bytes
!SAVB = $7F01D4    ; 11
!SAVC = $7F01E1    ; 11
; ---- the monster's record
!rForm = !RC+0
!rNext = !RC+1
!rState = !RC+2    ; 0 at home, 2 training, 12 won, 13 lost (shown once)
!rRes = !RC+3      ; result of the training: 3 changed, 4 tech, 5-8 element, 9 new form, 10 back to an early one, 11 gift
!rWins = !RC+4
!rRow = !RC+6
!rLost = !RC+8
!rTrain = !RC+9
!rHP = !RC+10
!rAb = !RC+12
!rTec = !RC+20     ; kinds + 1
!rNewT = !RC+23    ; kind + 1, place in the upper half
!rGift = !RC+24
!rGiftT = !RC+25
!rGone = !RC+26    ; item, era in the upper half
!rDHP = !RC+27
!rDAb = !RC+29
!rItems = !RC+38
!rEnd = !RC+46
; ---- a sprite
!oOn = $00
!oSet = $01
!oAnim = $02
!oLoop = $03
!oPtr = $04
!oTick = $06
!oFlip = $07
!oXf = $08
!oX = $09
!oYf = $0B
!oY = $0C
!oVX = $0E
!oVY = $10
!oShown = $12
!oWant = $14
!oAttr = $16
!oPath = $17
!oAng = $18
!oSpd = $1A
!oRad = $1C
!oLife = $1E
!oWait = $20
!oMove = $22
!oShrink = $24
!oStart = $25
!oDY = $27
!oLayer = $29      ; 0 before the fighters, 1 a fighter, 2 behind them
!oDX = $2A
!oDone = $2C
; ---- a fighter
!fForm = $00
!fSet = $01
!fElem = $02
!fKnown = $03
!fHP = $04
!fMax = $06
!fAb = $08         ; strength, speed, evasion, magic defense, accuracy, magic, stamina, trust
!fState = $10
!fCount = $11      ; three
!fFx = $14         ; 2 Hawk Talon, 3 Shield Cloak, 4 Feral Wrath
!fFxT = $15
!fHeld = $16
!fRow = $17
!fGauge = $18
!fLimit = $1A
!fHome = $1C
!fLevel = $1D      ; -2 to 2
!fPal = $1E
!fWait = $20
!fShownHP = $22
; ---- direct page
!fr = $10
!pad = $12
!new = $14
!qn = $16
!sp = $18          ; string, 24 bits
!tx = $1C
!tr = $1E
!on = $20
!hand = $22
!rng = $24
!mq = $26          ; map parts waiting
!pald = $27
!bright = $28
!flash = $29
!ins = $2A         ; two inserted strings, 24 bits each
!insn = $30
!num = $32
!rowd = $C0        ; 16 rows to send
!a = $44           ; arithmetic
!cur = $4C
!cnt = $4E
!what = $50
!side = $51
!act = $52
!dmg = $54
!miss = $56
!crit = $57
!used = $58
!item = $59
!t = $5A
!ev = $5C
!ax = $5E          ; 16.8
!ay = $61
!aw = $64
!vx = $66
!vy = $68
!vw = $6A
!ja = $6C
!js = $6E
!jn = $34          ; a new move: take the height of its own jump at the first step
!mt = $70
!d = $72
!phase = $74
!wt = $76
!page = $78
!heal = $7A
!digx = $7B
!digy = $7D
!digt = $7F
!Q = $80           ; blocks to send: number, place
!QMAX = 40
macro lbeq(to)
 bne ?s
 jmp <to>
?s:
endmacro
macro lbne(to)
 beq ?s
 jmp <to>
?s:
endmacro
macro lbcs(to)
 bcc ?s
 jmp <to>
?s:
endmacro
macro lbcc(to)
 bcs ?s
 jmp <to>
?s:
endmacro
macro lbpl(to)
 bmi ?s
 jmp <to>
?s:
endmacro
macro lbmi(to)
 bpl ?s
 jmp <to>
?s:
endmacro
org !code
; ==== in and out ====
MenuPick:                          ; at $C00CF2, instead of LDA $25 / BEQ: which menu does the script want?
 lda $25
 beq .save
 cmp #$0c
 bcs .old
 bit #$01
 bne .old
 cmp #$04
 bcc .old
 jsl ArenaScreen
 lda.l $7E6400                     ; a gift or prize goes into the bag
 beq +
 lda.l $7E6401
 tay
 lda #$01
 jsl $C18003
+
 jml $C00D1C
.old
 lda $25
 jml $C00CF6
.save
 jml $C00D04
ArenaScreen:
 php
 phb
 phd
 rep #$30
 and #$00ff
 pha
 lda #$0000
 tcd
 sep #$20
 pea $7e7e
 plb
 plb
 jsr Setup
 jsr Load
 rep #$20
 pla
 sep #$20
 cmp #$06
 bne +
 jsr Battle
 bra .out
+
 cmp #$0a
 bne +
 jsr Shop
 bra .out
+
 cmp #$04
 bne .out
 jsr Stable
.out
 jsr Store
 lda #$80
 sta.l $002100
 lda #$00
 sta.l $004200
 sta.l $00420c
 sta.l $002131
 rep #$30
 pld
 plb
 plp
 rtl
Load:                              ; saved bytes -> record
 rep #$20
 ldx #$0000
-
 lda.l !SAVA,x
 sta.w !RC,x
 inx
 inx
 cpx #$001a
 bne -
 sep #$20
 lda.l !SAVA+26
 sta.w !RC+26
 ldx #$000a
-
 lda.l !SAVB,x
 sta.w !RC+27,x
 lda.l !SAVC,x
 sta.w !RC+38,x
 dex
 bpl -
 rts
Store:
 ldx #$001a
-
 lda.w !RC,x
 sta.l !SAVA,x
 dex
 bpl -
 ldx #$000a
-
 lda.w !RC+27,x
 sta.l !SAVB,x
 lda.w !RC+38,x
 sta.l !SAVC,x
 dex
 bpl -
FormVar:                           ; the script's variable 0B: form + 64 x stage
 lda.w !rForm
 beq +
 jsr FormX
 lda.l !forms+3,x
 lsr
 ror
 ror
 ora.w !rForm
+
 sta.l $7F010B
 rts
FormX:                             ; A = form -> X = 10 x (form - 1)
 rep #$20
 and #$00ff
 dec
 sta $00
 asl
 asl
 adc $00
 asl
 tax
 lda #$0000
 sep #$20
 rts
; ==== script command FD: 00 look at the clock, 01 back to the title screen, 10-17 a training item, 20 the hall's sprite colours, 30-3B a quest item for the next message ====
CommandEntry:                      ; Y = the command in the script
 tyx
 inx
 lda.l $7F2001,x
 stx $C7
 jsl Command
 ldx $C7
 inx                               ; the next command
 rtl
Command:                           ; A = its number; carry clear = go on with the script in the next picture
 cmp #$30
 bcc +
 jsl $7CCF00                        ; 30-3B: the quest item a message is about to name (QuestSaid, first in quest.asm)
 sec
 rtl
+
 cmp #$20
 bcc +
 jsr Rows
 clc
 rtl
+
 jsr .now
 sec
 rtl
.now
 cmp #$10
 bcs .item
 cmp #$01
 beq .reset
 php
 phb
 phd
 rep #$30
 lda #$0000
 tcd
 sep #$20
 pea $7e7e
 plb
 plb
 rep #$20                          ; the hall's own small beasts (stable.py): tables of graphics and frames
 lda.l !hallptr
 sta.l $7E01AF
 clc
 adc #$0300
 sta.l $7E01B2
 sep #$20
 lda.l !hallptr+2
 sta.l $7E01B1
 sta.l $7E01B4
 jsr Keep
 jsr FieldLook
 jsr GiveBack
 sep #$20
 lda.l $7F010B                     ; no monster and already introduced (one was just set free): walking is allowed, loading the hall forbade it
 bne +
 lda.l $7F010C
 and #$01
 beq +
 lda #$01
 sta.l $7E011F
+
 rep #$30
 pld
 plb
 plp
 rts
.item
 phx
 and #$07
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l !SAVC,x
 cmp #$63
 bcs +
 inc
 sta.l !SAVC,x
+
 plx
 rts
.reset
 sei
 lda #$00
 sta.l $004200
 sta.l $00420c
 lda #$80
 sta.l $002100
 lda #$00                          ; no choice kept in the file screen; past v0.36's start ($C0FF03), which would play the opening film again
 sta.l $7fffc0
 jml $FDC000
Keep:                              ; the sixteen scratch bytes at 0 belong to the field: onto the stack, under the return address
 rep #$20
 pla
 sta.l $7F03F0
 ldx #$000e
-
 lda $00,x
 pha
 dex
 dex
 bpl -
 bra GiveBack_back
GiveBack:
 rep #$20
 pla
 sta.l $7F03F0
 ldx #$0000
-
 pla
 sta $00,x
 inx
 inx
 cpx #$0010
 bne -
.back
 lda.l $7F03F0
 pha
 sep #$20
 rts
; ---- colour rows in the hall: the DS has sixteen for its sprites, the SNES eight, of which the engine gives five to
; people and beasts, for good, when they come into view. Here all eight go to whoever is seen, anew in every picture.
!rows = $7F03E0                    ; script memory no command of this room uses: the colours (word) in each row
Rows:
 php
 phb
 phd
 rep #$30
 lda #$0000
 tcd
 sep #$20
 pea $7f7f
 plb
 plb
 jsr Keep
 stz $00                           ; rows needed now, as bits
 ldx #$0000
.seen
 jsr .visible
 bcc .next
 jsr .find
 bcs .next
 jsr .bit
 tsb $00
.next
 inx
 inx
 cpx #$0040
 bne .seen
 ldx #$0000                        ; the others take rows nobody needs
.new
 jsr .visible
 bcc .next2
 jsr .find
 bcc .has
 ldy #$0000
-
 jsr .bit
 and $00
 beq .take
 iny
 cpy #$0008
 bne -
 bra .next2                        ; none left: as the engine decided
.take
 jsr .bit
 tsb $00
 rep #$20
 tya
 asl
 tay
 lda.l $7e1400,x
 sta.w !rows,y
 tya
 lsr
 tay
 sep #$20
.has
 tya
 asl
 cmp.l $7e0f81,x
 beq .next2
 sta.l $7e0f81,x
 lda #$ff                          ; and draw it anew, even if it stands still
 sta.l $7e0f01,x
.next2
 inx
 inx
 cpx #$0040
 bne .new
 ldy #$0000                        ; the colours of the rows in use, both copies
.row
 jsr .bit
 and $00
 beq .skip
 phy
 rep #$20
 tya
 asl
 tay
 lda.w !rows,y
 tax
 tya
 asl
 asl
 asl
 asl
 clc
 adc #$2102
 tay
 phx
 phy
 jsr .copy
 pla
 clc
 adc #$0200
 tay
 plx
 jsr .copy
 sep #$20
 ply
.skip
 iny
 cpy #$0008
 bne .row
 jsr GiveBack
 rep #$30
 pld
 plb
 plp
 rts
.copy                              ; 24 bytes from X to Y in bank 7E; the DS's own colours (E000 and up) lie in our bank
 phb
 lda #$0017
 cpx #$e000
 bcs +
 mvn $7e,$e4
 plb
 rts
+
 db $54,$7e,$7d
 plb
 rts
.bit                               ; Y = row -> its bit
 phx
 tyx
 lda.l .bits,x
 plx
 rts
.bits
 db $01,$02,$04,$08,$10,$20,$40,$80
.visible                           ; X = object x 2: carry = it has a picture and is shown, near the screen
 lda.l $7e1100,x
 %lbmi(.no)
 cmp #$07
 %lbeq(.no)
 lda.l $7e1a81,x
 cmp #$01
 bne .no
 lda.l $7e1801,x                   ; inside the picture, two tiles of 8 dots around it?
 asl
 sta $08
 lda.l $7e1d0a
 sec
 sbc #$02
 bpl +
 lda #$00
+
 cmp $08
 beq +
 bcs .no
+
 lda.l $7e1d0c
 clc
 adc #$02
 cmp $08
 bcc .no
 lda.l $7e1881,x
 asl
 sta $08
 lda.l $7e1d0e
 bpl +
 lda #$00
+
 cmp $08
 beq +
 bcs .no
+
 lda.l $7e1d10                     ; (places are at the feet: three tiles below the edge a small one still shows its head)
 clc
 adc #$03
 cmp $08
 bcc .no
 lda.l $7e1100,x                   ; those who follow the leader and stand behind him are not seen
 beq .yes
 cmp #$03
 bcs .yes
 rep #$20
 lda.l $7e1800,x
 sec
 sbc.l $7e1802
 clc
 adc #$0080
 cmp #$0101
 bcs .yes
 lda.l $7e1880,x
 sec
 sbc.l $7e1882
 clc
 adc #$0080
 cmp #$0101
 bcs .yes
 sep #$20
 bra .no
.yes
 sep #$21
 rts
.no
 clc
 rts
.find                              ; Y = the row with this object's colours; carry = none
 ldy #$0000
 rep #$20
-
 lda.l $7e1400,x
 cmp.w !rows,y
 beq .this
 iny
 iny
 cpy #$0010
 bne -
 sep #$21
 rts
.this
 tya
 lsr
 tay
 sep #$20
 clc
 rts
FieldLook:                         ; has the monster come back? then the script's variables say so
 lda.l !SAVA+0
 beq .none
 lda.l !SAVA+2
 cmp #$02
 bne .here
 jsr Seconds
 lda.b $02
 cmp.l !SAVC+10
 bne +
 rep #$20
 lda.b $00
 cmp.l !SAVC+8
 sep #$20
+
 bcc .away
 lda.l !SAVA+1                     ; the new form shows already
 bne +
 lda.l !SAVA+0
+
 pha
 jsr FormX
 lda.l !forms+3,x
 lsr
 ror
 ror
 ora $01,s
 sta.l $7F010B
 pla
 lda.l $7F010C
 ora #$80
 sta.l $7F010C
 rts
.here
 lda.l !SAVA+0
 pha
 jsr FormX
 lda.l !forms+3,x
 lsr
 ror
 ror
 ora $01,s
 sta.l $7F010B
 pla
.away
 rts
.none
 lda #$00
 sta.l $7F010B
 rts
Seconds:                           ; the play time in seconds -> $00-$02
 lda.l $7e0404
 sta.l $004202
 lda #$0a
 sta.l $004203
 nop
 nop
 nop
 lda.l $004216
 clc
 adc.l $7e0403                     ; hours
 sta.l $004202
 lda #$3c
 sta.l $004203
 rep #$20
 lda.l $7e0402
 and #$00ff
 clc
 adc.l $004216                     ; minutes, up to 5999
 sta $00
 sep #$20
 lda $00
 sta.l $004202
 lda #$3c
 sta.l $004203
 nop
 nop
 rep #$20
 lda.l $004216
 sta $04
 sep #$20
 lda $01
 sta.l $004202
 lda #$3c
 sta.l $004203
 nop
 nop
 rep #$20
 lda.l $004216
 sta $06
 sep #$20
 lda.l $7e0401
 clc
 adc $04
 sta $00
 lda $05
 adc $06
 sta $01
 lda $07
 adc #$00
 sta $02
 rts
; ==== the machine ====
Setup:
 lda #$80
 sta.l $002100
 lda #$01
 sta.l $004200
 rep #$20
 ldx #$0000                        ; work memory; not the variables of the caller
 lda #$0000
-
 stz.w $2e00,x
 inx
 inx
 cpx #$5100
 bne -
 ldx #$00fe
-
 stz $00,x
 dex
 dex
 bpl -
 sep #$20
 ldx #$0000
-
 lda.l .regs,x
 cmp #$ff
 beq +
 sta $00
 stz $01
 lda.l .regs+1,x
 phx
 ldx $00
 sta.l $002100,x
 plx
 inx
 inx
 bra -
+
 lda #$ff                          ; vertical scrolls at -1
 sta.l $00210e
 lda #$03
 sta.l $00210e
 lda #$ff
 sta.l $002110
 lda #$03
 sta.l $002110
 lda #$ff
 sta.l $002112
 lda #$03
 sta.l $002112
 lda #$00
 sta.l $00210d
 sta.l $00210d
 sta.l $00210f
 sta.l $00210f
 sta.l $002111
 sta.l $002111
 lda.l $002137                     ; chance starts from the beam and the clock
 lda.l $00213c
 eor.l $7e0400
 sta !rng
 lda.l $00213d
 eor.l $7e0401
 ora #$01
 sta !rng+1
 rep #$30                          ; places: tile numbers
 ldx #$0000
-
 txa
 lsr
 and #$0078
 asl
 asl
 sta $00
 txa
 lsr
 and #$0007
 asl
 ora $00
 sta.w !STILE,x
 lda #$ffff
 sta.w !SLOTID,x
 inx
 inx
 cpx #$0100
 bne -
 sep #$20
 jsr ClearMaps
 ; the window style of the player: 20 tiles at FF9E10, colours at FFB210
 lda.l $7e2991
 and #$07
 sta $00
 stz $01
 rep #$20
 lda $00
 xba
 lsr                               ; x $80
 sta $02
 asl
 asl
 adc $02                           ; x $280
 tax
 ldy #$0000
.tile
 lda #$0008
 sta $04
-
 lda.l $FF9E10,x
 sta.w !TB,y
 phx
 sta $06
 lda.l $FF9E20,x
 and #$00ff
 sta $08
 sep #$20
 ora $06
 ora $07
 sta $09
 rep #$20
 lda $08
 sta.w !TB+16,y
 plx
 inx
 inx
 iny
 iny
 dec $04
 bne -
 txa
 clc
 adc #$0010
 tax
 tya
 clc
 adc #$0010
 tay
 cpy #$0280
 bne .tile
 lda #$2000
 ldx #!TB
 ldy #$02a0                        ; and an empty tile, number 20
 jsr VRam
 lda $00
 asl
 asl
 asl
 asl
 tax
 ldy #$0000
-
 lda.l $FFB210,x
 sta.w !PB+$f0,y
 inx
 inx
 iny
 iny
 cpy #$0010
 bne -
 ldy #$027e
 lda #$0000
-
 sta.w !TB,y
 dey
 dey
 bpl -
 ldx #$001e                        ; text colours
-
 lda.l TextColours,x
 sta.w !PB,x
 dex
 dex
 bpl -
 ldx #$001e
-
 lda.l UIColours,x
 sta.w !PB+$100,x
 dex
 dex
 bpl -
 lda #$5e00                        ; the last eight places: cursor, digits
 ldx.w #!uitiles
 ldy #$0400
 sep #$20
 sta $00
 lda.b #!uitiles>>16
 sta $02
 rep #$20
 lda #$5e00
 jsr VRamFar
 sep #$20
 lda #$0f
 sta !bright
 rts
.regs
 db $01,$02, $05,$09, $06,$00, $07,$24, $08,$28, $09,$2c, $0b,$20, $0c,$03, $15,$80
 db $23,$00, $24,$00, $25,$00, $2c,$16, $2d,$00, $2e,$00, $2f,$00, $30,$00, $31,$00, $32,$e0, $33,$00, $ff
TextColours:                       ; empty, shadow, middle, letter
 dw $0000,$0000,$4210,$7fff, $0000,$0000,$7e04,$7ea8, $0000,$0000,$294a,$3def, $0000,$0c63,$7e04,$7e68
UIColours:                         ; shadow, white, green for the numbers; the hand uses the last three
 dw $0000,$0000,$7fff,$2be4,$0000,$0000,$0000,$0000,$0000,$0000,$0000,$0000,$0000,$7fff,$56b5,$0842
VRam:                              ; A16: word address, X = source in bank 7E, Y = bytes
 sta.l $002116
 txa
 sta.l $004302
 tya
 sta.l $004305
 lda #$1801
 sta.l $004300
 sep #$20
 lda #$7e
 sta.l $004304
 lda #$01
 sta.l $00420b
 rep #$20
 rts
VRamFar:                           ; the same, source bank in $02
 sta.l $002116
 txa
 sta.l $004302
 tya
 sta.l $004305
 lda #$1801
 sta.l $004300
 sep #$20
 lda $02
 sta.l $004304
 lda #$01
 sta.l $00420b
 rep #$20
 rts
ClearMaps:
 rep #$20
 ldx #$07fe
-
 lda #$2000                        ; text tile 0 is always empty (no letter reaches column 0)
 sta.w !M3,x
 lda #$1c14
 sta.w !M2,x
 dex
 dex
 bpl -
 sep #$20
 rts
SendAll:                           ; dark screen: maps, text, colours at once
 rep #$20
 lda #$2800
 ldx #!M2
 ldy #$0800
 jsr VRam
 lda #$2c00
 ldx #!M3
 ldy #$0800
 jsr VRam
 lda #$3000
 ldx #!TB
 ldy #$2000
 jsr VRam
 sep #$20
 ldx #$000f
-
 stz !rowd,x
 dex
 bpl -
 stz !mq
 lda #$01
 sta !pald
 rts
; ---- one picture: waits for the beam, sends what is due, reads the pad
Frame:
 jsr Sprites
Wait:
-
 lda.l $004212
 bmi -
-
 lda.l $004212
 bpl -
 lda #$00
 pha
 plb                               ; bank 0: registers; $0000-1FFF is the same memory
 ldx #$0000
 stx $2102
 ldx #$0400
 stx $4300
 ldx #!OAM
 stx $4302
 lda #$7e
 sta $4304
 ldx #$0220
 stx $4305
 lda #$01
 sta $420b
 ldx #$1801
 stx $4300
 lda !qn
 beq .noblocks
 stz $01
 sta $00
 ldy #$0000
.block
 rep #$20
 lda.w !Q,y
 and #$000f
 xba
 lsr
 sta $02                           ; 128 bytes a block, sixteen in a piece
 lda.w !Q,y
 lsr
 lsr
 lsr
 lsr
 sta $04
 asl
 adc $04
 tax
 lda.l !chunks,x
 clc
 adc $02
 sta $4302
 sep #$20
 lda.l !chunks+2,x
 sta $4304
 lda.w !Q+2,y
 rep #$20
 and #$00ff
 asl
 tax
 lda.l SlotAddress,x
 sta $2116
 ldx #$0040
 stx $4305
 ldx #$0001
 stx $420b
 clc
 adc #$0100
 sta $2116
 ldx #$0040
 stx $4305
 ldx #$0001
 stx $420b
 sep #$20
 iny
 iny
 iny
 cpy $00
 bne .block
.noblocks
 lda !pald
 beq +
 stz !pald
 stz $2121
 ldx #$2200
 stx $4300
 ldx #!PB
 stx $4302
 lda #$7e
 sta $4304
 ldx #$0200
 stx $4305
 lda #$01
 sta $420b
 bra .rows0
+
.rows0
 lda !qn                           ; how much time is left?
 cmp #3*13
 bcs .texts
 lda !mq
 beq .texts
 stz !mq                           ; the upper eight rows of both maps
 ldx #$1801
 stx $4300
 ldx #$2800
 stx $2116
 ldx #!M2
 stx $4302
 lda #$7e
 sta $4304
 ldx #$0200
 stx $4305
 lda #$01
 sta $420b
 ldx #$2c00
 stx $2116
 ldx #!M3
 stx $4302
 ldx #$0200
 stx $4305
 sta $420b
 bra .late
.texts
 lda #$03
 sta $00
 lda !qn
 cmp #3*6
 bcc +
 lda #$01
 sta $00
 lda !qn
 cmp #3*20
 bcs .late
+
 ldx #$1801
 stx $4300
 lda #$7e
 sta $4304
 ldx #$0000
.row
 lda !rowd,x
 beq .nextrow
 stz !rowd,x
 phx
 txa
 clc
 adc #$30
 xba
 lda #$00
 rep #$20
 sta $2116
 txa
 xba
 asl
 clc
 adc #!TB
 sta $4302
 lda #$0200
 sta $4305
 sep #$20
 lda #$01
 sta $420b
 plx
 dec $00
 beq .late
.nextrow
 inx
 cpx #$0010
 bne .row
.late
 stz !qn
 lda !bright
 sta $2100
 lda !flash
 beq +
 dec !flash
 lda #$01
 sta $2131
 lda #$f0
 sta $2132
 bra ++
+
 stz $2131
++
 lda #$7e
 pha
 plb
 rep #$20
 inc !fr
-
 lda.l $004212
 lsr
 bcs -
 lda.l $004218
 tax
 eor !pad
 sta $00
 txa
 sta !pad
 and $00
 sta !new
 sep #$20
 lda.l $7e0400                     ; the game's clock goes on
 inc
 cmp #$3c
 bcc +
 lda.l $7e0401
 inc
 cmp #$3c
 bcc ++
 lda.l $7e0402
 inc
 cmp #$3c
 bcc +++
 lda.l $7e0403
 inc
 sta.l $7e0403
 lda #$00
+++
 sta.l $7e0402
 lda #$00
++
 sta.l $7e0401
 lda #$00
+
 sta.l $7e0400
 rts
FadeOut:
-
 jsr Frame
 dec !bright
 bne -
 jsr Frame
 lda #$80
 sta.l $002100
 rts
FadeIn:
 stz !bright
-
 jsr Frame
 inc !bright
 lda !bright
 cmp #$0f
 bne -
 rts
Sound:                             ; A = number, command 18
 xba
 lda #$18
Sound2:                            ; A = command, B = number
 sta.l $001e00
 xba
 sta.l $001e01
 lda #$80
 sta.l $001e02
 phx
 phy
 php
 jsl $C70004
 plp
 ply
 plx
 rts
Rnd:                               ; A = n -> 0 to n - 1
 sta.l $004202
 rep #$20
 lda !rng
 asl
 asl
 asl
 asl
 asl
 asl
 asl
 eor !rng
 sta !rng
 xba
 and #$00ff
 lsr
 eor !rng
 sta !rng
 xba
 and #$ff00
 eor !rng
 sta !rng
 sep #$20
 lda !rng+1
 sta.l $004203
 nop
 nop
 nop
 lda.l $004217
 rts
; ==== sprites ====
ObjX:                              ; A = sprite number -> X
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 sta $00
 asl
 adc $00
 adc #!OB
 tax
 lda #$0000
 sep #$20
 rts
Animate:                           ; X = sprite, A = animation: start it (repeating)
 sta $0002,x
 lda #$01
 sta $0003,x
Animate2:
 stz.w !oDone,x
 lda $0001,x
 rep #$20
 and #$00ff
 asl
 phx
 tax
 lda.l !frames,x                   ; the set
 sta $00
 plx
 lda $0002,x
 and #$00ff
 asl
 clc
 adc $00
 phx
 tax
 lda.l !frames,x
 plx
 sta $0004,x
 sta $0025,x
 phx
 tax
 lda.l !frames,x
 sta $00
 lda.l !frames+2,x
 plx
 sep #$20
 sta $0006,x
 rep #$20
 lda $00
 sta $0014,x
 sep #$20
 rts
StepAnim:                          ; X = sprite
 dec $0006,x
 bne .same
 rep #$20
 lda $0004,x
 clc
 adc #$0003
 phx
 tax
 lda.l !frames,x
 bne +
 plx
 sep #$20                          ; the end
 inc.w !oDone,x
 lda $0003,x
 beq .stay
 rep #$20
 lda $0025,x
 phx
 tax
 lda.l !frames,x
+
 sta $00
 stx $02
 lda.l !frames+2,x
 plx
 sep #$20
 sta $0006,x
 rep #$20
 lda $00
 sta $0014,x
 lda $02
 sta $0004,x
 sep #$20
.same
 rts
.stay
 inc $0006,x
 rts
Touch:                             ; Y = frame: its blocks are needed in this picture
 cpy #$0000
 beq .out
 phx
 tyx
 lda.l !frames,x
 beq .none
 sta $08
.n
 rep #$20
 lda.l !frames+4,x
 tay
 sep #$20
 lda.w !SLOTOF,y
 beq +
 dec
 sta $0a
 stz $0b
 ldy $0a
 lda !fr
 sta.w !SLOTUSE,y
+
 rep #$21
 txa
 adc #$0005
 tax
 sep #$20
 dec $08
 bne .n
.none
 plx
.out
 rts
Bring:                             ; Y = frame: load what is missing; carry = all there
 phx
 tyx
 lda.l !frames,x
 %lbeq(.yes)
 sta $08
.n
 rep #$20
 lda.l !frames+4,x
 tay
 sep #$20
 lda.w !SLOTOF,y
 bne .have
 lda !qn
 cmp #3*18                         ; no more in one picture
 %lbcs(.no)
 sty $0c
 ldy !hand
 stz $0e
.search
 iny
 cpy #$0078
 bcc +
 ldy #$0000
+
 inc $0e
 lda $0e
 cmp #$7a
 bcs .no                           ; everything in use
 lda.w !SLOTUSE,y
 cmp !fr
 beq .search
 sty !hand
 lda !fr
 sta.w !SLOTUSE,y
 phx
 rep #$20                          ; forget what was there
 tya
 asl
 tax
 lda.w !SLOTID,x
 cmp #$ffff
 beq +
 phx
 tax
 sep #$20
 stz.w !SLOTOF,x
 rep #$20
 plx
+
 lda $0c
 sta.w !SLOTID,x
 tax
 sep #$20
 tya
 inc
 sta.w !SLOTOF,x
 lda !qn
 rep #$20
 and #$00ff
 tax
 lda $0c
 sta !Q,x
 sep #$20
 tya
 sta !Q+2,x
 inc !qn
 inc !qn
 inc !qn
 plx
 bra .next
.have
 dec
 sta $0a
 stz $0b
 ldy $0a
 lda !fr
 sta.w !SLOTUSE,y
.next
 rep #$21
 txa
 adc #$0005
 tax
 sep #$20
 dec $08
 %lbne(.n)
.yes
 plx
 sec
 rts
.no
 plx
 clc
 rts
Emit:                              ; X = sprite: its blocks into the list
 ldy $0012,x
 bne +
 rts
+
 phx
 lda $0016,x
 sta $07
 lda $0007,x
 sta $06
 rep #$20
 lda $0009,x
 clc
 adc.w !oDX,x
 sta $02
 lda $000c,x
 clc
 adc $0027,x
 sta $04
 sep #$20
 tyx
 lda.l !frames,x
 sta $08
 %lbeq(.out)
.n
 rep #$20
 lda.l !frames+4,x
 tay
 sep #$20
 lda.w !SLOTOF,y
 bne +
 jmp .skip
+
 dec
 rep #$20
 and #$00ff
 asl
 tay
 lda.w !STILE,y
 sta $0a
 lda.l !frames+1,x                 ; x
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+
 sta $0c
 lda $06
 and #$0040
 beq +
 lda #$fff0
 sec
 sbc $0c
 sta $0c
+
 lda $0c
 clc
 adc $02
 cmp #$0100
 bcc +
 cmp #$fff1
 bcc .skip2
+
 sta $0c
 lda.l !frames+2,x                 ; y
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+
 clc
 adc $04
 cmp #$00e0
 bcc +
 cmp #$fff1
 bcc .skip2
+
 sta $0e
 sep #$20
 ldy !on
 cpy #$0200
 bcs .full
 lda $0c
 sta.w !OAM,y
 lda $0e
 sta.w !OAM+1,y
 lda $0a
 sta.w !OAM+2,y
 lda.l !frames+3,x                 ; flips
 eor $06
 ora $07
 ora $0b
 sta.w !OAM+3,y
 rep #$20
 tya
 lsr
 lsr
 tay
 sep #$20
 lda $0d
 and #$01
 ora #$02
 sta.w !XHI,y
 rep #$20
 lda !on
 clc
 adc #$0004
 sta !on
.skip2
 sep #$20
.skip
 rep #$21
 txa
 adc #$0005
 tax
 sep #$20
 dec $08
 beq .out
 jmp .n
.full
.out
 plx
 rts
Sprites:                           ; the whole list anew
 ldx #!OB                          ; what is seen stays
-
 lda $0000,x
 beq +
 ldy $0012,x
 jsr Touch
+
 jsr .step
 bne -
 ldx #!OB
-
 lda $0000,x
 beq +
 ldy $0014,x
 rep #$20
 tya
 cmp $0012,x
 sep #$20
 beq +
 cpy #$0000
 beq .empty
 jsr Bring
 bcc +
.empty
 rep #$20
 lda $0014,x
 sta $0012,x
 sep #$20
+
 jsr .step
 bne -
 ldx #$0000                        ; empty list
 rep #$20
 lda #$e0f0
-
 sta.w !OAM,x
 inx
 inx
 inx
 inx
 cpx #$0200
 bne -
 ldx #$007e
-
 stz.w !XHI,x
 dex
 dex
 bpl -
 sep #$20
 ldx #$0000
 stx !on
 jsr Front
 stz $0f
.layer
 ldx #!OB
-
 lda $0000,x
 cmp #$01
 bne +
 lda $0029,x
 cmp $0f
 bne +
 lda $0f
 pha
 jsr Emit
 pla
 sta $0f
+
 jsr .step
 bne -
 inc $0f
 lda $0f
 cmp #$04
 bne .layer
 ldx #$0000                        ; two bits a sprite, four to a byte
 txy
-
 lda.w !XHI+3,x
 asl
 asl
 ora.w !XHI+2,x
 asl
 asl
 ora.w !XHI+1,x
 asl
 asl
 ora.w !XHI,x
 sta.w !OAM+$200,y
 inx
 inx
 inx
 inx
 iny
 cpy #$0020
 bne -
 rts
.step
 rep #$21
 txa
 adc #$0030
 tax
 cpx #!OBEND
 sep #$20
 rts
Front:                             ; cursor and numbers: tiles of the last places
 lda !digt
 %lbeq(.nodigits)
 rep #$20
 lda !dmg
 sta $00
 sep #$20
 lda !miss
 beq +
 jmp .miss
+
 ldx #$0000                        ; decimal digits, last first
.dig
 rep #$20
 lda $00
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
 nop
 nop
 lda.l $004216
 sta !a,x
 rep #$20
 lda.l $004214
 sta $00
 sep #$20
 inx
 ldy $00
 bne .dig
 stx $02                           ; how many
 rep #$20
 txa
 asl
 clc
 adc $02
 eor #$ffff
 sec
 adc !digx
 sta $04
 sep #$20
.put
 dex
 bmi .nodigits
 lda !heal                         ; green when it heals
 beq +
 lda #$10
+
 clc
 adc !a,x
 adc #$e2
 jsr Small
 rep #$21
 lda $04
 adc #$0006
 sta $04
 sep #$20
 bra .put
.miss
 rep #$20
 lda !digx
 sec
 sbc #$000a
 sta $04
 sep #$20
 lda #$ec
 jsr Small
 rep #$21
 lda $04
 adc #$0008
 sta $04
 sep #$20
 lda #$ed
 jsr Small
 rep #$21
 lda $04
 adc #$0008
 sta $04
 sep #$20
 lda #$ee
 jsr Small
.nodigits
 lda !page
 beq +
 ldy !on                           ; the hand
 lda !cur
 sec
 sbc #$11
 sta.w !OAM,y
 lda !cur+1
 sta.w !OAM+1,y
 lda #$e0
 sta.w !OAM+2,y
 lda #$31
 sta.w !OAM+3,y
 rep #$20
 tya
 lsr
 lsr
 tay
 sep #$20
 lda #$02
 sta.w !XHI,y
 rep #$21
 lda !on
 adc #$0004
 sta !on
 sep #$20
+
 rts
Small:                             ; A = tile (second page), x in $04
 ldy !on
 sta.w !OAM+2,y
 lda $04
 sta.w !OAM,y
 lda !digy
 sta.w !OAM+1,y
 lda #$31
 sta.w !OAM+3,y
 iny
 iny
 iny
 iny
 sty !on
 rts
SlotAddress:
!i = 0
while !i < 128
 dw $4000+((!i/8)*512)+((!i&7)*32)
!i #= !i+1
endwhile
; ==== text ====
Row:                               ; A = row of the text memory
 sta $00
 stz $01
 phx
 ldx $00
 inc !rowd,x
 plx
 xba
 lda #$00
 rep #$20
 asl
 clc
 adc #!TB
 sta !tr
 sep #$20
 rts
Put:                               ; A = row, X = dot, Y = text (offset in the words)
 jsr Row
 stx !tx
 jsr WordPtr
Text:                              ; string at [!sp]
 stz !insn
 ldy #$0000
.n
 lda [!sp],y
 beq .end
 iny
 cmp #$fc
 bcs .special
 phy
 jsr Char
 ply
 bra .n
.special
 bne .name
 phy
 ldx !num
 jsr Number
 ply
 bra .n
.name
 phy
 lda !insn
 rep #$20
 and #$00ff
 tax
 lda !ins,x
 sta $08
 sep #$20
 lda !ins+2,x
 sta $0a
 inc !insn
 inc !insn
 inc !insn
 ldy #$0000
-
 lda [$08],y
 beq +
 iny
 phy
 jsr Char
 ply
 bra -
+
 ply
 bra .n
.end
 rts
WordPtr:                           ; Y = offset -> !sp
 rep #$20
 tya
 clc
 adc.w #!words
 sta !sp
 sep #$20
 lda.b #!words>>16
 sta !sp+2
 rts
Insert:                            ; Y = offset of a word, A = 0 or 3: which place
 phx
 rep #$20
 and #$00ff
 tax
 tya
 clc
 adc.w #!words
 sta !ins,x
 sep #$20
 lda.b #!words>>16
 sta !ins+2,x
 plx
 rts
Char:                              ; A = letter
 sta $00
 stz $01
 ldx $00
 lda.l !widths,x
 sta $02
 stz $03
 rep #$20
 lda $00
 asl
 asl
 asl
 asl
 tax                               ; its 16 bytes
 lda !tx
 lsr
 lsr
 lsr
 asl
 asl
 asl
 asl
 clc
 adc !tr
 tay                               ; first tile
 lda !tx
 and #$0007
 sta $04
 lda !tx
 clc
 adc $02
 sta !tx
 cmp #$00fc
 sep #$20
 bcs .out
 lda #$08
 sta $06
 lda $04
 bne .shift
-
 lda.l !letters,x
 ora $0000,y
 sta $0000,y
 lda.l !letters+1,x
 ora $0001,y
 sta $0001,y
 inx
 inx
 iny
 iny
 dec $06
 bne -
.out
 rts
.shift
 phx
 tax
 lda #$00
 xba
 lda $04
 tax
 lda.l .mul,x
 sta.l $004202
 plx
-
 lda.l !letters,x
 sta.l $004203
 lda $0000,y
 nop
 ora.l $004217
 sta $0000,y
 lda $0010,y
 ora.l $004216
 sta $0010,y
 lda.l !letters+1,x
 sta.l $004203
 lda $0001,y
 nop
 ora.l $004217
 sta $0001,y
 lda $0011,y
 ora.l $004216
 sta $0011,y
 inx
 inx
 iny
 iny
 dec $06
 bne -
 rts
.mul
 db $00,$80,$40,$20,$10,$08,$04,$02
Digits:                            ; X = value -> digits in !a, last first; Y = how many
 stx $08
 ldy #$0000
.n
 rep #$20
 lda $08
 sta.l $004204
 sep #$20
 lda #$0a
 sta.l $004206
 tyx
 nop
 nop
 nop
 nop
 nop
 nop
 lda.l $004216
 sta !a,x
 rep #$20
 lda.l $004214
 sta $08
 sep #$20
 iny
 ldx $08
 bne .n
 rts
Number:                            ; X = value, at !tx
 jsr Digits
.out
 dey
 bmi +
 phy
 tyx
 lda !a,x
 clc
 adc.b #!digit0
 jsr Char
 ply
 bra .out
+
 rts
NumberR:                           ; X = value, A = row, Y = right edge
 phy
 pha
 jsr Digits
 pla
 jsr Row
 sty $0c
 rep #$20
 lda $01,s
 sta !tx
 sep #$20
 ldx #$0000
-
 lda !a,x                          ; its width
 phx
 rep #$20
 and #$00ff
 clc
 adc.w #!digit0
 tax
 sep #$20
 lda.l !widths,x
 sta $0e
 stz $0f
 rep #$20
 lda !tx
 sec
 sbc $0e
 sta !tx
 sep #$20
 plx
 inx
 cpx $0c
 bne -
 ply
 ldy $0c
 bra Number_out
Wipe:                              ; A = row, X = first tile, Y = tiles
 phy
 jsr Row
 ply
 rep #$20
 txa
 asl
 asl
 asl
 asl
 clc
 adc !tr
 tax
 tya
 asl
 asl
 asl
 tay
-
 stz $0000,x
 inx
 inx
 dey
 bne -
 sep #$20
 rts
MapRow:                            ; A = screen row, X = text row, Y = colour (0-3) x $400
 sty $04
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 asl
 asl
 tay
 txa
 asl
 asl
 asl
 asl
 asl
 ora #$2000
 ora $04
 sta $00
 ldx #$0020
-
 lda $00
 sta.w !M3,y
 inc $00
 iny
 iny
 dex
 bne -
 sep #$20
 rts
Colour:                            ; A = colour (0-3), X = place in the map (words), Y = tiles
 asl
 asl
 sta $00
 rep #$20
 txa
 asl
 tax
 sep #$20
-
 lda.w !M3+1,x
 and #$e3
 ora $00
 sta.w !M3+1,x
 inx
 inx
 dey
 bne -
 rts
Window:                            ; $00 left, $01 top, $02 width, $03 height (tiles)
 stz $05                           ; row
.row
 lda $01
 clc
 adc $05
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 asl
 sta $06
 lda $00
 and #$00ff
 clc
 adc $06
 asl
 tax
 sep #$20
 stz $04                           ; column
.col
 lda $05
 bne +
 lda #$00                          ; upper edge
 bra .edge
+
 inc
 cmp $03
 bne .inside
 lda #$08
.edge
 sta $08
 lda $04
 beq .set0
 inc
 cmp $02
 beq .set3
 and #$01                          ; 1, 2, 1, 2 ...
 inc
 eor #$03
 bra .set
.set3
 lda #$03
 bra .set
.set0
.set
 clc
 adc $08
 bra .store
.inside
 lda $05
 dec
 and #$01
 asl
 sta $08
 lda $04
 bne +
 lda #$04
 bra .set
+
 inc
 cmp $02
 bne +
 lda #$05
 bra .set
+
 lda $04
 dec
 lsr
 sta $09
 lda $05
 dec
 lsr
 eor $09
 and #$01
 asl
 asl
 adc #$0c
 adc $08
 sta $08
 lda $04
 dec
 and #$01
 bra .set
.store
 sta.w !M2,x
 lda #$3c
 sta.w !M2+1,x
 inx
 inx
 inc $04
 lda $04
 cmp $02
 bne .col
 inc $05
 lda $05
 cmp $03
 beq +
 jmp .row
+
 rts
macro window(x,y,w,h)
 ldx.w #<x>|(<y><<8)
 stx $00
 ldx.w #<w>|(<h><<8)
 stx $02
 jsr Window
endmacro
macro put(row,x,word)
 lda.b #<row>
 ldx.w #<x>
 ldy.w #!t_<word>
 jsr Put
endmacro
macro maprow(screen,row,colour)
 lda.b #<screen>
 ldx.w #<row>
 ldy.w #<colour>*$400
 jsr MapRow
endmacro
MonName:                           ; A = form -> Y = its name; Low: the name inside a sentence
 ldx.w #!n_mon
 bra +
LowName:
 ldx.w #!n_low
+
 stx $00
 dec
 rep #$20
 and #$00ff
 asl
 clc
 adc $00
 tax
 lda.l !words,x
 tay
 sep #$20
 rts
WordOf:                            ; X = table, A = number -> Y
 stx $00
 rep #$20
 and #$00ff
 asl
 clc
 adc $00
 tax
 lda.l !words,x
 tay
 sep #$20
 rts
HeroName:                          ; the player's name as our letters, at !STR
 ldx #$0000
-
 lda.l $7e2c23,x
 cmp #$a0
 bcc +
 sbc #$a0
 rep #$20
 and #$00ff
 phx
 tax
 sep #$20
 lda.l !gamecodes,x
 plx
 sta.w !STR,x
 inx
 cpx #$0005
 bne -
+
 stz.w !STR,x
 rts
HeroIns:                           ; into place 0
 ldx.w #!STR
 stx !ins
 lda #$7e
 sta !ins+2
 rts
PalObj:                            ; A = palette number, X = sprite palette (0-7): into the colours
 phx
 rep #$20
 and #$00ff
 asl
 asl
 asl
 asl
 asl
 sta $00
 pla
 and #$0007
 asl
 asl
 asl
 asl
 asl
 tay
 ldx $00
 lda #$0010
 sta $02
-
 lda.l !palettes,x
 sta.w !PB+$100,y
 inx
 inx
 iny
 iny
 dec $02
 bne -
 sep #$20
 lda #$01
 sta !pald
 rts
; ==== the Arena and the Extras from the file screen, as on the DS once a game was finished ($307FE2) ====
; Y on a file: it is loaded and the party stands in the hall; variable 0E bit 1 = came from the title, bits 4-5 = the file
!asked = $7FFFC1
FileButtons:                       ; instead of v0.36's MenuButtons; A8 X8
 lda.w $0100
 ora.w $0101
 bne .original
 lda.l $307FE2
 beq .original
 lda $54
 cmp #$03
 bcs .original
 lda $f0
 and #$44
 beq .original
 ldx $54
 lda.w $0d49,x
 beq .original
 lda $f0
 and #$40
 beq +
 jml !menuenter                    ; X: the Extras
+
 lda #$01
 sta.l !asked
 pla
 pla
 pla
 jml $C2E647                       ; as if the file had been chosen with A
.original
 lda #$00
 sta.l !asked
 lda.w $0420
 cmp #$30
 rtl
FileHint:
 lda.l $307FE2
 beq +
 lda.w $0100
 ora.w $0101
 bne +
 jml $DCF54F
+
 inc.w $0d15
 lda #$1b
 rtl
FileLoad:
 jsl $FFFAA3
 php
 sep #$20
 lda.l !asked
 beq +
 lda #$00
 sta.l !asked
 lda.l $7E0414
 and #$03
 asl
 asl
 asl
 asl
 ora #$02
 pha
 lda.l $7F010E
 and #$cd
 ora $01,s
 sta.l $7F010E
 pla
 lda #$9b                          ; room 667 at the rug
 sta.l $7F016F
 lda #$01
 sta.l $000101
 sta.l $000104
 lda #$c0
 sta.l $000100
 lda #$02
 sta.l $000102
 lda #$0d
 sta.l $000103
+
 plp
 rtl
FileSave:                          ; a save from there keeps the file's own place in the story
 jsl $FFF9FB
 php
 phb
 rep #$30
 lda.l $7F010E
 and #$0002
 beq .out
 lda.l $7F010E
 and #$0030
 lsr
 lsr
 lsr
 tax
 lda.l .files,x
 tax
 ldy $7b
 pea $3030
 plb
 plb
 lda $0772,x                       ; 7F016F and its neighbour
 pha
 phy
 lda #$0008                        ; $0100-$010F
 pha
-
 lda $05f3,x
 sta $05f3,y
 inx
 inx
 iny
 iny
 lda $01,s
 dec
 sta $01,s
 bne -
 pla
 ply
 pla
 sep #$20
 sta $0772,y
 lda $0711,y                       ; variable 0E
 and #$cd
 sta $0711,y
 rep #$20
 phk                               ; the check sum anew by the game's own routine, which ends with RTS: over an RTL in its bank
 pea .back-1
 pea $fbc0-1
 jml $FFFBE7
.back
 pha
 lda.l $7E0414
 and #$0003
 asl
 tax
 pla
 sta.l $307ff0,x
.out
 plb
 plp
 rtl
.files
 dw $6000,$6a00,$7400
pushpc
assert read1($FFFBC0) == $6B
assert read3($FFFBE7) == $C28B08
org $C2E61B
assert read4($C2E61B) == $DCF51E22
 jsl FileButtons
org $C2E657
assert read4($C2E657) == $FFFAA322
 jsl FileLoad
org $C2E805
assert read4($C2E805) == $DCF54F22
 jsl FileHint
org $C2CF51
assert read4($C2CF51) == $FFF9FB22
 jsl FileSave
pullpc
incsrc "arena2.asm"
; ==== hooks ====
ChoiceLine:                        ; a question was answered: Y = its command, X = the object, $66 = the line of the hand
 phx                               ; the script counts lines as the DS's window has them; bits 4-7 of the command say how far ours lie lower
 tyx
 lda.l $7F2003,x
 plx
 lsr
 lsr
 lsr
 lsr
 cmp #$08
 bcc +
 ora #$f0
+
 eor #$ff
 sec
 adc $66
 sta.l $7F0A80,x
 rtl
warnpc !code+!codesize
!site = $C03663
while !site < $C03701
 org !site
 assert read4(!site) == $809F66A5
 jsl ChoiceLine
 nop #2
 !site #= select(equal(!site,$C03663),$C036CC,select(equal(!site,$C036CC),$C03700,$C03701))
endwhile
org $C00CF2
assert read4($C00CF2) == $0EF025A5
 jml MenuPick
org $C05D6E+(2*$FD)
assert read2($C05D6E+(2*$FD)) == $5F6E
 dw CommandStub
; until 2026-12-29 this stood at C0F9F2: the peak of the sine table C0F900, which fights and maps read (heights of leaps)
org $C070E3                        ; the rest of the last copy of the room colour loader, which dsrooms.asm replaces by a call
assert read4($C070E3) == $E2ABF67E
CommandStub:                       ; script command FD
 jsl CommandEntry
 rts
assert pc() <= $C070E9
warnpc $C0FA0F
