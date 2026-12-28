org $C28881
 jsl GearClass
 rts
org $C288CA
 jsl GearSecondary
org $C288F2
 jsl GearPrimary
org $FDB033
 jml GearBattle
; All three equipment blocks have the same 6-byte stride.
org $C1CEB6
 nop #3
org $C1CECA
 dw $06a4
org $C1CEE8
 nop #3
org $C1CEFC
 dw $06a4
org $C1CEA0
 dw $4600
org $C1CED2
 dw $4600
org $C1CF04
 dw $4600
org $DCF900
GearClass:
 phx
 php
 sep #$30
 cmp #$7b
 bne +
 lda #$f2
 bra .acc
+
 cmp #$bc
 bne +
 lda #$f3
 bra .acc
+
 cmp #$e8
 bcc .short
 cmp #$ee
 bcc .armor
 cmp #$f2
 bcc .acc
 cmp #$f4
 bcs .short
 inc
 inc
.acc
 ldx #$03
 bra .end
.armor
 ldx #$01
 cmp #$ec
 bcc .end
 inx
 bra .end
.short
 cmp #$1d
 beq .body
 cmp #$1e
 beq .body
 cmp #$2c
 beq .helm
 cmp #$2d
 beq .helm
 ldx #$00
.loop
 cmp.l $c288a8,x
 bcc .found
 inx
 cpx #$04
 bcc .loop
.found
 sec
 sbc.l $c288a7,x
 bra .end
.body
 ldx #$01
 bra .mark
.helm
 ldx #$02
.mark
 ora #$80
.end
 sta.w $04ce
 stz.w $04cf
 txa
 sta.w $04cc
 stz.w $04cd
 plp
 plx
 rtl
GearSecondary:
 lda.w $04ce
 cmp #$00ee
 bcc .gear
 lda #$4180
 clc
 rtl
.gear
 cmp #$00e8
 bcc .low
 lda #$40d0
 clc
 rtl
.low
 cmp #$009d
 bcc .normal
 lda #$03a4
 clc
 rtl
.normal
 lda.l $ffcf0e,x
 rtl
GearPrimary:
 cpx #$0008
 bne +
 lda.w $04ce
 cmp #$0038
 bcc .normal
 lda #$fd80
 clc
 rtl
+
 lda.w $04ce
 cmp #$00ee
 bcc .gear
 lda #$4160
 clc
 rtl
.gear
 cmp #$00e8
 bcc .low
 lda #$43b8
 clc
 rtl
.low
 cmp #$009d
 bcc .normal
 cmp #$00ac
 bcs .head
 lda #$42d9
 clc
 rtl
.head
 lda #$42b2
 clc
 rtl
.normal
 lda.l $ffcf1d,x
 rtl
GearBattle:
 cmp #$7b
 beq .acc
 cmp #$bc
 beq .acc
 cmp #$e8
 bcc .short
 cmp #$ee
 bcs .acc
 jml NewRecord
.acc
 jml AccessoryRecord
.short
 cmp #$1d
 beq .a
 cmp #$1e
 beq .b
 cmp #$2c
 beq .c
 cmp #$2d
 beq .d
 cmp #$5a
 bcs .higher
 jml $fdb037
.higher
 jml $fdb052
.a
 ldx #$44b0
 bra .done
.b
 ldx #$44b3
 bra .done
.c
 ldx #$44b6
 bra .done
.d
 ldx #$44b9
.done
 tdc
 rtl
assert pc() <= $dcfa20

org $C28972
 jsl GearMatch
 bcc $1c
 nop #2
org $DCFA20
GearMatch:
 pha
 cmp #$f4
 bcs .miss
 cmp #$7b
 beq .acc
 cmp #$bc
 beq .acc
 cmp #$e8
 bcc .short
 cmp #$ee
 bcc .gear
.acc
 lda #$94
 bra .slot
.gear
 cmp #$ec
 bcs .helmet
 bra .armor
.short
 cmp #$1d
 beq .armor
 cmp #$1e
 beq .armor
 cmp #$2c
 beq .helmet
 cmp #$2d
 beq .helmet
 cmp $00
 bcc .miss
 cmp $01
 bcs .miss
 bra .hit
.armor
 lda #$5a
 bra .slot
.helmet
 lda #$7b
.slot
 cmp $00
 bne .miss
.hit
 sec
 pla
 rtl
.miss
 clc
 pla
 rtl

; The inventory Sort command traverses five ranges independently.
; Skip the reserved IDs during weapon and supply scans and insert them
; at the ends of their respective lists without altering the quantities.
org $C2ABE9
 jsl SortGroup
 rts
org $DCFA70
SortGroup:
 phx
 lda.l $c2ac17,x
 sta $00
 lda.l $c2ac12,x
 tax
.loop
 cpx #$7b
 beq .skip
 cpx #$bc
 beq .skip
 cpx #$e8
 bcs .skip
 cpx #$1d
 beq .skip
 cpx #$1e
 beq .skip
 cpx #$2c
 beq .skip
 cpx #$2d
 beq .skip
 jsr .insert
.skip
 inx
 dec $00
 bne .loop
 plx
 cpx #$00
 bne +
 phx
 ldx #$f4
.food
 jsr .insert
 inx
 cpx #$f9
 bcc .food
 plx
 rtl
+
 cpx #$04
 bne .old
 phx
 ldx #$ee
.more
 jsr .insert
 inx
 cpx #$f2
 bcc .more
 ldx #$7b
 jsr .insert
 ldx #$bc
 jsr .insert
 ldx #$f2
 jsr .insert
 inx
 jsr .insert
 plx
 rtl
.old
 cpx #$02
 beq .body
 cpx #$03
 bne .done
 phx
 ldx #$2c
 bra .extra
.body
 phx
 ldx #$1d
.extra
 jsr .insert
 inx
 jsr .insert
 cpx #$2d
 beq .caps
 ldx #$e8
 jsr .insert
 inx
 jsr .insert
 ldx #$ea
 bra .both
.caps
 ldx #$ec
.both
 jsr .insert
 inx
 jsr .insert
 plx
.done
 rtl
.insert
 lda.w $7700,x
 and #$08
 bne .exit
 lda.w $9890,x
 beq .exit
 sta.w $2400,y
 lda.w $9990,x
 sta.w $2500,y
 iny
.exit
 rts
assert pc() < $dcfb30
; The reserved item numbers have independent CC-bank gear records.
org $C1CEC6
 jsl GearAddr
 nop #2
org $C1CEF8
 jsl GearAddr
 nop #2
org $C29973
 jsl CacheNewGear
org $C2AB2B
 jml ExamineItem
org $C1FD0A
 jsl AddTraits
org $C1DD04
 jsl DefenseTraits
 nop #2

org $DCFB30
NewRecord:
 sec
 sbc #$e8
 rep #$20
 and #$00ff
 sta $28
 asl
 clc
 adc $28
 clc
 adc #$4670
 tax
 tdc
 sep #$20
 rtl
GearAddr:
 lda $2c
 cmp #$0570
 bcc .old
 clc
 adc #$40d0
 rtl
.old
 adc #$06a4
 rtl

CacheNewGear:
 php
 rep #$10
 sep #$20
 phx
 phy
 ldx #$0000
 rep #$20
 lda #$0000
 sep #$20
 ldy #$00e8
-
 lda.l $cc4643,x
 sta.w $7a00,y
 lda.l $cc4644,x
 sta.w $7b00,y
 txa
 lsr
 tax
 lda.l $cc4670,x
 sta.w $7c00,y
 txa
 asl
 clc
 adc #$06
 tax
 iny
 cpy #$00ee
 bcc -
 ldx #$0000
-
 lda.l MirrorIDs,x
 tay
 phx
 txa
 asl
 asl
 tax
 lda.l $cc453b,x
 sta.w $7a00,y
 lda #$00
 sta.w $7b00,y
 sta.w $7c00,y
 plx
 inx
 cpx #$0008
 bcc -
 jsl BadgeCache
 ply
 plx
 plp
 jml $fff813
ExamineItem:
 cmp #$bd
 bcc .equipment
 cmp #$e8
 bcc .supply
 cmp #$f4
 bcc .equipment
.supply
 jml $c2ab41
.equipment
 jml $c2ab2f

AddTraits:
 jsl $fdb555
 php
 phx
 pha
 ldx #$0000
.loop
 lda.w $5e57,x
 cmp #$f3
 bne +
 jsl $fdb3eb
+
 lda.w $5e54,x
 cmp #$ec
 bne .tiara
 lda.w $5e53,x
 ora #$02
 sta.w $5e53,x
 bra .next
.tiara
 cmp #$ed
 bne .next
 lda.w $5e52,x
 ora #$80
 sta.w $5e52,x
.next
 rep #$20
 txa
 clc
 adc #$0080
 tax
 sep #$20
 cpx #$0180
 bcc .loop
 pla
 plx
 plp
 rtl
DefenseTraits:
 php
 sep #$20
 cpx #$0180
 bcc .party
 jsl Arcana
 bra .restore
.party
 lda.w $5e55,x
 cmp #$e9
 beq .gown
 cmp #$ea
 bne .restore
 lda.w $b1f5
 cmp #$01
 bcc .test
 bne .enemy
 lda.w $b1f4
 bmi .enemy
.test
 lda.w $b190
 bra .element
.enemy
 lda.w $ae55
.element
 and #$f0
 beq .restore
 lda.w $b1fc
 bit #$41
 bne .restore
 stz.w $ad89
 stz.w $ad8a
 bra .restore
.gown
 lda.w $b1fc
 bit #$41
 bne .restore
 ; Subtract one third of the damage, rounded down. Keep other effects.
 rep #$20
 lda.w $ad89
 sta.l $004204
 sep #$20
 lda #$03
 sta.l $004206
 nop #9
 rep #$20
 lda.w $ad89
 sec
 sbc.l $004214
 sta.w $ad89
.restore
 plp
 lda.w $5e4e,x
 ora.w $5e53,x
 rtl
assert pc() <= $dcfd00

; Free two placeholder IDs that were discarded on add/load.
org $C287A0
 nop #2
org $C2999D
 nop #2
org $C1D878
 jsl EnemyType
org $C1D981
 jsl BasicType
 nop
org $DCFD00
MirrorIDs:
 db $ee,$ef,$f0,$f1,$7b,$bc,$f2,$f3
AccessoryRecord:
 cmp #$f2
 bcc .regular
 cmp #$f4
 bcs .old
 inc
 inc
 bra .new
.regular
 cmp #$7b
 bne +
 lda #$f2
+
 cmp #$bc
 bne +
 lda #$f3
+
 bra .new
.old
 jml $fdb052
.new
 sec
 sbc #$ee
 rep #$20
 and #$00ff
 asl
 asl
 clc
 adc #$4518
 tax
 tdc
 sep #$20
 rtl
; Each enemy action resets the per-target Rage Band counter chance.
; Preserve the original attack type until all three reactions have run.
BasicType:
 tdc
 tay
 sta.w $ae4f
 sta.w $ae55
 lda #$04
 bra SetMirrors
EnemyType:
 sta.w $ae55
 and #$f0
 pha
 lda.w $ae4d
 bpl +
 pla
 ora #$04
 bra SetMirrors
+
 pla
SetMirrors:
 phx
 pha
 ldx #$0000
.next
 lda.w $5e57,x
 cmp #$ef
 beq .sky
 cmp #$f0
 beq .sea
 cmp #$f1
 beq .sun
 cmp #$7b
 beq .dark
 cmp #$bc
 bne .skip
 lda #$04
 bra .test
.sky
 lda #$80
 bra .test
.sea
 lda #$20
 bra .test
.sun
 lda #$10
 bra .test
.dark
 lda #$40
.test
 and $01,s
 bne .no
 lda #$19
 bra .store
.no
 tdc
.store
 sta.w $5e7b,x
.skip
 rep #$20
 txa
 clc
 adc #$0080
 tax
 sep #$20
 cpx #$0180
 bcc .next
 pla
 plx
 tdc
 rtl
Arcana:
 lda.w $ae4e
 bpl .done
 lda.w $b1fc
 and #$41
 bne .done
 lda.w $5e46,x
 bmi .done
 phy
 ldy.w $b1f4
 cpy #$0180
 bcs .exit
 lda.w $5e57,y
 cmp #$ee
 bne .exit
 phx
 tdc
 tax
 lda #$64
 jsl $c1fdcb
 plx
 cmp #$0a
 bcs .exit
 rep #$20
 lda.w $5e30,x
 cmp #$0002
 bcc .end
 cmp #$2711
 bcs .end
 dec
 sta.w $ad89
.end
 tdc
 sep #$20
.exit
 ply
.done
 rtl
assert pc() < $dd0000

