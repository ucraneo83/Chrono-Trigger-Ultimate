; The Extras open entry by entry, as on the DS (docs/EXTRAS.md): marks for songs heard, techs learned, items had, enemies met, heroes joined, films shown.
; One set of marks for all files, in save memory at $3F7E00. The pages are v0.36's; pages that are not open are passed over when leafing.
; Assembled over the finished ROM by extras.py, which makes the tables (extras_tables.asm) and gives !code, !codeend, !fieldnext, !browse, !leaf, !pages, !entries, !screen, !quantity.
; Since 2026-12-29 also the parts of the DS's own Extras that v0.36 had left out: the Treasure Atlas by eras and places (atlas.py), Personal Data; first menu with nine lines.
exhirom
!marks = $3F7E00     ; "CT", then the fields
!mSong = $0004         ; 69 bits, in the order of the music box
!mTech = $0010         ; 116: hero x 8 + tech, 56 + pair x 3 + tech, 101 + trio
!mItem = $0020         ; 256: the SNES's item numbers
!mFoe = $0040          ; 380: the DS's enemy numbers
!mPic = $0070          ; 32: pictures of the gallery
!mFilm = $0074         ; 16
!slice = $76
!mQuest = $78        ; 12 bits, the quest items of the Lost Sanctum as at $7F01B0 (quest.asm)
!mPit = $7a          ; 8 bits, the things for the Arena's monsters, bought ones at $7F01E1 (arena.asm)
!joined = $7F01EF    ; saved with the file, unused by both games' scripts and code: the heroes who have joined, bit 0 Crono ... 6 Magus (the DS: byte +1171 of the loaded game)
!t = $3F7EF0         ; for a moment only
!gap = !t+16         ; 0: the page shown is open; 1: closed, just come to; 2: closed and on the screen (the page "???")
!zoom = !t+18        ; large pictures of the enemies ($12) when it was come to
!first = !t+20       ; the first of the seven names on a page of films or songs
!was = !t+22
!proxy = $01C0       ; the room number all DS rooms share

org $C70004                        ; every song and sound goes through here
assert read4($C70004) == $EA01404C
 jml SongHook
org $FDB45B                        ; the values of an enemy are loaded for a fight
assert read4($FDB45B) == $AD9904A5
 jsl EnemyMet
 nop
org !browse
assert read4(!browse) == $20C200A6
 jml BrowseHook                    ; a page is about to be shown: ldx $00 : rep #$20 : ldy $1c
 nop
 nop
org !browse+43                    ; how many things there are
assert read3(!browse+43) == $010CA9
 lda.w #!items
org !leaf
assert read4(!leaf) == $D04A2089
 jml LeafHook                      ; bit #$4A20 : bne .minus
 nop

org !entries
assert read1(!entries) == $BF
assert read3(!entries+1) == !sections
 lda.l Entries,x                   ; the first menu: which section a line opens
org !screen+6
assert read3(!screen+7) == $DCED00
org !screen+10
 jsl Numbers                       ; was: jsl ItemQuantity

org !code
Entries:
 db 2,4,16,12,8,10,6,14,20         ; Theater, Art Gallery, Music Box, Dojo, Bestiary, Item Encyclopedia, Ending Log, Treasure Atlas, Personal Data
!world = $000e                     ; section of the ten world maps and three pictures more: one page for each, or several for an era
!rooms = $0012                     ; the rooms of the era that was chosen there
!person = $0014
; ---- the marks. A16 X16: A = number, X = field
Clear:
 ldx #$007e
 lda #$0000
-
 sta.l !marks,x
 dex
 dex
 bpl -
 lda #$5443
 sta.l !marks
 rts
SetMark:                           ; keeps everything
 php
 rep #$30
 phx
 phy
 pha
 lda.l !marks
 cmp #$5443
 beq +
 jsr Clear
+
 lda $01,s
 lsr
 lsr
 lsr
 clc
 adc $05,s
 tay
 lda $01,s
 and #$0007
 tax
 lda.l Bits,x
 tyx
 sep #$20
 ora.l !marks,x
 cmp.l !marks,x
 beq +
 sta.l !marks,x
+
 rep #$20
 pla
 ply
 plx
 plp
 rts
AskMark:                           ; carry: it is set. Keeps X and Y
 phx
 phy
 pha
 lda.l !marks
 cmp #$5443
 beq +
 jsr Clear
+
 lda $01,s
 lsr
 lsr
 lsr
 clc
 adc $05,s
 tay
 pla
 and #$0007
 tax
 lda.l Bits,x
 and #$00ff
 tyx
 and.l !marks,x
 cmp #$0001                        ; carry if anything is left
 ply
 plx
 rts
Bits:
 db $01,$02,$04,$08,$10,$20,$40,$80,$00

; ---- a song begins (command 10, 11 or 14 at $1E00, its number behind it)
SongHook:
 php
 rep #$30
 pha
 phx
 phy
 lda.l $7E1E00
 tay
 and #$00ff
 cmp #$0010
 beq +
 cmp #$0011
 beq +
 cmp #$0014
 bne .no
+
 tya
 xba
 sep #$20
 ldx.w #SongEnd-SongList-1
-
 cmp.l SongList,x
 beq .yes
 dex
 bpl -
.no
 rep #$30
 ply
 plx
 pla
 plp
 jml $C70140
.yes
 rep #$20
 txa
 ldx #!mSong
 jsr SetMark
 bra .no

; ---- an enemy stands in a fight: $04 its number, Y its place
EnemyMet:
 lda $04
 sta.w $5fad,y
 php
 rep #$30
 pha
 phx
 phy
 and #$00ff
 tax
 lda.l $7E0100
 and #$01ff
 cmp #!proxy
 bne .old
 txa
 asl
 tax
 lda.l FoeOf,x                     ; the DS rooms number their enemies anew
 bra .mark
.old
 txa
.mark
 cmp #$017c
 bcs .end
 ldx #!mFoe
 jsr SetMark
 sta.l !t
 ldx #$0000
.mates                             ; the other parts of the same enemy
 lda.l Mates,x
 cmp #$ffff
 beq .end
 cmp.l !t
 bne +
 phx
 lda.l Mates+2,x
 ldx #!mFoe
 jsr SetMark
 plx
+
 inx
 inx
 inx
 inx
 bra .mates
.end
 ply
 plx
 pla
 plp
 rtl

; ---- once a picture in every room, a little at a time: the bag, what the heroes wear, their techs
Sweep:
 php
 rep #$30
 pha
 phx
 phy
 lda.l !marks+!slice
 inc
 and #$003f
 sta.l !marks+!slice
 cmp #$0020
 bcs .people
 asl
 asl
 asl
 tax
 ldy #$0008
-
 lda.l $7E2500,x
 and #$00ff
 beq +
 lda.l $7E2400,x
 jsr .item
+
 inx
 dey
 bne -
.end
 ply
 plx
 pla
 plp
 rtl
.item
 and #$00ff
 beq +
 phx
-
 ldx #!mItem
 jsr SetMark
 cmp #$0045                        ; a fist of Ayla: those below it were hers before (the DS: 2123628)
 bcc .one
 cmp #$0049
 bcs .gem
 dec
 bra -
.gem
 cmp #$00ae                        ; the five gemstones open the triple techs they are for (the DS: 21237F4)
 bcc .one
 cmp #$00b3
 bcs .one
 sbc #$003e                        ; carry is clear: AE becomes 6F
 ldx #!mTech
 jsr SetMark
.one
 plx
+
 rts
.people                            ; 20-28: one of the nine places of the party
 sbc #$0020
 cmp #$0009
 bcs .pairs
 tax
 lda.l $7E2980,x
 and #$00ff
 cmp #$0007
 bcs .end
 pha
 tax
 sep #$20
 lda.l Bits,x
 ora.l !joined
 sta.l !joined
 rep #$20
 lda $01,s
 ldx #!mPic
 jsr SetMark
 asl
 asl
 asl
 asl
 sta.l !t
 asl
 asl
 clc
 adc.l !t                          ; 80 bytes a hero
 tax
 ldy #$0004
-
 lda.l $7E2627,x
 jsr .item
 inx
 dey
 bne -
 plx
 lda.l $7E2837,x                   ; one bit a tech; 7E2830 only counts them
 xba
 and #$ff00
 sta.l !t
 txa
 asl
 asl
 asl
 ldy #$0008
 jmp .techs
.pairs                             ; 29-37: fifteen pairs and trios
 sbc #$0009
 cmp #$000f
 bcc +
 bne .pit
 lda.l $7F01B0                     ; 38: quest items
 and #$0fff
 ora.l !marks+!mQuest
 sta.l !marks+!mQuest
.far
 jmp .end
.pit
 cmp #$0010
 bne .far
 lda #$0000                        ; 39: the things for the Arena: eight counters
 sta.l !t
 ldx #$0007
-
 lda.l $7F01E1,x
 and #$00ff
 cmp #$0001                        ; carry: there is one
 lda.l !t
 rol
 sta.l !t
 dex
 bpl -
 lda.l !t
 ora.l !marks+!mPit
 and #$00ff
 sta.l !marks+!mPit
 bra .far
+
 pha
 tax
 lda.l $7E284D,x
 and #$0080
 beq +
 txa
 clc
 adc #$0065
 ldx #!mTech
 jsr SetMark
+
 plx
 lda.l $7E283E,x
 xba
 and #$ff00
 sta.l !t
 txa
 asl
 sta.l !t+2
 txa
 clc
 adc.l !t+2
 adc #$0038
 ldy #$0003
.techs                             ; A the first number, Y how many, !t their bits from the top
 ldx #!mTech
-
 pha
 lda.l !t
 asl
 sta.l !t
 pla
 bcc +
 jsr SetMark
+
 inc
 dey
 bne -
 jmp .end

FieldSweep:                        ; in the place of the jump at the end of FieldFrame (arena4.asm)
 jsl Sweep
 jml !fieldnext

; ---- a film is played: A its number
FilmSeen:
 php
 rep #$30
 pha
 phx
 and #$00ff
 ldx #!mFilm
 jsr SetMark
 plx
 pla
 plp
 jml !playfilm

; ---- the viewer: $00 section x 2, $02 page, $06 how many. A16 X16
PageOpen:                          ; A = page; carry: open
 ldx $00
 cpx #$0014
 bcs .yes
 jmp (.kinds,x)
.kinds
 dw .menu,.film,.picture,.ending,.foe,.item,.tech,.atlas,.song,.room
.yes
 sec
 rts
.film
 tax
 lda.l FilmPage,x
 ldx #!mFilm
 bra .byte
.picture
 tax
 lda.l PicturePage,x
 ldx #!mPic
.byte
 and #$00ff
 cmp #$00ff
 beq .yes
 jmp AskMark
.ending
 tax
 inx
 lda.l $307FE4
-
 lsr
 dex
 bne -
 rts
.foe
 asl
 tax
 lda.l FoePage,x
 ldx #!mFoe
 jmp AskMark
.item
 asl
 tax
 lda.l OldItem,x                   ; the DS's order -> the number of the page in v0.36, which tells what kind of thing it is
 cmp #$0100
 bcs .quest
 tax
 lda.l ItemPage,x
 and #$00ff
 beq .arena                        ; no thing of the bag
 ldx #!mItem
 jmp AskMark
.arena                             ; v0.36's pages DB to E2
 txa
 sec
 sbc #$00db
 tax
 lda.l !marks+!mPit
-
 lsr
 dex
 bpl -
 rts
.quest                             ; the last twelve pages
 and #$000f
 tax
 lda.l !marks+!mQuest
-
 lsr
 dex
 bpl -
 rts
.tech
 ldx #!mTech
 jmp AskMark
.song
 ldx #!mSong
 jmp AskMark
.room                              ; the rooms of one era; $1a: the page of the world map he came from
 tax
 lda.l RoomEra,x
 and #$00ff
 sta.l !t+12
 ldx $1a
 lda.l AtlasPage,x
 and #$00ff
 cmp.l !t+12
 beq +                             ; .yes is too far for a branch
 clc
 rts
+
 sec
 rts
.atlas
 tax
 lda.l AtlasPage,x
 and #$00ff
 cmp #$00ff
 bne +                            ; .yes is too far for a branch
 sec
 rts
+
 jmp EraOpen
.menu                              ; an entry of the first menu: one of its pages is open
 cmp #$0008
 bne +                            ; .yes is too far for a branch
 sec
 rts
+
 tax
 lda.l Entries,x
 and #$00ff
 tax
 lda $00
 pha
 stx $00
 jsr SectionCount
 tay
-
 dey
 bmi .none
 tya
 phy
 jsr PageOpen
 ply
 bcc -
 pla
 sta $00
 sec
 rts
.none
 pla
 sta $00
 clc
 rts

EraOpen:                           ; A = era 0-7: all enemies and items of its list
 cmp #$0001
 bne +
 lda #$0006                        ; Antiquity: Magus met or in the party (picture 06)
 ldx #!mPic
 jsr AskMark
 bcs .yes
 lda #$0001
+
 asl
 tax
 lda.l Eras,x
 tax
-
 lda.l EraLists&$ff0000,x
 cmp #$ffff
 beq .yes
 inx
 inx
 cmp #$8000
 bcs .thing
 phx
 ldx #!mFoe
 bra +
.thing
 and #$00ff
 phx
 ldx #!mItem
+
 jsr AskMark
 plx
 bcs -
 rts
.yes
 rts

GapPage:                           ; by section: the page that stands for closed entries, as the DS shows ???; 0: they are passed over (first menu, films, atlas, songs, rooms, Personal Data)
 dw $0000,$0000,$1342,$1343,$1344,$1345,$1346,$0000,$0000,$0000,$0000,$0000
Skip:                              ; to the next that is open
 lda #$0001
 bra +
Step:                              ; one page on in the direction !t+4 ($0001 or $FFFF): to the next that is open, or to the first of some that are closed; from there on behind them
 lda.l !gap
+
 sta.l !was
 lda $06
 sta.l !t+6
-
 lda $02
 clc
 adc.l !t+4
 bpl +
 lda $06
 dec
+
 cmp $06
 bcc +
 lda #$0000
+
 sta $02
 jsr PageOpen
 bcs .done
 lda.l !was
 bne .on
 ldx $00
 lda.l GapPage,x
 beq .on
 lda #$0001
 sta.l !gap
 rts
.on
 lda.l !t+6
 dec
 sta.l !t+6
 bne -
.done
 lda #$0000
 sta.l !gap
 rts
SectionCount:                      ; X = section x 2: A = its pages. Keeps X and Y
 lda #$0009
 cpx #$0000
 beq .is
 lda.w #!items
 cpx #$000a
 beq .is
 lda #$0011
 cpx #!world
 beq .is
 lda #$0001
 cpx #!person
 beq .is
 lda.l !pages+2,x
 sec
 sbc.l !pages,x
.is
 rts
PlaceStep:                         ; L and R among the rooms: the first room of the next place, or of this one and then of the one before
-
 jsr Step
 ldx $02
 lda.l RoomFirst,x
 and #$00ff
 beq -
 rts
LeafHook:                          ; A = buttons, Y = how far
 bit #$4A20
 bne .back
 lda #$0001
 bra +
.back
 lda #$ffff
+
 sta.l !t+4
 ldx $00
 cpx #!rooms
 bne +
 cpy #$000a
 bne +
 jsr PlaceStep
 bra .leaf
+
-
 phy
 jsr Step
 ply
 dey
 bne -
.leaf
 sep #$20
 jml !browse
BrowseHook:
 rep #$20
 lda $1c
 bne .show
 ldx $00                           ; $06 is set further on: the same reckoning here
 bne +
 jsr Percent
 ldx $00
+
 jsr SectionCount
 sta $06
 lda.l !gap
 beq .ask
 ldx $00
 lda.l GapPage,x
 beq .clear
 lda $02
 jsr PageOpen
 bcs .clear
 lda.l !gap
 cmp #$0001
 bne .again
 inc
 sta.l !gap
 lda $12
 sta.l !zoom
 bra .closed
.again                             ; still there: A or B was pressed. A must not turn on the large pictures here
 lda.l !zoom
 bne .closed
 stz $12
.closed
 ldx $00
 lda.l GapPage,x
 jmp .page
.clear
 lda #$0000
 sta.l !gap
.ask
 lda $02
 jsr PageOpen
 bcs .show
 lda #$0001
 sta.l !t+4
 jsr Skip
.show
 ldy $1c
 bne .old
 ldx $00                           ; three sections do not lie in one row of pages: their page is reckoned here
 beq .first
 cpx #!world
 beq .world
 cpx #!person
 beq .person
.old
 ldx $00
 ldy $1c
 jml !browse+6
.first
 lda $02
 clc
 adc #$1805
 cmp #$180d
 bcc .page
 lda #$18b4
 bra .page
.world
 lda $02
 clc
 adc #$13c1
 cmp #$13cf
 bcc .page
 adc.w #$1349-$13cf-1              ; carry is set
 bra .page
.person
 lda #$134c
.page
 jml !screen

; ---- pictures of the gallery that open by per cent of songs, techs, items, enemies, by endings and by Magus
Percent:
 ldx #$0010                        ; sections: songs, techs, items, enemies
 lda #$0b07
 jsr .share
 ldx #$000c
 lda #$0d09
 jsr .share
 ldx #$000a
 lda #$0e0a
 jsr .share
 ldx #$0008
 lda #$0c08
 jsr .share
 lda.w #$00fa                      ; Magus met
 ldx #!mFoe
 jsr AskMark
 bcc +
 lda #$0006
 ldx #!mPic
 jsr SetMark
+
 lda.l $307FE4
 and #$1fff
 beq .done
 ldy #$0006
 lda #$0010
 jsr .row
 lda.l $307FE4
 lsr
 bcc .done
 ldy #$0006
 lda #$0017
 jsr .row
 lda #$000f
 ldy #$0000
.row
-
 ldx #!mPic
 jsr SetMark
 inc
 dey
 bpl -
.done
 rts
.share                             ; X section, A the pictures for 30 (low) and 60 per cent (high)
 pha
 phx
 jsr CountOpen                     ; !t+8 open, Y all: n x 100 against 30 and 60 x all
 plx
 lda.l !t+8
 asl
 asl
 sta.l !t+8                        ; x 4
 asl
 asl
 asl
 sta.l !t+10                       ; x 32
 asl
 clc
 adc.l !t+10
 clc
 adc.l !t+8                        ; x 100
 sta.l !t+8
 cpx #$0008                        ; the per cent of the enemies is rounded up (the DS: 2123A04)
 bne +
 tya
 dec
 clc
 adc.l !t+8
 sta.l !t+8
+
 tya
 asl
 sta.l !t+10
 asl
 asl
 asl
 asl
 sec
 sbc.l !t+10                       ; x 30
 sta.l !t+10
 cmp.l !t+8
 beq +
 bcs .less
+
 lda $01,s
 and #$00ff
 jsr .film
 lda.l !t+10
 asl
 cmp.l !t+8
 beq +
 bcs .less
+
 lda $02,s
 and #$00ff
 jsr .film
.less
 pla
 rts
.film                              ; three pictures ask for a film too (our numbers, the DS's less two): 08 Ayla, 0A Dactyl Riders, 0E The Epoch
 pha
 ldx #$0002
 cmp #$0008
 beq +
 ldx #$0005
 cmp #$000a
 beq +
 ldx #$0006
 cmp #$000e
 bne .mark
+
 txa
 ldx #!mFilm
 jsr AskMark
 bcc .shut
.mark
 lda $01,s
 ldx #!mPic
 jsr SetMark
.shut
 pla
 rts

incsrc "extras_tables.asm"
print "extras code ends ",pc
;---- how many pages of section X are open: A and !t+8; Y how many there are
CountOpen:
 lda $00
 pha
 stx $00
 jsr SectionCount
 sta.l !t+14
 tay
 lda #$0000
 sta.l !t+8
.next
 dey
 bmi .done
 phy
 tya
 jsr PageOpen
 bcc .no
 lda.l !t+8
 inc
 sta.l !t+8
.no
 ply
 bra .next
.done
 pla
 sta $00
 lda.l !t+14
 tay
 lda.l !t+8
 rts

; ---- Personal Data: the numbers on the finished page. A8 X16, the screen is off
Numbers:
 lda.l !gap
 beq +
 rtl                               ; ???: no numbers
+
 ldx $00
 cpx #$0002
 beq .names
 cpx #$0010
 bne +
.names
 jmp Names
+
 cpx #$000a
 bne .plain
 rep #$20                          ; the line "in the bag" asks by the old number of the page
 lda $02
 pha
 asl
 tax
 lda.l OldItem,x
 sta $02
 sep #$20
 jsl !quantity
 rep #$20
 pla
 sta $02
 sep #$20
 jmp UsableBy
.plain
 jsl !quantity
 ldx $00
 cpx #!person
 bne +
 jmp PersonalNumbers
+
 cpx #!rooms
 bne +
 jmp Marks
+
 rtl
; "Usable by" on the page of a thing: only the heroes who have joined in the chosen file, no line when there is none of them (the DS: 21334A4-21335AC, with small faces).
; The finished page names all; a thing for everybody says "All" and stays. A8 X16
UsableBy:
 rep #$20
 pei ($72)
 pei ($74)
 pei ($76)
 pei ($78)
 pei ($7a)
 pei ($7c)
 jsr .work
 rep #$20
 pla
 sta $7c
 pla
 sta $7a
 pla
 sta $78
 pla
 sta $76
 pla
 sta $74
 pla
 sta $72
 sep #$20
 rtl
.work
 lda $02
 asl
 tax
 lda.l UseLine,x                   ; low: who can use it, $80 Crono ... $02 Magus; high: the line, +$20 when the names take two; 0: nothing to do
 bne +
 sep #$20
 rts
+
 sta $72
 sep #$20
 ldx $68                           ; the file chosen on the title screen, as the DS asks for one: $7E2400 at 0, $7F0000 at $603
 lda.l $300603+(!joined-$7F0000),x
 sta $76
 ldy #$0009
-
 lda.l $300580,x                   ; and who is in his party ($7E2980): saves of build 8 and before do not have the byte
 cmp #$07
 bcs +
 phx
 rep #$20
 and #$00ff
 tax
 sep #$20
 lda.l Bits,x
 ora $76
 sta $76
 plx
+
 inx
 dey
 bne -
 lda $76
 ldx #$0007
-
 lsr
 rol $74
 dex
 bne -
 asl $74                           ; Crono in bit 7 now, bit 0 clear
 lda $72
 and $74
 cmp $72
 bne +
 rts                               ; all of them are there
+
 sta $72
 rep #$20
 lda $73                           ; the line's first cell but one
 and #$001f
 asl
 asl
 asl
 asl
 asl
 adc #$7c01
 sta $75
 sta $2116
 ldx #$001e
 jsr Names_blank
 lda $73
 and #$0020
 beq +
 lda $75
 clc
 adc #$0020
 sta $2116
 ldx #$001e
 jsr Names_blank
+
 lda $72
 and #$00ff
 bne +
 sep #$20
 rts
+
 lda $75
 sta $2116
 ldx #$0000
-
 lda.l .label,x
 and #$00ff
 ora #$0c00
 sta $2118
 inx
 cpx #$000a
 bne -
 stz $2118
 lda #$0013                        ; room for 19 letters behind it, for 29 in the next line
 sta $77
 stz $79                           ; letters in this line
 ldx #$0000                        ; hero x 8
.hero
 asl $72
 lda $72
 and #$0100
 beq .next
 lda $72                           ; a comma when another one follows
 and #$00ff
 cmp #$0001
 lda.l .names,x                    ; how long the name is
 and #$00ff
 adc #$0000
 sta $7b
 lda $79
 beq .word                         ; first one: no space
 sec                               ; + 1 for the space
 adc $7b
 cmp $77
 beq +
 bcs .newline
+
 lda #$0020
 sta $2118
 inc $79
 bra .word
.newline
 lda $75
 clc
 adc #$0021                        ; the next line, one cell further in
 sta $2116
 stz $79
 lda #$001d
 sta $77
.word
 lda $79
 clc
 adc $7b
 sta $79
 lda.l .names,x
 and #$00ff
 tay
 phx
-
 lda.l .names+1,x
 and #$00ff
 sta $2118
 inx
 dey
 bne -
 plx
 lda $72
 and #$00ff
 beq .next
 lda #$002c
 sta $2118
.next
 lda $72                           ; the bit just asked is gone
 and #$00ff
 sta $72
 txa
 clc
 adc #$0008
 tax
 cpx #$0038
 beq +
 jmp .hero
+
 sep #$20
 rts
.label
 db "Usable by:"
.names
 db 5,"Crono",0,0
 db 5,"Marle",0,0
 db 5,"Lucca",0,0
 db 4,"Robo",0,0,0
 db 4,"Frog",0,0,0
 db 4,"Ayla",0,0,0
 db 5,"Magus",0,0
Names:                             ; films and songs: seven names on a page; those of closed ones are not told. A8 X16
 rep #$20
 jsr SectionCount
 sec
 sbc #$0007
 sta.l !first
 lda $02
 sec
 sbc #$0003
 bpl +
 lda #$0000
+
 cmp.l !first
 bcs +
 sta.l !first
+
 ldy #$0000
.name
 tya
 clc
 adc.l !first
 phy
 jsr PageOpen
 ply
 bcs .next
 tya                               ; line 5 + 3 * Y, cell 5
 asl
 sta $72
 tya
 clc
 adc $72
 adc #$0005
 asl
 asl
 asl
 asl
 asl
 adc #$7c05
 pha
 sta $2116
 lda #$0c3f                        ; ? in the colour of the others
 sta $2118
 sta $2118
 sta $2118
 ldx #$0016
 jsr .blank
 pla
 clc
 adc #$0020                        ; a long name goes on below
 sta $2116
 ldx #$0019
 jsr .blank
.next
 iny
 cpy #$0007
 bne .name
 sep #$20
 rtl
.blank
 stz $2118
 dex
 bne .blank
 rts
Marks:                             ; the treasures of a room: sprites over its picture. Every page switches the sprites off again when it is loaded
 rep #$20
 lda $02
 asl
 tax
 lda.l MarkOf,x
 tax
 sep #$20
 lda.l MarkList,x
 bne +
 rtl
+
 sta $72
 inx
 phx
 ldx #$6000                        ; no page uses picture memory from $5000 to $77FF
 stx $2116
 ldx #$0000
 rep #$20
-
 lda.l MarkTile,x
 sta $2118
 inx
 inx
 cpx #$0020
 bne -
 sep #$20
 lda #$81
 sta $2121
 lda #$1f                          ; 1 red, 2 white
 sta $2122
 stz $2122
 lda #$ff
 sta $2122
 lda #$7f
 sta $2122
 stz $2102
 stz $2103
 ldy #$0080
 plx
-
 lda.l MarkList,x
 sta $2104
 inx
 lda.l MarkList,x
 sta $2104
 inx
 stz $2104
 lda #$30
 sta $2104
 dey
 dec $72
 bne -
-                                  ; the others below the picture
 stz $2104
 lda #$f0
 sta $2104
 stz $2104
 stz $2104
 dey
 bne -
 ldy #$0020
-
 stz $2104
 dey
 bne -
 lda #$03
 sta $2101
 lda #$13
 sta $212c
 rtl
MarkTile:                          ; 5 x 5 dots, a red spot with a white rim
 db $00,$70,$70,$88,$70,$88,$70,$88,$00,$70,$00,$00,$00,$00,$00,$00
 db $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
PersonalNumbers:
 rep #$20
 ldx #$0008
 lda #$7c00+(32*8)+25
 jsr .rate
 ldx #$000a
 lda #$7c00+(32*11)+25
 jsr .rate
 ldx #$000c
 lda #$7c00+(32*14)+25
 jsr .rate
 lda #$7c00+(32*17)+25
 sta $2116
 ldx $68                           ; the file's bag in save memory (journal of v0.36); its count of saves lies !saves behind
 lda.l $300000+!saves,x
 cmp #$03e8
 bcc +
 lda #$03e7
+
 jsr .write
 sep #$20
 rtl
.rate                              ; rounded as in the DS's lists: enemies up (ov18 219A840), items and techs down, but 1 at least (2130B58, 212C9C8); 100 only with everything
 sta $2116
 phx
 jsr CountOpen
 plx
 tya
 cmp.l !t+8
 bne +
 lda #$0064
 bra .write
+
 sta.l !t+14
 cpx #$0008
 beq +
 lda #$0001
+
 dec
 sta.l !t+10
 lda.l !t+8
 asl
 asl
 pha
 asl
 asl
 asl
 pha
 asl
 clc
 adc $01,s
 clc
 adc $03,s
 clc
 adc.l !t+10                       ; x 100
 plx
 plx
 ldx #$0000
-
 cmp.l !t+14
 bcc +
 sbc.l !t+14
 inx
 bra -
+
 txa
 bne +
 lda.l !t+8
 beq .write
 lda #$0001
+
 cmp #$0064
 bcc .write
 lda #$0063                        ; 99 at most until everything is there
.write                             ; A below 1000 in three cells, no noughts before it
 ldy #$0000
 ldx.w #100
 jsr .digit
 ldx.w #10
 jsr .digit
 ora #$0030
 sta $2118
 rts
.digit                             ; Y: something was written already
 stx $72
 ldx #$0000
-
 cmp $72
 bcc +
 sbc $72
 inx
 bra -
+
 pha
 txa
 bne +
 cpy #$0000
 bne +
 lda #$0000
 sta $2118
 pla
 rts
+
 ora #$0030
 sta $2118
 iny
 pla
 rts
assert pc() <= !codeend
