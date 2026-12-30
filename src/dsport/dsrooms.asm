exhirom
; DS rooms 512..668 share room number $1C0, which the original leaves empty. $7F016F (saved with the event
; flags) says which one. A record offset of $C000 or more in X, an event offset of $0C00 or more, a map offset
; of $0300 or more and an exit offset of $E000 or more mean "read the DS tables"; below that nothing changes.
; !tables (from the build) is where the four tables start.
!room = $7F016F
!proxy = $01C0

; ---- hooks that v0.36 already placed: keep its routine for everything that is not a DS room
macro wrap(site,name,new)
 assert read1(<site>) == $22
 !<name> #= read3(<site>+1)
 org <site>
 jsl <new>
endmacro
%wrap($C0095B,mapRecord,DsRecord)
%wrap($C056D8,localEvent,DsEventId)
%wrap($C056E4,episode,DsEventPointer)
%wrap($C056F3,episodeBank,DsEventBank)
%wrap($C09D24,towerExit,DsExitTaken)
%wrap($C07086,palette,DsPaletteId)
%wrap($C0472B,colourPointer,ColourPointer)

; ---- single instructions replaced by a call that picks the table
macro fetch(site,bank,n,name)
 org <site>
 assert read4(<site>) == (<bank><<16)+(<n><<8)+$BF
 jsl <name>
endmacro
%fetch($C00962,$F600,1,RecSet)
%fetch($C009DF,$F600,1,RecSet)
%fetch($C00A1A,$F600,2,Rec2)
%fetch($C01B79,$F600,0,Rec0)
%fetch($C06DD1,$F600,2,Rec2)
%fetch($C0747A,$F600,$A,RecA)
%fetch($C07482,$F600,$B,RecB)
%fetch($C07488,$F600,$C,RecC)
%fetch($C0748E,$F600,$D,RecD)
%fetch($C0A33F,$F600,4,Rec4)
; animated tiles go by tile set, animated colours by palette
%fetch($FDDEAE,$F600,1,Rec1)
%fetch($FDE2A8,$F600,3,Rec3)
%fetch($C0A34B,$F61E,0,MapPointer)
%fetch($C0A35A,$F61E,2,MapBank)
%fetch($C09CD3,$E500,0,Exit0)
%fetch($C09CDB,$E500,1,Exit1)
%fetch($C09CE5,$E500,1,Exit1)
%fetch($C09CF5,$E500,4,Exit4)
%fetch($C09D0F,$E500,3,Exit3)
%fetch($C09D16,$E500,5,Exit5)
%fetch($C09D1D,$E500,6,Exit6)
%fetch($C0A6B8,$E500,2,Exit2)
%fetch($C0A6C1,$E500,0,Exit0)
%fetch($C0A6E1,$E500,0,Exit0)
org $C0A695
assert read4($C0A695) == $290100AD
assert read4($C0A6A7) == $5685E500
 jsl ExitRange
 bra ExitLoop             ; a label: asar takes a bare number here as the raw distance
LargeFrame:              ; what stood here is done by ExitRange. A8, X = object: which picture of a large figure; carry set: there is one
 lda.w $1780,x
 cmp #$03
 beq +
 jmp $CB3A
+
 lda.w $1301,x
 sec
 rts
assert pc() <= $C0A6AB
org $C0A6AB
assert read4($C0A6AB) == $546404A6
ExitLoop:

; the last copy of the room colour loader
org $C070DE
assert read4($C070DE) == $8B001DA9
assert read1($C070E2) == $54      ; behind the rts here lies our script command (arena.asm, CommandStub)
 jsl DsColourSet
 rts

; the colours that move (lamps, water): the DS has its own ones in the same places. The original's loader ends here
org $FDE398
assert read4($FDE398) == $6B282BAB
 jml AnimColours
org $FDE46F                ; the player reads them from bank F6 only
assert read4($FDE46F) == $F60000BF
 jsl AnimRead
org $FDE4D2                ; the player reads them from bank F6 only
assert read4($FDE4D2) == $F60000BF
 jsl AnimRead
org !animcolours-$100    ; between the colour sets and the moving colours: the usual code area is full
AnimColours:            ; A8 X16, data bank 0: the six entries at $0520, 12 bytes each; types 1x and 8x have a pointer to their colours at +6
 ldx $01FE
 cpx #$C000
 bcc .end
 ldy #$0000
-
 lda $0520,y
 and #$F0
 cmp #$10
 beq +
 cmp #$80
 bne .next
+
 lda $0528,y
 cmp #$F6
 bne .next
 rep #$20
 lda $0526,y
 sec
 sbc #$7380
 cmp #$0800
 bcs ++
 adc.w #!animcolours
 sta $0526,y
 sep #$20
 lda.b #!animcolours>>16
 sta $0528,y
++
 sep #$20
.next
 rep #$20
 tya
 clc
 adc #$000C
 tay
 sep #$20
 cpy #$0048
 bcc -
.end
 plb                    ; as the original
 pld
 plp
 rtl
AnimRead:               ; A16 X16: colour at X; the DS's ones are known by their place (the original's lie at 7380-7B7F)
 cpx.w #!animcolours
 bcc +
 cpx.w #!animcolours+$800
 bcs +
 lda.l !animcolours&$FF0000,x
 rtl
+
 lda.l $F60000,x
 rtl
assert pc() <= !animcolours

; the way up: the original lets nobody into the top row of a room (top limit + 1 against his row). The DS does: ten exits of its new
; rooms lie there (woods, villages and caves of the Lost Sanctum, 602), and 639 asks for row 0 in its script
org $C05B71
assert read4($C05B71) == $1A1D1CAD
assert read4($C05B75) == $601881DD
 jsl TopRow

; figures (commands 82, 83): the engine lists each unpacked picture with the one who loaded it first, and whoever loads it later copies
; that one's pointer. If the first one himself loads it again in a running scene, his pointer already stands at the next free place:
; he and all after him were rubbish. The DS's scripts do it in both villages of the Lost Sanctum (rooms 583, 585), the original never
org $C0456C
assert read4($C0456C) == $809D71A5
 jsl FigureAhead          ; lda $71 : sta $1280,x
 nop
org $C05CC2
assert read4($C05CC2) == $380930BD
 jsl FigureFound          ; lda $0930,x : sec
 rts

; a figure of the largest class with a fixed pose (command AC): the original's routine for that size does not draw it and goes back
; with the carry set ("not ready, once more"), so a room where such a figure is in view from the start never appeared. Those for the
; smaller sizes draw it; in the DS's rooms this one does, too: there the guardian's armour lies at the top of the tower (575), after
; the victory and for whoever comes back. In the original's own rooms nothing changes (ten have such figures, in running scenes only)
org $C0D50D
assert read4($C0D50D) == $C91780BD
assert read4($C0D511) == $6001D003
 jsl LargePose            ; carry set: as the original, not drawn
 bcc LargeParts
 rts
assert pc() <= $C0D515
org $C0D515
LargeParts:              ; (a label: a bare number would be taken as the distance)
org $C0D546
assert read3($C0D546) == $CB3A20
 jsr LargeFrame
org $C0D608
assert read3($C0D608) == $CB3A20
 jsr LargeFrame

org !code
macro pick(name,limit,original,ds)
<name>:
 php                    ; a load leaves the carry alone, so we must too
 cpx #<limit>
 bcs ?ds
 plp
 lda.l <original>,x
 rtl
?ds
 plp
 lda.l <ds>-<limit>,x
 rtl
endmacro
%pick(Rec0,$C000,$F60000,DsRecords)
%pick(Rec1,$C000,$F60001,DsRecords+1)
%pick(RecSet,$C000,$F60001,DsRecords+7)    ; graphics and pieces: the DS's own set (tilesets.asm); Rec1 keeps the original one, for the animated tiles
%pick(Rec2,$C000,$F60002,DsRecords+2)
%pick(Rec3,$C000,$F60003,DsRecords+3)
%pick(Rec4,$C000,$F60004,DsRecords+4)
%pick(RecA,$C000,$F6000A,DsRecords+10)
%pick(RecB,$C000,$F6000B,DsRecords+11)
%pick(RecC,$C000,$F6000C,DsRecords+12)
%pick(RecD,$C000,$F6000D,DsRecords+13)
%pick(MapPointer,$0300,$F61E00,DsMaps)
%pick(MapBank,$0300,$F61E02,DsMaps+2)
%pick(Exit0,$E000,$E50000,DsExits)
%pick(Exit1,$E000,$E50001,DsExits+1)
%pick(Exit2,$E000,$E50002,DsExits+2)
%pick(Exit3,$E000,$E50003,DsExits+3)
%pick(Exit4,$E000,$E50004,DsExits+4)
%pick(Exit5,$E000,$E50005,DsExits+5)
%pick(Exit6,$E000,$E50006,DsExits+6)

DsRecord:               ; A16 = room number * 14
 cmp.w #!proxy*14
 beq +
 bcc .orig
 cmp.w #(!proxy+16)*14
 bcc .alias
.orig
 jml !mapRecord
.real
 pla
 plx
 bra .orig
.alias                  ; the spare ones among $1C1-$1CF: DS rooms that the world maps lead to (worlds.py). The others are the original's (Black Omen, Lavos)
 phx
 pha
 lda.w $0100
 and #$01FF
 sec
 sbc.w #!proxy
 tax
 lda.l WorldRooms,x
 and #$00FF
 cmp #$00FF
 beq .real
 sep #$20
 sta.l !room
 rep #$20
 pla
 lda.w $0100
 and #$FE00
 ora.w #!proxy
 sta.w $0100
 plx
+
 lda.l !room
 and #$00FF
 asl
 sta $FE
 asl #3
 sec
 sbc $FE
 clc
 adc #$C000
 sta $FE
 sep #$20
 rtl
DsPaletteId:            ; A8. Byte 3 of our records is the base set (its colour animation), byte 6 the set itself
 php
 cpx #$C000
 bcs +
 plp
 jml !palette
+
 plp
 lda.l DsRecords+6-$C000,x
 rtl
; Colour sets $5B and up are the DS's: the original's loader has just copied nonsense for them, so its last copy goes on here.
DsColourSet:            ; A16 X16
 lda #$001D
 phb
 db $54,$7E,$F6
 plb
 ldx $FE
 cpx #$C000
 bcc .done
 lda.l DsRecords+6-$C000,x
 and #$00FF
 cmp #$005B
 bcc .done
 sbc #$005B
 asl                    ; * 210
 sta $FE                ; borrowed: * 2
 pha
 asl #3
 clc
 adc $FE                ; * 18
 sta $FE
 pla
 pha
 asl #5
 clc
 adc $FE                ; * 82
 sta $FE
 pla
 asl #6
 clc
 adc $FE                ; * 210
 adc.w #!coloursets
 stx $FE
 tax
 ldy #$2022
-
 lda #$001D
 phb
 db $54,$7E,!coloursets>>16
 plb
 iny #2
 cpy #$2102
 bcc -
.done
 sep #$20
 rtl
DsEventId:              ; A16
 php
 cpx #$C000
 bcs +
 plp
 jml !localEvent
+
 plp
 lda.l DsRecords+8-$C000,x
 rtl
DsEventPointer:         ; A16
 php
 cpx #$0C00
 bcs +
 plp
 jml !episode
+
 plp
 lda.l DsEvents-$0C00,x
 rtl
DsEventBank:            ; A8
 php
 cpx #$0C00
 bcs +
 plp
 jml !episodeBank
+
 plp
 lda.l DsEvents+2-$0C00,x
 rtl
ExitRange:              ; A16, D=$1D00
 lda.w $0100
 and #$01FF
 cmp.w #!proxy
 beq +
 asl
 tax
 lda.l $E50000,x
 sta $04
 lda.l $E50002,x
 sta $56
 rtl
+
 lda.l !room
 and #$00FF
 asl
 tax
 lda.l DsExitIndex,x
 sta $04
 lda.l DsExitIndex+2,x
 sta $56
 rtl
DsExitTaken:            ; A8, D=$1D00, $52 = byte 4 of the exit record; bit 5 marks a DS room as destination
 lda $52
 and #$20
 beq +
 lda.w $0112
 sta.l !room
 lda.b #!proxy
 sta.w $0112
 lda.b #!proxy>>8
 sta.w $0113
+
 jml !towerExit
TopRow:                 ; A8 X16: the highest row he stops in; in a DS room the top row itself, as on the DS
 lda.w $0100
 cmp.b #!proxy
 bne +
 lda.w $0101
 and.b #1
 beq +
 lda.w $1D1C
 rtl
+
 lda.w $1D1C
 inc
 rtl
FigureAhead:            ; A16 X16, X = the one who loads: his pointer to the next free place, the one before is kept ($0306 is the unpacker's, not in use yet)
 lda.w $1280,x
 sta.w $0306
 lda.b $71
 sta.w $1280,x
 rtl
FigureFound:            ; A8 X16, X = place in the list: who has the picture
 lda.w $0930,x
 cmp.b $6D
 bne +
 phx
 ldx.b $6D
 rep #$20
 lda.w $0306
 sta.w $1280,x            ; he himself: his pointer was right
 sep #$20
 plx
 lda.b $6D
+
 sec
 rtl
WorldRooms:
 incbin "ds_world_rooms.bin"
print "code ends ",pc
assert pc() <= !code+$300

incsrc "quest.asm"
incsrc "tilesets.asm"

org !tables
DsRecords:
 incbin "ds_records.bin"
DsMaps:
 incbin "ds_maps.bin"
DsEvents:
 incbin "ds_events.bin"
DsExitIndex:
 incbin "ds_exit_index.bin"
DsExits:
 incbin "ds_exits.bin"
print "tables end ",pc

; ==== the DS's new enemies: in the shared DS room number the enemy tables come from our copies (foes.py) ====
macro dsroom()                 ; Z set in a DS room; keeps A (both halves), X, Y and the register sizes on the stack
 php
 rep #$20
 pha
 lda.l $7E0100
 and #$01FF
 cmp.w #!proxy
endmacro
macro foe(name,op,original,copy)
<name>:
 %dsroom()
 beq ?ds
 pla
 plp
 <op>.l <original>,x
 rtl
?ds
 pla
 plp
 <op>.l <copy>,x
 rtl
endmacro
macro take(site,byte,address,name)
 org <site>
 assert read1(<site>) == <byte>
 assert read3(<site>+1) == <address>
 jsl <name>
endmacro
; a read that v0.36 already redirects: ours first, then its own
macro chain(site,copy)
 pushpc
 assert read1(<site>) == $22
 !target #= read3(<site>+1)
 org <site>
 jsl ?mine
 pullpc
?mine
 %dsroom()
 beq ?ds
 pla
 plp
 jml !target
?ds
 pla
 plp
 lda.l <copy>,x
 rtl
endmacro

org !foecode
%chain($FDB460,DsStats)
%chain($FDB46B,DsStats)
%chain($FDB476,DsStats)
%chain($FDB48E,DsStats)
%chain($FDB4B0,DsStats)
%chain($FDB4C5,DsStats)
%chain($C1AFD6,DsAiPointers)
%chain($C1B48C,DsAiPointers)
%chain($C046F7,DsActors+1)
%chain($C0471A,DsActors+2)
%chain($C0473B,DsActors+3)
%chain($C04764,DsActors+4)
%chain($C0476F,DsActors)
%chain($CCEAE0,DsActors+3)
%chain($CCEAE9,DsActors+1)
%chain($CCEB75,DsActors+4)
%chain($CCEBB0,DsActors+5)
%chain($CCEBB7,DsActors+6)
%chain($CCEBBE,DsActors+7)
%chain($CCEBC5,DsActors+8)
%chain($CCEBCC,DsActors+9)
%chain($CCEBD5,DsActors+9)
%foe(Reward0,lda,$CC5E00,DsRewards)
%foe(Reward2,lda,$CC5E02,DsRewards+2)
%foe(Reward4,lda,$CC5E04,DsRewards+4)
%foe(Reward5,lda,$CC5E05,DsRewards+5)
%foe(Reward5c,cmp,$CC5E05,DsRewards+5)
%foe(Reward6,lda,$CC5E06,DsRewards+6)
; Battle scripts. The same instructions also read equipment and tech data from bank CC, so our scripts answer only in a DS
; room, and only at addresses that hold scripts of enemies no DS room has (foes.py, AI_WINDOW).
!n = 0
while !n < 16
 AiByte!n:
  php
  jsr OurScript
  bcs +
  plp
  lda.l $CC0000+!n,x
  rtl
 +
  plp
  lda.l !ai+!n,x
  rtl
 AiTest!n:
  php
  jsr OurScript
  bcs +
  plp
  cmp.l $CC0000+!n,x
  rtl
 +
  plp
  cmp.l !ai+!n,x
  rtl
 !n #= !n+1
endwhile
OurScript:                     ; carry set: X points into our scripts. Keeps A, X, Y (the caller restores the flags)
 cpx.w #!aiwindow
 bcc .no
 cpx.w #AiEnd-!ai
 bcs .no
 rep #$20
 pha
 lda.l $7E0100
 and #$01FF
 cmp.w #!proxy
 beq .yes
 pla
.no
 clc
 rts
.yes
 pla
 sec
 rts
; colours: pointers of $8000 and up are in our bank. Same register results as the block move it replaces.
SpriteColours:
 php
 cpx #$8000
 lda #$0017
 bcs +
 db $54,$7E,$E4
 plp
 rtl
+
 db $54,$7E,!colours>>16
 plp
 rtl
ColourPointer:                 ; A16, $6D = object
 %dsroom()
 beq .ds
.original
 pla
 plp
 jml !colourPointer
.ds
 phx
 lda $6D
 tax
 lda $1101,x
 and #$00FF
 asl
 tax
 lda.l DsColourPointers,x
 plx
 cmp #$0000
 beq .original
 sta $01,s
 pla
 plp
 rtl
BattleMessage:                 ; which table of enemy messages: the DS rooms have their own (both made by misc.py, in bank CC)
 %dsroom()
 beq +
 ldx #$CBC9
 bra ++
+
 ldx.w #!dsmessages
++
 stx $020D
 sep #$20
 lda #$CC
 sta $020F
 rep #$20
 pla
 plp
 rtl
print "enemy code ends ",pc
assert pc() <= !foeend
%take($C1EA3A,$BF,$CC5E05,Reward5)
%take($C1EA53,$BF,$CC5E04,Reward4)
%take($C1FD7E,$BF,$CC5E05,Reward5)
%take($C1FD8D,$BF,$CC5E04,Reward4)
%take($FDABD6,$BF,$CC5E00,Reward0)
%take($FDABE1,$BF,$CC5E02,Reward2)
%take($FDABEF,$BF,$CC5E06,Reward6)
%take($FDAC08,$BF,$CC5E04,Reward4)
%take($FDAC10,$DF,$CC5E05,Reward5c)
org $CD0298
assert read4($CD0298) == $8ECBC9A2
assert read4($CD02A1) == $68020F8D
 jsl BattleMessage
 nop #9
incsrc "ds_sites.asm"          ; the battle script and colour reads, listed by build_rooms.py
org !foetables
DsStats:
 incbin "ds_stats.bin"
DsAiPointers:
 incbin "ds_ai_ptr.bin"
DsActors:
 incbin "ds_actors.bin"
DsRewards:
 incbin "ds_rewards.bin"
DsColourPointers:
 incbin "ds_pal_ptr.bin"
print "enemy tables end ",pc
assert pc() <= !foetablesend
org !ai+!aiwindow
 incbin "ds_ai.bin"
AiEnd:
org !colours
 incbin "ds_pal.bin"
incsrc "gear.asm"               ; what the new equipment does in a fight
incsrc "old.asm"                ; what has to go of v0.36
