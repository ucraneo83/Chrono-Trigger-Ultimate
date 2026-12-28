; Battle has its own renderer. Supply the same animation and frame
; descriptors selected by the field loader, including the hitboxes.
macro battleSprite(site,part,wide)
 pushpc
 org <site>
 assert read4(<site>) == $E4F600BF+(<part>*256)
 jsl ?read
 pullpc
?read
 if <wide> == 1
  lda.l $7E0100
  cmp #$01EC
  bne ?stock
  lda.l $7F003F
  and #$00FF
  bne ?use
  lda.l $7F003D
  and #$00FF
  cmp #$0009
 else
  lda.l $7E0101
  cmp #$01
  bne ?stock
  lda.l $7E0100
  cmp #$EC
  bne ?stock
  lda.l $7F003F
  bne ?use
  lda.l $7F003D
  cmp #$09
 endif
 bcs ?stock
?use
 lda.l $F0F600+<part>,x
 rtl
?stock
 lda.l $E4F600+<part>,x
 rtl
endmacro
org $FF2900
%battleSprite($CCEAE0,3,1)
%battleSprite($CCEAE9,1,1)
%battleSprite($CCEB75,4,0)
%battleSprite($CCEBB0,5,0)
%battleSprite($CCEBB7,6,0)
%battleSprite($CCEBBE,7,0)
%battleSprite($CCEBC5,8,0)
%battleSprite($CCEBCC,9,0)
%battleSprite($CCEBD5,9,0)
assert pc() < $FF2F00
