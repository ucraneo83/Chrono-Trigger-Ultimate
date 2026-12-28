incsrc "base36.asm"

org $C056E4
assert read4($C056E4) == $FCF9F0BF
jsl Episode
org $C056F3
assert read4($C056F3) == $FCF9F2BF
jsl EpisodeBank
org $C00097
assert read4($C00097) == $0400F0AD
jsl Scanner
nop
org $FF3740
; Vortex rooms share the room id, but each loads a separate packet.
Episode:
 cpx #$01B0
 bne .old
 lda.l $7E0100
 cmp #$01EC
 bne .old
 lda.l $7F003F
 and #$00FF
 cmp #$0007
 bcc .old
 cmp #$0030
 bcs .old
 cmp #$0020
 bcc +
 phx
 asl
 tax
 lda.l $E4B460,x
 plx
 rtl
+
 cmp #$0007
 bne .read
 jsr Awards
 lda #$0007
.read
 phx
 asl
 tax
 lda.l $E4CCA0,x
 plx
 rtl
.old
 lda.l $FCF9F0,x
 rtl
EpisodeBank:
 cpx #$01B0
 bne .old
 lda.l $7E0100
 cmp #$EC
 bne .old
 lda.l $7F003F
 cmp #$07
 bcc .old
 cmp #$30
 bcs .old
 cmp #$2d
 bcc .other
 lda #$E5
 rtl
.other
 cmp #$20
 bcc +
 lda #$E1
 rtl
+
 lda #$E4
 rtl
.old
 lda.l $FCF9F2,x
 rtl

; Character base, growth and equipped stats. Count only the portion below the cap.
macro improve(a,growth,add,cap)
 lda.l $7E0000+<a>
 cmp #<cap>
 bcs ?done
 clc
 adc #<add>
 cmp #<cap>
 bcc ?ok
 lda #<cap>
?ok
 pha
 sec
 sbc.l $7E0000+<a>
 pha
 clc
 adc.l $7E0000+<growth>
 sta.l $7E0000+<growth>
 pla
 clc
 adc.l $7E002B+<a>
 cmp #<cap>
 bcc ?eq
 lda #<cap>
?eq
 sta.l $7E002B+<a>
 pla
 sta.l $7E0000+<a>
?done
endmacro
Awards:
 sep #$20
 lda.l $7F0039
 cmp #$70
 beq +
 jmp .crono
+
 %improve($265D,$2681,$02,$10)
 %improve($265F,$2682,$05,$63)
 %improve($265C,$2680,$05,$63)
 lda #$71
 sta.l $7F0039
.crono
 lda.l $7F003A
 cmp #$70
 beq +
 jmp .lucca
+
 %improve($260D,$2631,$01,$10)
 %improve($260B,$262F,$05,$63)
 %improve($260F,$2632,$05,$63)
 lda #$71
 sta.l $7F003A
.lucca
 lda.l $7F003B
 cmp #$70
 beq +
 jmp .done
+
 %improve($26AD,$26D1,$03,$10)
 %improve($26AE,$26D4,$05,$63)
 %improve($26AC,$26D0,$05,$63)
 lda #$71
 sta.l $7F003B
.done
 rep #$20
 rts

; Only check the SNES joypad in the lab while the terminal is armed.
Scanner:
 jml Scan19
OldScan:
 lda.l $7E0100
 cmp #$EC
 bne .return
 lda.l $7E0101
 cmp #$01
 bne .return
 lda.l $7F003F
 cmp #$14
 bne .return
 lda.l $7F003C
 beq .return
 cmp #$05
 bcs .return
 phx
 rep #$20
 and #$00FF
 asl
 tax
 lda.l $004218
 and #$80F0
 beq .release
 sep #$20
 lda.l $7F0038
 bne .end
 lda #$01
 sta.l $7F0038
 rep #$20
 lda.l $004218
 and #$80F0
 cmp.l Keys-2,x
 sep #$20
 bne .miss
 lda.l $7F003C
 inc
 bra .write
.miss
 lda #$01
.write
 sta.l $7F003C
 bra .end
.release
 sep #$20
 lda #$00
 sta.l $7F0038
.end
 plx
.return
 lda.w $00F0
 tsb $51
 rtl
Keys:
 dw $8000,$0080,$0020,$0020

; Use the original party graphics only for the three doppelgangers.
macro shade(site,part)
 pushpc
 org <site>
 assert read4(<site>) == $E4F600BF+(<part>*256)
 jsl Shade<part>
 pullpc
Shade<part>:
 lda.l $7E0100
 cmp #$EC
 bne ?normal
 lda.l $7E0101
 cmp #$01
 bne ?normal
 lda.l $7F003F
 bne ?patch
 lda.l $7F003D
 cmp #$09
 bcs ?normal
?patch
 lda.l $F0F600+<part>,x
 rtl
?normal
 lda.l $E4F600+<part>,x
 rtl
endmacro
%shade($C046F7,1)
%shade($C0471A,2)
%shade($C0473B,3)
%shade($C04764,4)
%shade($C0476F,0)
assert pc() <= $FF3FB0

org $C04777
assert read4($C04777) == $C91101BD
jsl RawActor
nop
org $FF3C50
RawActor:
 lda.l $7E0100
 cmp #$EC
 bne .regular
 lda.l $7E0101
 cmp #$01
 bne .regular
 lda.l $7F003F
 cmp #$07
 bcc .regular
 lda $1101,x
 cmp #$9E
 bcc .regular
 cmp #$A1
 bcs .regular
 sec
 rtl
.regular
 lda $1101,x
 cmp #$F8
 rtl
assert pc() < $FF3FB0
; Use a private AI script for each Vortex boss. Vanilla scripts are unchanged.
org $C1AFD6
assert read4($C1AFD6) == $CC8B08BF
jsl Strategy
org $C1B48C
assert read4($C1B48C) == $CC8B08BF
jsl Strategy
org $FF3D00
Strategy:
 lda.l $7E0100
 cmp #$01EC
 bne .stock
 lda.l $7F003F
 and #$00ff
 cmp #$0001
 bne +
 cpx #$00be
 bne .stock
 bra .lookup
+
 cmp #$0006
 bcc .stock
.lookup
 lda.l $FF2400,x
 bne .custom
.stock
 lda.l $CC8B08,x
.custom
 rtl
assert pc() < $FF4000


incsrc "sprite06.inc"
incsrc "hue5.inc"

incsrc "roster.inc"

incsrc "arena22.asm"

incsrc "native22.asm"

incsrc "slots18.asm"
incsrc "journal20.asm"
incsrc "shop22.asm"

incsrc "gear18.asm"
incsrc "badges18.asm"
incsrc "food18.asm"
incsrc "passages25.asm"
incsrc "league22.asm"
incsrc "forms22.asm"
incsrc "display22.asm"

incsrc "dialog35.asm"
incsrc "lookout36.asm"
