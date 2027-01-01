; The DS's names in full (data: names.py). Lists draw them with narrow letters into tiles of their own, eleven per name:
; the menus keep the last 14 names drawn (tiles $180-$1ED and $280-$2AB of the text layer, buffers at $7E6400, both unused by
; the menus), battle keeps three enemies and three list rows (in tiles of the font no English text uses). Messages read the strings.
macro renderer(name,v)         ; A16 = string (in bank !nb), Y16 = 176 bytes in $7E to draw into. DB = $7E. Uses <v>..<v>+15
<name>:
 sta <v>
 sty <v>+2
 ldx #$0058
 lda #$0000
-
 sta $0000,y
 iny
 iny
 dex
 bne -
 ldx <v>
 lda.l !nb,x
 inc <v>
 stz <v>+6
 stz <v>+14
 bit #$0080
 beq +
 ldy #$0060
 sty <v>+6
+
 and #$007F
 beq .done
 sta <v>+4
.next
 ldx <v>
 inc <v>
 lda.l !nb,x
 and #$00FF
 cmp #$00EF
 beq .space
 sec
 sbc #$00A0
 bcc .skip                     ; a tech's sign: the lists show it in a cell of its own
 clc
 adc <v>+6
 tax
 lda.l !gw,x
 and #$00FF
 sta <v>+8
 lda.l !gi,x
 and #$00FF
 asl #4
 clc
 adc.w #!font
 sta <v>+10
 lda <v>+14
 and #$0007
 asl a
 tax
 lda <v>+14
 and #$FFF8
 asl a
 clc
 adc <v>+2
 tay
 lda <v>+14
 clc
 adc <v>+8
 sta <v>+14
 lda <v>+10
 jsr (Shifts,x)
.skip
 dec <v>+4
 bne .next
.done
 rts
.space
 lda <v>+6                     ; three dots, with the slim letters two
 beq +
 lda #$0002
 sta <v>+8
 bra ++
+
 lda #$0003
 sta <v>+8
++
 lda <v>+14
 clc
 adc <v>+8
 sta <v>+14
 bra .skip
endmacro
macro shift(n)
Shift<n>:                      ; A16 = letter, Y16 = tile: both planes, eight rows, <n> dots to the right
 tax
-
 lda.l !nb-1,x
 and #$FF00
 lsr #<n>
 sep #$20
 ora $0010,y
 sta $0010,y
 xba
 ora $0000,y
 sta $0000,y
 rep #$20
 lda.l !nb+7,x
 and #$FF00
 lsr #<n>
 sep #$20
 ora $0011,y
 sta $0011,y
 xba
 ora $0001,y
 sta $0001,y
 rep #$20
 iny
 iny
 inx
 txa
 and #$0007
 bne -
 rts
endmacro
Shift0:
 tax
-
 sep #$20
 lda.l !nb,x
 ora $0000,y
 sta $0000,y
 lda.l !nb+8,x
 ora $0001,y
 sta $0001,y
 rep #$20
 iny
 iny
 inx
 txa
 and #$0007
 bne -
 rts
%shift(1)
%shift(2)
%shift(3)
%shift(4)
%shift(5)
%shift(6)
%shift(7)
Shifts:
 dw Shift0,Shift1,Shift2,Shift3,Shift4,Shift5,Shift6,Shift7
%renderer(MenuRender,$6C80)
%renderer(BattleRender,$6380)
; what a name is: $01xx item, $02xx tech, $03xx quest item, $04xx enemy, $05xx enemy in a DS room
ItemId:                        ; A16 = item number -> A16 = name
 and #$00FF
 cmp #$00F9
 bcc +
 cmp #$00FF
 bcs +
 sbc #$00F8                    ; carry is clear here: minus $F9
 sep #$20
 jsr NthQuest
 rep #$20
 and #$00FF
 ora #$0300
 rts
+
 ora #$0100
 rts
FoeId:                         ; A16 = enemy number -> A16 = name
 and #$00FF
 pha
 lda.l $7E0100
 and #$01FF
 cmp.w #!proxy
 beq +
 pla
 ora #$0400
 rts
+
 pla
 ora #$0500
 rts
StringOf:                      ; A16 = name -> A16 = its string. Changes X
 pha
 xba
 and #$0007
 dec a
 asl a
 tax
 pla
 and #$00FF
 asl a
 jmp (StringKinds,x)
StringKinds:
 dw .item,.tech,.quest,.foe,.dsfoe
.item
 tax
 lda.l !itemptr,x
 rts
.tech
 tax
 lda.l !techptr,x
 rts
.quest
 tax
 lda.l !questptr,x
 rts
.foe
 tax
 lda.l !foeptr,x
 rts
.dsfoe
 tax
 lda.l !dsfoeptr,x
 rts
; ---- menus: $7E6400-$6DFF is ours (cleared when a menu opens, never used by one)
!draw = $6400                  ; the name being drawn, 176 bytes
!send = $64B0                  ; five names on their way to video memory, 352 bytes each (tiles of 16 colours; the letters use 3)
!ids = $6C00                   ; what the 24 places in video memory hold: 14 of the 16-colour layer, 10 of the 4-colour layer (its map
!ages = $6C30                  ; buffer is at $4000: the list of the equipment page)
!clock = $6C60
!name = $6C62
!spot = $6C64
!slot = $6C66
!entry = $6C68
!left = $6C6A
!first = $6C6C
!last = $6C6E
!full = $6C70                  ; per entry of !send: 0 = free, else place + 1
MenuName:                      ; A16 = name, X16 = place in the tilemap buffer, colour in $7E (direct page): eleven cells. X moves on
 phb
 pea $7E7E
 plb
 plb
 sta !name
 stx !spot
 inc !clock
 ldy.w #0
 cpx #$4000
 ldx.w #26
 bcc +
 ldy.w #28
 ldx.w #46
+
 sty !first
 stx !last
 lda !name
-
 cmp !ids,x
 bne +
 jmp .have
+
 dex
 dex
 bmi +
 cpx !first
 bcs -
+
 jsr Oldest                    ; not there: the place not used for longest
 lda !ids,x
 beq +
 jsr Standing                  ; all have been used: a list that scrolls draws only its new row, the others must not lose their places
 jsr Oldest
+
 lda !name
 sta !ids,x
 jsr StringOf
 ldy.w #!draw
 jsr MenuRender
 ldy #$0000                    ; a free entry; they are emptied at every screen refresh
.search
 ldx.w #4
-
 lda !full,x
 and #$00FF
 beq .free
 dex
 bpl -
 dey
 bne .search
 ldx.w #0
.free
 stx !entry
 txa
 asl a
 tax
 lda.l SendBuffers,x
 tax
 ldy.w #!draw
 lda.w #11
 sta !left
 lda !slot
 cmp.w #28
 bcc .tile
.word                          ; 4 colours: as drawn
 txy
 ldx.w #!draw
 lda.w #175
 mvn $7E,$7E
 bra .drawn
.tile
 lda.w $0000,y
 sta.w $0000,x
 stz.w $0010,x
 iny
 iny
 inx
 inx
 tya
 and #$000F
 bne .tile
 txa
 clc
 adc #$0010
 tax
 dec !left
 bne .tile
.drawn
 lda !slot
 lsr a
 inc a
 ldx !entry
 sep #$20
 sta !full,x
 rep #$20
 ldx !slot
.have
 lda !clock
 sta !ages,x
 txa
 asl #2
 tax
 lda.l MenuPieces+2,x          ; cells in the first piece, start of the second
 and #$00FF
 sta !left
 lda.l MenuPieces+4,x
 pha
 lda.l MenuPieces,x
 ldx !spot
 jsr .cells
 lda.w #11
 sec
 sbc !left
 beq +
 sta !left
 pla
 jsr .cells
 bra ++
+
 pla
++
 sep #$20
 lda #$DC                      ; the colour goes back to plain, as the game's own text routine leaves it
 trb $7E
 rep #$20
 plb
 rtl
.cells                         ; A16 = first tile, !left cells
 sta !name
 lda $7E
 xba
 and #$FC00
 ora !name
 ldy !left
-
 sta $0000,x
 inc a
 inx
 inx
 dey
 bne -
 rts
Oldest:                        ; X = 2 * the place not used for longest, also in !slot
 ldx !last
 lda !ages,x
-
 cmp !ages,x
 bcc +
 lda !ages,x
 stx !slot
+
 dex
 dex
 bmi +
 cpx !first
 bcs -
+
 ldx !slot
 rts
Standing:                      ; every name that begins in this column of the map ($2E00 or $4E00, 32 rows) counts as used just now
 lda !spot
 and #$003F
 ldx !first
 beq +
 clc
 adc #$2000
+
 clc
 adc #$2E00
 tay
.row
 lda $0000,y
 and #$03FF
 beq .next
 sta !entry
 lda !last
 asl #2
-
 tax
 lda.l MenuPieces,x
 cmp !entry
 beq .stands
 txa
 sec
 sbc #$0008
 bmi .next
 cmp.w #112                      ; the first place of the 4-colour layer
 bcs -
 ldx !first
 beq -
 bra .next
.stands
 txa
 lsr #2
 tax
 lda !clock
 sta !ages,x
.next
 tya
 clc
 adc #$0040
 tay
 and #$1FFF
 cmp #$1600
 bcc .row
 rts
SendBuffers:
 dw !send,!send+352,!send+704,!send+1056,!send+1408
MenuPieces:                    ; first tile, how many, first tile of the rest
 dw $198,11,0,0, $1A3,11,0,0, $1AE,11,0,0, $1B9,11,0,0, $1C4,11,0,0, $1CF,11,0,0
 dw $001,11,0,0, $00C,11,0,0, $040,11,0,0, $04B,11,0,0, $080,11,0,0, $08B,11,0,0
 dw $096,10,$017,0, $1DA,6,$056,0
 dw $180,11,0,0, $18B,11,0,0, $196,11,0,0, $1A1,11,0,0, $1AC,11,0,0
 dw $1B7,11,0,0, $1C2,11,0,0, $1CD,11,0,0, $1D8,11,0,0, $1E3,11,0,0
MenuTransfer:                  ; at every screen refresh of a menu, screen off, A8 X16, data bank 0: two names, or five when the menu
 ldy.w #2                      ; itself sends nothing this time ($01 negative)
 lda $01
 bpl +
 ldy.w #5
+
 ldx.w #4
.next
 lda.l $7E0000+!full,x
 beq .skip
 phx
 phy
 jsr SendName
 ply
 plx
 dey
 beq .done
.skip
 dex
 bpl .next
.done
 rtl
SendName:                      ; A = place + 1, X = entry
 pha
 lda #$00
 sta.l $7E0000+!full,x
 lda #$80
 sta $2115
 lda #$7E
 sta $4374
 rep #$20
 txa
 asl a
 tax
 lda.l SendBuffers,x
 sta $4372
 lda #$1801
 sta $4370
 sep #$20
 pla
 dec a
 rep #$20
 and #$00FF
 asl #3
 tax
 lda.l MenuPieces,x
 cpx.w #14*8
 bcc +
 asl #3                        ; the 4-colour layer: 16 bytes a tile from $E000
 adc #$7000
 sta $2116
 lda.w #176
 sta $4375
 sep #$20
 lda #$80
 sta $420B
 rts
+
 asl #4
 sta $2116
 lda.l MenuPieces+2,x
 asl #5
 sta $4375
 sep #$20
 lda #$80
 sta $420B
 rep #$20
 lda.w #11
 sec
 sbc.l MenuPieces+2,x
 beq +
 asl #5
 sta $4375
 lda.l MenuPieces+4,x
 asl #4
 sta $2116
 sep #$20
 lda #$80
 sta $420B
+
 sep #$20
 rts
MenuItem:                      ; A = item, X = place: its sign and its name
 php
 rep #$30
 and #$00FF
 pha
 asl a
 tay
 phx
 lda $7D00,y
 tax
 lda.l $CC0000,x
 plx
 and #$00FF
 sep #$20
 xba
 lda $7E
 xba
 rep #$20
 sta.l $7E0000,x
 inx
 inx
 pla
 jsr ItemId
 jsl MenuName
 plp
 rtl
MenuItemPlain:                 ; the same without the sign
 php
 rep #$30
 jsr ItemId
 jsl MenuName
 plp
 rtl
MenuTech:                      ; A16 = tech, X = place
 and #$00FF
 pha
 phx
 asl a
 tax
 lda.l !techptr,x
 tax
 lda.l !nb+1,x                 ; the sign, if it has one
 plx
 and #$00FF
 cmp #$0040
 bcc +
 lda #$00FF
+
 sep #$20
 xba
 lda $7E
 xba
 rep #$20
 sta.l $7E0000,x
 inx
 inx
 pla
 ora #$0200
 jml MenuName
ShopPrice:                     ; the price first (it blanks the cells in front of it), then the name up to it
 txa
 clc
 adc.w #22
 tax
 ldy #$1044
 lda #$7E42
 rtl
ShopName:
 ldx $61
 lda.l $7E0016,x
 pha
 lda $04C9
 jsl MenuItem
 pla
 pha
 and #$00FF
 cmp #$00FF
 beq +
 ldx $61
 pla
 sta.l $7E0016,x
 rtl
+
 pla
 rtl
KeepPage:                      ; A8 = colour for a cell and the one below. Cells with a name's tiles keep their tile page
 pha
 phx
 jsr .cell
 rep #$21
 txa
 adc #$0040
 tax
 sep #$20
 lda $03,s
 jsr .cell
 plx
 pla
 rtl
.cell
 pha
 rep #$20
 lda $0000,x
 and #$03FF
 cpx #$4000
 bcs .four
 cmp #$0198
 bcc .plain
 cmp #$01E0
 bcc .keep
.plain
 sep #$20
 pla
 sta $0001,x
 rts
.four
 cmp #$0180
 bcc .plain
 cmp #$01F0
 bcs .plain
.keep
 sep #$20
 pla
 eor $0001,x
 and #$FC
 eor $0001,x
 sta $0001,x
 rts
; ---- battle: only 33 tiles of its letters are free ($150-$15A, $180-$195; its messages use $100-$11F and $130-$14F in turn). The
; window with the enemies' names and the lists are never seen together, so they share three places
; Their notes and pictures lie in the save memory's bank $3A, which the game never touches ($31-$39 belong to the portraits of dialog35.asm):
; the spells use work memory up to $7EFFFF, and with the notes there a fight stopped when a list was opened while somebody cast a spell.
!bbuf = $6000                  ; three pictures of 176 bytes
!wait = $6340                  ; by place * 2: 1 = its picture waits to be sent
!bids = $6348                  ; what the places hold
!bages = $6350
!bclock = $6358
!bslot = $635A
!foes = $6360                  ; the names of the enemies in the window
!bb = $3A0000
macro enter()
 phb
 pea $3A3A
 plb
 plb
endmacro
BattleName:                    ; A16 = name, X16 = place * 2
 %enter()
 cmp.w !bids,x
 beq .have
 sta.w !bids,x
 stx.w !bslot
 stz.w !wait,x                 ; not to be sent while it is drawn
 jsr StringOf
 pha
 ldx.w !bslot
 lda.l BattleBuffer,x
 tay
 pla
 jsr BattleRender
 ldx.w !bslot
 lda #$0001
 sta.w !wait,x
.have
 plb
 rts
BattleBuffer:
 dw !bbuf,!bbuf+176,!bbuf+352
ListSlot:                      ; A16 = name -> X16 = place * 2: the one that has it, or the one not used for longest
 %enter()
 inc.w !bclock
 ldx #$0004
-
 cmp.w !bids,x
 beq .found
 dex
 dex
 bpl -
 pha
 ldx #$0000
 lda.w !bages
 cmp.w !bages+2
 bcc +
 ldx #$0002
 lda.w !bages+2
+
 cmp.w !bages+4
 bcc +
 ldx #$0004
+
 pla
.found
 pha
 lda.w !bclock
 sta.w !bages,x
 pla
 plb
 rts
Touch:                         ; A16 = name that will be on the screen too: if it is there, it stays
 %enter()
 ldx #$0004
-
 cmp.w !bids,x
 beq +
 dex
 dex
 bpl -
 plb
 rts
+
 inc.w !bclock
 lda.w !bclock
 sta.w !bages,x
 plb
 rts
Cells:                         ; X16 = place * 2, Y16 = where the eleven tile numbers go (bank $7E)
 phb
 pea $7E7E
 plb
 plb
 lda.l BattleCells,x
 pha
 lda #$FFFF
 ldx #$000E
-
 sta $94B0,x
 dex
 dex
 bpl -
 ldx.w #11
 pla
 sep #$20
-
 sta $0000,y
 inc a
 iny
 dex
 bne -
 rep #$20
 plb
 rts
BattleCells:
 dw $0050,$0080,$008B
BattleVram:
 dw $5A80,$5C00,$5C58
BattleRow:                     ; A16 = name, Y16 = where its eleven cells begin in the line buffer
 phy
 jsr ListSlot
 phx
 jsr BattleName
 plx
 ply
 jmp Cells
BattleItem:                    ; the item's number is at $84 (this list shows no signs); its record of five bytes at $1580 + $80
 rep #$30
 lda $82
 bne +
 ldx $80
 lda.l $7E1585,x
 jsr ItemId
 jsr Touch
 ldx $80
 lda.l $7E158A,x
 jsr ItemId
 jsr Touch
+
 lda $84
 jsr ItemId
 ldy #$94A0
 jsr BattleRow
 tdc
 sep #$20
 rtl
BattleTech:                    ; the tech's number is at $8E, its sign (or its old name's first letter) at $94A0
 rep #$30
 lda $82
 bne +
 ldx $80
 lda.l $7E94D1,x
 jsr .touch
 ldx $80
 lda.l $7E94D2,x
 jsr .touch
+
 lda.l $7E94A0
 and #$00FF
 cmp #$0040
 bcc +
 sep #$20
 lda #$FF
 sta.l $7E94A0
 rep #$20
+
 lda $82
 cmp #$0180                    ; the fourth row is never seen
 beq .none
 lda $8E
 and #$00FF
 ora #$0200
 ldy #$94A1
 jsr BattleRow
.back
 tdc
 sep #$20
 rtl
.none
 sep #$20
 lda #$FF
 ldx #$001F
-
 sta.l $7E94A0,x
 dex
 bpl -
 bra .back
.touch
 and #$00FF
 cmp #$00FB
 bcs +
 ora #$0200
 jmp Touch
+
 rts
BattleFoe:                     ; $80 = 0, 2, 4: the kinds of enemy in the window, their numbers at $98FF. Only noted here
 rep #$30
 ldx $80
 bne +
 lda #$0000                    ; the first one: a new fight, or other enemies
 ldx #$0004
-
 sta.l !bb+!wait,x
 sta.l !bb+!bids,x
 sta.l !bb+!bages,x
 sta.l !bb+!foes,x
 dex
 dex
 bpl -
 sta.l !bb+!bclock
 ldx $80
+
 lda.l $7E98FF,x
 jsr FoeId
 ldx $80
 sta.l !bb+!foes,x
 ldy #$94A0
 jsr Cells
 tdc
 sep #$20
 lda $80
 asl a
 asl a
 rtl
FoeWindow:                     ; the window with their names is about to be shown
 php
 rep #$30
 ldx #$0004
-
 lda.l !bb+!foes,x
 beq +
 phx
 jsr BattleName
 plx
+
 dex
 dex
 bpl -
 plp
 ldx #$0042
 stx $84
 rtl
NameTransfer:                  ; at every screen refresh in battle: one picture that waits goes to its tiles
 php
 rep #$30
 pha
 phx
 ldx #$0004
-
 lda.l !bb+!wait,x
 bne +
 dex
 dex
 bpl -
 bra .none
+
 lda #$0000
 sta.l !bb+!wait,x
 lda.l BattleVram,x
 sta.l $002116
 lda #$1801
 sta.l $004370
 lda.l BattleBuffer,x
 sta.l $004372
 lda.w #176
 sta.l $004375
 sep #$20
 lda #$3A
 sta.l $004374
 lda #$80
 sta.l $002115
 sta.l $00420B
 rep #$20
.none
 plx
 pla
 plp
 jml $CFE300
; ---- messages: the string itself, its length
MessageItem:
 rep #$30
 jsr ItemId
 bra +
MessageTech:
 rep #$30
 and #$00FF
 ora #$0200
 bra +
MessageFoe:
 rep #$30
 jsr FoeId
+
 jsr StringOf
 tax
 inc a
 sta $0237
 lda.l !nb,x
 and #$007F
 sep #$20
 sta $023A
 lda.l !nb+1,x
 cmp #$2F                      ; the magic sign is not shown in messages
 bne +
 rep #$20
 inc $0237
 sep #$20
 dec $023A
+
 lda.b #!nb>>16
 sta $0239
 rtl
CentreItem:                    ; code 04 nn: the line has the name of the item just got in it and stands in the middle. nn = how wide the rest is
 php
 rep #$30
 phx
 phy
 lda [$31]
 inc $31
 and #$00FF
 pha
 lda.l $7F0200
 jsl MessageItem               ; the name: address $37, letters $3A
 rep #$30
 lda $3A
 and #$00FF
 tay
 beq .sum
-
 dey
 lda [$37],y
 and #$00FF
 sec
 sbc #$00A0
 bcc +                         ; not a letter
 tax
 lda.l $C260E6,x               ; how wide
 and #$00FF
 clc
 adc $01,s
 sta $01,s
+
 tya
 bne -
.sum
 lda #$00F0
 sec
 sbc $01,s
 bcs +
 lda #$0000
+
 lsr a
 clc
 adc $34
 sep #$20
 sta $34
 rep #$30
 pla
 ply
 plx
 plp
 rtl
NewGamePlus:                   ; New Game +: items and levels come from the finished game, and the three ways into the Dimensional Vortex are
 jsl $FFFAED                   ; open (7F01FB: 01 = 1000 A.D., 04 = 2300 A.D., 40 = 12,000 B.C.). The DS shows them appear after the ending
 php
 sep #$20
 lda.l $7F01FB
 ora #$45
 sta.l $7F01FB
 plp
 rtl
MapAnimation:                  ; A16 X16 = animation number * 2: where its script is (bank C3). The table has no room for the DS's two (worlds.py)
 cpx #$014C
 beq +
 cpx #$014E
 beq ++
 lda.l $C3E000,x
 rtl
+                              ; A6 = FF0A, on map 3 FF3E; A7 = FF24, on map 3 FF58, on map 6 FF72
 lda.l $7E0100
 and #$01FF
 cmp #$01F3
 beq +
 lda #$FF0A
 rtl
+
 lda #$FF3E
 rtl
++
 lda.l $7E0100
 and #$01FF
 cmp #$01F6
 beq +
 cmp #$01F3
 beq ++
 lda #$FF24
 rtl
+
 lda #$FF72
 rtl
++
 lda #$FF58
 rtl
MapSwirl:                      ; A16 X16, a map's sprite pictures are ready at $7F9000: the six of a swirl go to empty places among them
 lda.l $7E0100
 and #$01FF
 sec
 sbc #$01F0
 cmp #$0004
 bcc +
 cmp #$0006
 beq +
 jmp .done
+
 pha
 and #$0001                    ; worlds 1 and 3: the dark one
 beq +
 lda #$0003
+
 tax
 lda.l DsSwirls,x
 sta.l $7E0300
 lda.l DsSwirls+1,x
 sta.l $7E0301
 lda #$D000
 sta.l $7E0303
 sep #$20
 lda #$7F
 sta.l $7E0305
 jsl $C30002
 rep #$30
 phb
 pea $7F7F
 plb
 plb
 lda $02,s
 cmp #$0006
 bne +
 lda.w #12
 sta $02,s
 bra ++
+
 lda #$0000
 sta $02,s
++
 ldx #$D000
.picture
 phx
 lda $04,s
 tax
 lda.l SwirlPlaces,x
 tay
 plx
 jsr .half
 tya
 clc
 adc.w #$200-64
 tay
 jsr .half
 lda $02,s
 inc a
 inc a
 sta $02,s
 cmp.w #12
 beq +
 cmp.w #24
 bne .picture
+
 plb
 pla
.done
 ldx #$9000
 ldy #$0000
 rtl
.half
 lda.w #32
-
 pha
 lda $0000,x
 sta $0000,y
 inx
 inx
 iny
 iny
 pla
 dec a
 bne -
 rts
DiscSize:                      ; A8 X16, X = object: how large the dark disc on a map is drawn. The scripts end it by going between 0 and 1 and may stop at 1:
 lda $0022,x                   ; two lines of three dots stay, unseen in the original, but they would dim the middle of a new whirl
 cmp #$01
 bne +
 lda.l $7F01FA                 ; only in the scenes that open the new entrances
 bne ++
 lda #$01
 bra +
++
 lda #$00
+
 sta $0354
 rtl
MapColours:                    ; A16 X16, the map's colours are ready at $7F8C00: those of the swirl go into the free half of a sprite row
 sta.l $7F8D00
 pha
 phx
 phy
 lda.l $7E0100
 and #$01FF
 sec
 sbc #$01F0
 cmp #$0004
 beq .none
 cmp #$0005
 beq .none
 cmp #$0003
 beq .third
 cmp #$0001
 beq .first
 ldx.w #16                     ; violet: 8-15 into row 6
-
 lda.l DsSwirls+6,x
 sta.l $7F8DC0,x
 inx
 inx
 cpx.w #32
 bne -
 bra .none
.first                         ; green: 1-7 into 9-15 of row 6
 ldx.w #2
-
 lda.l DsSwirls+6,x
 sta.l $7F8DD0,x
 inx
 inx
 cpx.w #16
 bne -
 bra .none
.third                         ; of row 3
 ldx.w #2
-
 lda.l DsSwirls+6,x
 sta.l $7F8D70,x
 inx
 inx
 cpx.w #16
 bne -
.none
 ply
 plx
 pla
 rtl
SwirlPlaces:
 dw $A540,$A580,$A5C0,$BCC0,$BD80,$BDC0,$ACC0,$AD00,$AD40,$BCC0,$BD80,$BDC0
; the name of a place on the map: eight sprites (128 dots) instead of six. The text buffer starts four bytes later, behind the longer list;
; the last four tiles of each row belong to two ovals, which come back when a name goes
!namebuffer = $8625
NameFrame:                     ; A16 X16
 phb
 pea $7E7E
 plb
 plb
 ldx.w #0
 stx $8604
-
 lda.l NamePieces,x
 sta $8605,x
 inx
 inx
 cpx.w #32
 bne -
 plb
 rtl
NamePieces:
!i = 0
while !i < 8
 db !i*16,$D0,$E0+(!i*2),$01
!i #= !i+1
endwhile
NameClear:                     ; empties the buffer and sends the ovals
 rep #$30
 phb
 pea $7E7E
 plb
 plb
 lda #$0000
 ldx.w #$3FE
-
 sta !namebuffer,x
 dex
 dex
 bpl -
 inc $005E
 lda $005F
 and #$00FF
 tax
 lda.w #DsOvals
 sta $0060,x
 lda.w #DsOvals+128
 sta $0068,x
 sep #$20
 lda.b #DsOvals>>16
 sta $0062,x
 sta $006A,x
 lda #$80
 sta $0067,x
 sta $006F,x
 rep #$20
 lda #$1EC0
 sta $0063,x
 lda #$1FC0
 sta $006B,x
 lda.w #128
 sta $0065,x
 sta $006D,x
 sep #$20
 txa
 clc
 adc #$10
 sta $005F
 stz $005E
 rep #$20
 plb
 rtl
DsOvals:
 incbin "ds_ovals.bin"
DsSwirls:
 incbin "ds_swirls.bin"
print "name code ends ",pc
assert pc() <= !questtext

; the places in the game
org $C10076
assert read4($C10076) == $CFE3005C
 jml NameTransfer
org $C109DC
assert read4($C109DC) == $9920E27B
 jsl BattleItem
 nop #5
org $C10A11
assert read3($C10A11) == $000AC0
 cpy.w #11
org $C10A18
assert read3($C10A18) == $0EC89D
 sta $0EC6,x
org $C10A1D
assert read3($C10A1D) == $0EC99D
 sta $0EC7,x
org $C104DC
assert read4($C104DC) == $860042A2
 jsl FoeWindow
 nop
org $C10B76
assert read4($C10B76) == $9920E27B
 jsl BattleTech
 nop #5
org $C10B96
assert read3($C10B96) == $000BC0
 cpy.w #12
org $CCED53
assert read4($CCED53) == $0A0A80A5
 jsl BattleFoe
org $C28434
assert read4($C28434) == $041001A5
 jsl MenuTransfer
 lda $01
 bmi $11                       ; to $C2844D
org $C2ECB5
assert read4($C2ECB5) == $9D00019D
 jsl KeepPage
 nop #2
org $C2A283
SignCells:
assert read4($C2A283) == $FFCE88BF
assert read4($C2A2B6) == $FFCE92BF
 lda.l $FFCE88,x               ; the element's sign beside a face, twelve cells. Someone without an element (Robo, Ayla) gets empty
 beq .none                     ; cells: the original names the empty tiles 0-11 there, and eleven of them hold a name now
 ldy #$0000
.cell
 sta $2EEC,y
 clc
 adc #$0006
 sta $2F2C,y
 sbc #$0004                    ; carry is clear: minus five
 iny
 iny
 cpy #$000C
 bcc .cell
 bra .there
.none
 ldy #$000A
.empty
 sta $2EEC,y
 sta $2F2C,y
 dey
 dey
 bpl .empty
.there
assert pc() <= $C2A2B6
 padbyte $EA
 pad $C2A2B6
org $C2A3F9                    ; the four pieces of equipment: twelve cells take the colour, not eleven
assert read3($C2A3F9) == $1C0BA9
 lda #$1C0C
org $C2A402
assert read3($C2A402) == $000BA9
 lda #$000C
org $C2A5AA
assert read3($C2A5AA) == $F2E220
 jsl MenuItemPlain
 nop #4
org $C2A5B9
assert read3($C2A5B9) == $7E0AA9
 lda #$7E0B
org $C2B055
assert read3($C2B055) == $00FF29
 jsl MenuItem
 nop #11
org $C2B064                    ; the name takes the colon's cell too, so that quantity and kind stay where they were
assert read4($C2B064) == $00297DA5
 bra $0B
org $C2B7E0                    ; the list of techs scrolls: a sign and eleven cells of name are twelve cells, not eleven
assert read3($C2B7E0) == $0015A9
 lda #$0017
org $C2B7E9                    ; the other way, from the last byte of the row
assert read3($C2B7E9) == $3338A9
 lda #$333B
org $C2B7EE
assert read3($C2B7EE) == $33B8A9
 lda #$33BB
org $C2B7FC
assert read3($C2B7FC) == $0015A9
 lda #$0017
org $C2BDAC
assert read2($C2BDAC) == $0BA9
 lda #$0C
org $C2BDD7
assert read2($C2BDD7) == $31C2
 rep #$30
 tya
 ldx $61
 jsl MenuTech
 nop #9
org $C2DD63
assert read3($C2DD63) == $F2DC20
 jsl ShopPrice
 jsr $F114
 jsl ShopName
 nop
org $C2F2DC
assert read3($C2F2DC) == $F2E220
 jsl MenuItem
 rts
org $C25A96
assert read1($C25A96) == $8F
 jsl MessageTech
 bra $60                       ; to $C25AFC
org $C25AD8
assert read1($C25AD8) == $8F
 jsl MessageFoe
 bra $1E                       ; to $C25AFC
org $C25BA1
assert read3($C25BA1) == $00FF29
 jsl MessageItem
 bra $25                       ; to $C25BCC
 jsl CentreItem                ; $C25BA7, in the place left free: code 04
 jmp $58B2
org $C2590B                    ; the original has no use for it
assert read2($C2590B) == $594F
 dw $5BA7
org !ccode                     ; behind the letters and lines of condensed.py
CondensedLine:                 ; code 10 nn: a line of the DS's that is too wide for its window in the usual letters (condensed.py). nn: its number, from $E0 on a hero's name
 php
 rep #$30
 phx
 lda [$31]
 inc $31
 and #$00FF
 cmp #$00E0
 bcs .name
 asl a
 tax
 lda.l !cptr,x
 sta $37
 sep #$20
 lda.b #!cbank
 sta $39
 lda [$37]                     ; how many letters
 sta $3A
 rep #$20
 inc $37
 bra .done
.name
 and #$001F
 asl a
 tax
 lda.l $C25FD8,x
 sta $37
 sep #$20
 lda #$7E
 sta $39
 phy
 ldy #$0000
-
 lda [$37],y
 beq +
 iny
 cpy #$0005
 bcc -
+
 tya
 sta $3A
 ply
.done
 sep #$20
 lda #$81                      ; word by word as with the other names; bit 7, which the engine shifts out, asks for our letters
 sta $30
 plx
 plp
 lda #$00
 xba
 rtl
LetterFont:                    ; instead of LDA #$FF, STA $78, STA $7B: the bank of the letters
 bit $30
 bmi +
 lda #$FF
 sta $78
 sta $7B
 rtl
+
 jsr LetterSet
 rep #$20
 bcs +
 lda $76
 clc
 adc.w #(!cfont0-$2060)&$FFFF
 sta $76
 lda $79
 clc
 adc.w #(!cmore0-$3860)&$FFFF
 bra ++
+
 lda $76
 clc
 adc.w #(!cfont1-$2060)&$FFFF
 sta $76
 lda $79
 clc
 adc.w #(!cmore1-$3860)&$FFFF
++
 sta $79
 sep #$20
 lda.b #!cbank
 sta $78
 sta $7B
 rtl
LetterWidth:                   ; instead of LDA $C260E6,x; the carry stays clear
 bit $30
 bmi +
 lda.l $C260E6,x
 rtl
+
 phx
 jsr LetterSet
 plx
 bcs +
 lda.l !cwide0,x
 rtl
+
 lda.l !cwide1,x
 clc
 rtl
LetterSet:                     ; carry: the slimmer set. Names, which are read from work memory, have the first one
 lda $39
 cmp.b #!cbank
 bne +
 ldx $37
 cpx.w #!csplit+1
 rts
+
 clc
 rts
assert pc() <= !ccode+$0100
org $C25BAE                    ; behind CentreItem's call, still in the place left free (to $C25BCB): code 10, which did nothing
assert read4($C25BAE) == $18EA0042
 jsl CondensedLine
 jmp $5BF5
org $C25923
assert read2($C25923) == $5B14
 dw $5BAE
org $C25DFC
assert read4($C25DFC) == $7885FFA9
 jsl LetterFont
 nop #2
org $C25E28
assert read4($C25E28) == $C260E6BF
 jsl LetterWidth

; ---- the smaller texts (misc.py): tables that have moved
org $C2568A
assert read3($C2568A) == $8621A2
 ldx.w #!namebuffer
org $C256CA
assert read3($C256CA) == $8621A9
 lda.w #!namebuffer
org $C256D0
assert read3($C256D0) == $8821A9
 lda.w #!namebuffer+$200
org $C256E2
assert read3($C256E2) == $0180A9
 lda.w #$0200
org $C25754
assert read2($C25754) == $06A9
 lda #$08
org $C25787
assert read4($C25787) == $57C6A28B
 jsl NameFrame
 bra $08
org $C22C02                    ; back from the menu the original empties the text buffer once more: from its old place that would take the eighth sprite's four
assert read3($C22C02) == $8621A2     ; bytes too (until build 9 every name then had a puff of smoke below it: picture 0, no offset)
 ldx.w #!namebuffer
org $C22C0B
assert read3($C22C0B) == $0200A2
 ldx.w #$01FF                  ; four times this: the end stays where it was
org $C25798
assert read4($C25798) == $7B8B20C2
 jsl NameClear
 sep #$20
 rts
org $C269B0
assert read3($C269B0) == $8621A2
 ldx.w #!namebuffer
org $C269D9
assert read3($C269D9) == $8621A2
 ldx.w #!namebuffer
org $C22CC4
assert read4($C22CC4) == $A09000A2
 jsl MapSwirl
 nop #2
org $C27946
assert read4($C27946) == $8D0022BD
 jsl DiscSize
 nop #2
org $C22D14
assert read4($C22D14) == $7F8D008F
 jsl MapColours
org $C2E6D8
assert read4($C2E6D8) == $FFFAED22
 jsl NewGamePlus
org $C21CE1
assert read4($C21CE1) == $C3E000BF
 jsl MapAnimation
org $C2567A
assert read4($C2567A) == $8EF400A2
 ldx.w #!places
org $C25680
assert read2($C25680) == $C6A9
 lda.b #!places>>16
org $C269A0
assert read4($C269A0) == $8EF400A2
 ldx.w #!places
org $C269A6
assert read2($C269A6) == $C6A9
 lda.b #!places>>16
macro results(site,bank)
org <site>
assert read4(<site>) == $8EEF11A2
 ldx.w #!results
org <bank>
assert read2(<bank>) == $CEA9
 lda.b #!results>>16
endmacro
%results($CD01B6,$CD01BC)
%results($CD0215,$CD021C)
%results($CD02F0,$CD02F9)
org $C2DAFC
assert read4($C2DAFC) == $CC2C6DBF
 lda.l !shops,x
