; Redirect the southern exit of the second hall during the story quest.
org $C09D24
assert read4($C09D24) == $090117AD
assert read1($C09D28) == $80
jsl TowerExit
nop

org $C5FC00
TowerExit:
 lda.w $0100
 cmp #$ec
 bne .request
 lda.w $0101
 cmp #$01
 bne .request
 lda.l $7f003f
 cmp #$2c
 bne .request
 lda.l $7f003e
 cmp #$2a
 bne .request
 lda.w $0112
 cmp #$eb
 bne .request
 lda.w $0113
 cmp #$01
 bne .request
 ; Room 569, on the landing beneath its eastern stairs.
 lda #$2f
 sta.l $7f003f
 lda #$ec
 sta.w $0112
 lda #$0f
 sta.w $0114
 lda #$09
 sta.w $0115
.request
 lda.w $0117
 ora #$80
 rtl
assert pc() < $C5FD00


