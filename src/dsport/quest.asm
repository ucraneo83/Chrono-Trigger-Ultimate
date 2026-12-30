; The DS's twelve quest items. There are no free item numbers left for all of them, so each is a bit at $7F01B0 (saved, unused by
; the original); scripts set, clear and test the bit (convert.py). When the menu opens, those held are listed under $F9-$FE.
!held = $7F01B0
%wrap($C29973,gearCache,QuestCache)
%wrap($C2B091,badgeType,QuestType)
%wrap($C2F317,badgeDesc,QuestDesc)
org $C2F31D                    ; the bank of the description is set in QuestDesc now
assert read4($C2F31D) == $0F8DCCA9
 nop #5
org $C299A3
assert read2($C299A3) == $F9C9
 cmp #$FF
org $C2ADF6
assert read3($C2ADF6) == $00F9A0
 ldy #$00FF
org $C2DEF4
assert read2($C2DEF4) == $F9C9
 cmp #$FF

; treasure chests of the DS rooms (chests.py): their list per room, and the two quest items that lie in chests
org $C0A74A
assert read4($C0A74A) == $F5F002BF
 jsl ChestEnd
org $C0A750
assert read4($C0A750) == $F5F000BF
 jsl ChestStart
%fetch($C01E18,$F500,0,Chest0)
%fetch($C0A75D,$F500,0,Chest0)
%fetch($C0A771,$F500,0,Chest0)
%fetch($C01E58,$F500,2,Chest2)
%fetch($C0A763,$F500,2,Chest2)
org $C01E72
assert read4($C01E72) == $C1800322
 jsl ChestItem
%wrap($C25BB8,badgeName,QuestName)

org !quest
QuestSaid:                     ; first in this bank: arena.asm is assembled on its own and calls the address. A8 = $30 + number of a quest item the script has just given (command FD 30-3B): the message names it
 php
 rep #$30
 and #$000F
 tax
 lda.w #$0001
-
 dex
 bmi +
 asl a
 bra -
+
 dec a
 and.l !held
 jmp CountHeld
ChestStart:                    ; A16, X = room * 2
 cpx.w #!proxy*2
 beq +
 lda.l $F5F000,x
 rtl
+
 phx
 lda.l !room
 and #$00FF
 asl #2
 tax
 lda.l DsChestPtr,x
 plx
 rtl
ChestEnd:
 cpx.w #!proxy*2
 beq +
 lda.l $F5F002,x
 rtl
+
 phx
 lda.l !room
 and #$00FF
 asl #2
 tax
 lda.l DsChestPtr+2,x
 plx
 rtl
macro chest(name,n)            ; A16, X = record address. The DS's records are numbered on from the original's 249 ($F7E6) but lie here
<name>:
 lda.l $7E0100
 and #$01FF
 cmp.w #!proxy
 beq +
 lda.l $F50000+<n>,x
 rtl
+
 lda.l DsChestList-$F7E6+<n>,x
 rtl
endmacro
%chest(Chest0,0)
%chest(Chest2,2)
ChestItem:                     ; A8 = 1 (add item), X16 Y = item; $7F0200 = item for the message
 cpy #$00F9
 bcs +
 jml $C18003
+
 php
 rep #$30
 lda.w #$0400                  ; bit 10: Rusted Blade
 cpy #$00F9
 beq +
 lda.w #$0080                  ; bit 7: Steel Ingot
+
 pha
 ora.l !held
 sta.l !held
 pla                           ; how many held ones come before it: that is its number in the list
 dec a
 and.l !held
 and #$0FFF
CountHeld:
 ldy #$00F9
-
 lsr a
 bcc +
 iny
+
 cmp #$0000
 bne -
 tya
 sta.l $7F0200
 plp
 rtl
QuestName:                     ; A16 = 11 * item, carry clear: address of its name's first letter in bank CC
 cmp.w #$F9*11
 bcc .old
 cmp.w #$FF*11
 bcs .old
 phx
 ldx #$0000
 sec
 sbc.w #$F9*11
-
 beq +
 inx
 sec
 sbc.w #11
 bra -
+
 sep #$20
 txa
 jsr NthQuest
 rep #$20
 and #$00FF
 asl a
 tax
 lda.l QuestNames,x
 inc a
 plx
 rtl
.old
 jml !badgeName
NthQuest:                      ; A8 = n: which quest item is the n-th one held ($FF: none). Leaves A8 X16
 phy
 phx
 rep #$30
 and #$00FF
 tay
 ldx #$0000
 lda.l !held
 and #$0FFF
-
 lsr a
 bcc +
 dey
 bmi .found
+
 inx
 cpx #$000C
 bcc -
 ldx #$00FF
.found
 txa
 sep #$20
 plx
 ply
 rts
QuestCache:                    ; A8 X16, DB=$7E, the menu's item tables have just been built
 jsl !gearCache
 php
 phb
 rep #$30
 pha
 phx
 phy
 sep #$20
 lda #$7E
 pha
 plb
 ldy #$00F9
.item
 lda.w $7700+$D6               ; everything as for the Pendant, except the name
 sta.w $7700,y
 lda.w $7A00+$D6
 sta.w $7A00,y
 lda.w $7B00+$D6
 sta.w $7B00,y
 lda.w $7C00+$D6
 sta.w $7C00,y
 tya
 sec
 sbc #$F9
 jsr NthQuest
 pha
 rep #$20
 and #$00FF
 asl a
 tax
 lda #$0000
 cpx #$0018
 bcs +
 lda.l QuestNames,x
+
 pha
 tya
 asl a
 tax
 pla
 sta.w $7D00,x
 lda.w $7800+($D6*2)
 sta.w $7800,x
 sep #$20
 tya
 ldx #$0000
-
 cmp.w $2400,x
 beq .there
 inx
 cpx #$0100
 bcc -
 pla
 cmp #$FF
 beq .next
 ldx #$0000                    ; held but not listed: into the first empty place
-
 lda.w $2400,x
 beq .put
 inx
 cpx #$0100
 bcc -
 bra .next
.put
 tya
 sta.w $2400,x
 lda #$01
 sta.w $2500,x
 bra .next
.there
 pla
 cmp #$FF
 bne .next
 stz.w $2400,x                 ; listed but no longer held
 stz.w $2500,x
.next
 iny
 cpy #$00FF
 bcs +
 brl .item
+
 rep #$30
 ply
 plx
 pla
 plb
 plp
 rtl
QuestType:                     ; A16, X = item * 2
 cpx #$01F2
 bcs +
 jml !badgeType
+
 lda.l $FFB310+($D6*2)
 rtl
QuestDesc:                     ; A8 = item: table of descriptions in $020D-F
 cmp #$F9
 bcc .old
 cmp #$FF
 bcs .old
 php
 rep #$10
 pha
 sec
 sbc #$F9
 jsr NthQuest
 rep #$20
 and #$00FF
 asl a
 clc
 adc.w #QuestDescs
 sta.w $020D
 sep #$20
 pla
 rep #$20
 and #$00FF
 asl a
 eor #$FFFF
 sec
 adc.w $020D                   ; the reader adds item * 2
 sta.w $020D
 sep #$20
 lda.b #QuestDescs>>16
 sta.w $020F
 plp
 rtl
.old                           ; one table for all other items (misc.py)
 rep #$20
 lda.w #!itemdesc
 sta.w $020D
 sep #$20
 lda.b #!itemdesc>>16
 sta.w $020F
 rtl
; for dsrooms.asm, whose own part is full
LargePose:              ; A8, X = object: carry set for a fixed pose in a room of the original
 lda.w $1780,x
 cmp #$03
 bne +
 lda.w $0100
 cmp.b #!proxy
 bne ++
 lda.w $0101
 and.b #1
 beq ++
+
 clc
 rtl
++
 sec
 rtl
print "quest code ends ",pc
QuestNames:
 incbin "ds_quest_names.bin"
DsChestList:
 incbin "ds_chest_list.bin"
DsChestPtr:
 incbin "ds_chest_ptr.bin"
incsrc "names.asm"
org !questtext
QuestDescs:
 incbin "ds_quest_descs.bin"
assert pc() <= !questend
