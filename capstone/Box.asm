// Box.asm for Roll No: 2501010216 (K = 16)
// Start Row = 16 -> Address = 16384 + (32 * 16) = 16896
// Height = 20 rows
// Width = ((16 mod 4) + 1) = 1 word (16 pixels) wide from left edge

(MAIN_LOOP)
    @KBD
    D=M
    @KEY_PRESSED
    D;JNE       // key pressed -> draw black

    @color
    M=0         // key released -> draw white
    @DRAW_BOX
    0;JMP

(KEY_PRESSED)
    @color
    M=-1        // -1 = 16 black pixels

(DRAW_BOX)
    @16896      // SCREEN + 32 * 16
    D=A
    @rowAddr
    M=D

    @20         // height = 20 rows
    D=A
    @rowsLeft
    M=D

(ROW_LOOP)
    @rowsLeft
    D=M
    @MAIN_LOOP
    D;JLE       // all rows done -> back to key check

    @color
    D=M
    @rowAddr
    A=M
    M=D         // paint the one word in this row

    @32
    D=A
    @rowAddr
    M=D+M       // next row (+32)
    @rowsLeft
    M=M-1
    @ROW_LOOP
    0;JMP