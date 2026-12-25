#include "sb.h"
/* The loops that run for every shot, bullet and alien in every frame, in assembly. All in the first bank.
   High memory FFC0-FFCF is their scratch pad. */
shot __at(0xC480) sh[NS]; u8 __at(0xC580) box[4]; u8 __at(0xC590) shl[NS]; u8 __at(0xFFD0) shot_look[10]; bullet __at(0xC600) bu[NB]; alien __at(0xC700) en[NE];
u8 sh_ev, bu_ev, rot, shx, shy;

/* A = speed, HL = place (low, high): adds a sixteenth of the speed. Out: HL two further, A = the new pixel. Uses DE */
void adv1(void) __naked NONBANKED {
  __asm
    swap a
    ld e, a
    and a, #0x0F
    bit 3, a
    jr z, 1$
    or a, #0xF0
1$:
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ret
  __endasm;
}

/* the soldiers' bullets. Leaves in ev: 1 out of time, 2 wall, 0x80+n alien n. Outside the screen they are gone, except the grenade, which comes back */
void bullets_fly(void) __naked NONBANKED {
  __asm
    xor a
    ld (_bu_ev), a
    ld hl, #0xC600
    ld b, #16
1$:
    ld a, (hl)
    or a
    jp z, 7$
    cp a, #8
    jp nc, 7$
    push bc
    ld c, l
    ld a, l
    add a, #7
    ld l, a
    dec (hl)
    jr nz, 2$
    ld a, c
    add a, #15
    ld l, a
    ld (hl), #1
    ld a, #1
    ld (_bu_ev), a
    ld a, c
    add a, #7
    ld l, a
2$:
    dec l
    ld a, (hl-)
    ld b, a                ; vy
    ld a, (hl)
    ld l, c
    inc l
    call _adv1
    ldh (0xC0), a
    ld a, b
    call _adv1
    ld e, a
    ld a, (_camy)
    ld d, a
    ld a, e
    sub a, d
    add a, #16
    cp a, #160
    jr nc, 8$
    ldh a, (0xC0)
    ld b, a
    ld a, (_camx)
    ld d, a
    ld a, b
    sub a, d
    add a, #8
    cp a, #176
    jr nc, 8$
3$:
    ld a, e
    and a, #0xF8
    ld l, a
    ld h, #0x34
    add hl, hl
    add hl, hl
    ld a, b
    rrca
    rrca
    rrca
    and a, #0x1F
    or a, l
    ld l, a
    ld a, #2
    bit 0, (hl)
    jr nz, 4$
    ld a, (_tick)
    swap a
    xor a, c
    and a, #0x10
    jr nz, 6$              ; aliens: every other frame is enough at this speed
    ld a, b
    push bc
    call _scan
    pop bc
    cp a, #0xFF
    jr z, 6$
    or a, #0x80
4$:
    ld b, a
    ld h, #0xC6
    ld a, c
    add a, #15
    ld l, a
    ld (hl), b
    ld a, #1
    ld (_bu_ev), a
6$:
    ld h, #0xC6
    ld l, c
    pop bc
7$:
    ld a, l
    add a, #16
    ld l, a
    dec b
    jp nz, 1$
    ret
8$:                        ; outside
    ld h, #0xC6
    ld l, c
    ld a, (hl)
    cp a, #7
    jr z, 6$
    ld (hl), #0
    jr 6$
  __endasm;
}

/* alien shots: 32 of 8 bytes, from C480 to C57F, read in one go. box: x, y of both soldiers' lights (y 240: can't be hit). Marks: 0x80 wall,
   0x40 / 0x20 soldier 0 / 1, 0x10 it came near one of them for the first time (0x08 stays on). Gold (4) flies through everything. The marked
   ones are listed in shl: low byte of the place, bit 0 for the page; sh_ev counts them. A wall is looked for in every second step.
   FFC1, FFC2: x+12 of the soldiers; FFC3, FFC4: the screen; FFCB: near */
void shots_fly(void) __naked NONBANKED {
  __asm
    xor a
    ld (_sh_ev), a
    ld hl, #0xC580
    ld a, (hl+)
    add a, #12
    ldh (0xC1), a
    inc l
    ld a, (hl)
    add a, #12
    ldh (0xC2), a
    ld a, (_camx)
    ldh (0xC3), a
    ld a, (_camy)
    ldh (0xC4), a
    ld a, (_tick)
    swap a
    rrca
    ldh (0xC5), a          ; bit 3: this frame or the next
    ld hl, #0xC480
1$:
    ld a, (hl)
    or a
    jp z, 6$
    ld c, a
    inc l
    dec (hl)
    jp z, 5$
    inc l
    ld a, (hl+)
    swap a
    ld e, a
    and a, #0x0F
    xor a, #0x08
    sub a, #0x08
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ld b, a
    ld a, (hl+)
    swap a
    ld e, a
    and a, #0x0F
    xor a, #0x08
    sub a, #0x08
    ld d, a
    ld a, e
    and a, #0xF0
    add a, (hl)
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ld e, a                ; B, E: where it is now; HL: the next one
    ldh a, (0xC3)
    ld d, a
    ld a, b
    sub a, d
    add a, #8
    cp a, #176
    jr nc, 12$
    ldh a, (0xC4)
    ld d, a
    ld a, e
    sub a, d
    add a, #20
    cp a, #156
    jr nc, 12$
    ldh a, (0xC1)
    sub a, b
    cp a, #26
    jr c, 7$
    ldh a, (0xC2)
    sub a, b
    cp a, #26
    jr c, 7$
3$:
    bit 2, c
    jr nz, 4$
    ldh a, (0xC5)
    xor a, l
    and a, #8
    jr nz, 4$
    push hl
    ld a, e
    and a, #0xF8
    ld l, a
    ld h, #0x34
    add hl, hl
    add hl, hl
    ld a, b
    rrca
    rrca
    rrca
    and a, #0x1F
    or a, l
    ld l, a
    bit 0, (hl)
    pop hl
    jr z, 4$
    ld d, #0x80
    call 20$
4$:
    ld a, l
    cp a, #0x80
    jp nz, 1$
    ld a, h
    cp a, #0xC5
    jp nz, 1$
    ret
5$:                       ; its time is over
    dec l
    ld (hl), #0
6$:
    ld a, l
    add a, #8
    ld l, a
    jr nc, 4$
    inc h
    jr 4$
7$:
    call 21$
    jr 4$
12$:                      ; outside the screen
    ld a, l
    sub a, #8
    ld e, a
    ld a, h
    sbc a, #0
    ld d, a
    xor a
    ld (de), a
    jr 4$
20$:                       ; the shot before HL gets the mark D and goes on the list
    push hl
    ld a, l
    sub a, #8
    ld l, a
    jr nc, 22$
    dec h
22$:
    ld a, (hl)
    or a, d
    ld (hl), a
    ld a, h
    and a, #1
    or a, l
    ld c, a
    ld a, (_sh_ev)
    inc a
    ld (_sh_ev), a
    add a, #0x8F
    ld e, a
    ld d, #0xC5
    ld a, c
    ld (de), a
    pop hl
    ret
21$:                       ; a soldier may be near the shot at B, E of kind C
    bit 2, c
    ret nz
    push hl
    ld a, e
    and a, #0xF8
    ld l, a
    ld h, #0x34
    add hl, hl
    add hl, hl
    ld a, b
    rrca
    rrca
    rrca
    and a, #0x1F
    or a, l
    ld l, a
    ld d, #0x80
    bit 0, (hl)
    jr nz, 24$
    xor a
    ldh (0xCB), a
    ld hl, #0xC580
    ld d, #0x40
    call 28$
    jr c, 24$
    ld l, #0x82
    ld d, #0x20
    call 28$
    jr c, 24$
    pop hl
    ldh a, (0xCB)
    or a
    ret z
    bit 3, c
    ret nz
    ld d, #0x18
    jr 20$
24$:
    pop hl
    jr 20$
28$:                       ; the point B, E and the light at HL. Carry: hit. FFCB: only near
    ld a, b
    sub a, (hl)
    add a, #13
    cp a, #26
    ret nc
    ldh (0xCD), a
    inc l
    ld a, e
    sub a, (hl)
    add a, #14
    cp a, #28
    ret nc
    ld l, a
    ldh a, (0xCD)
    sub a, #10             ; the light: 6 wide, 8 high
    cp a, #6
    jr nc, 30$
    ld a, l
    sub a, #10
    cp a, #8
    ret c
30$:
    ld l, #0x80
    ld a, #1
    ldh (0xCB), a
    or a
    ret
  __endasm;
}

/* puts all aliens into the sprite table, starting with another one each frame, so that on a crowded line everyone gets a turn. kg: for each
   kind the first piece when it looks right and when it looks left, the top, pieces across and down. Looking left the pieces go the other way, mirrored */
void aliens_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld a, (_rot)
    ld h, #0xC7
    cp a, #8
    jr c, 1$
    inc h
1$:
    and a, #7
    swap a
    add a, a
    ld l, a
    ld b, #12
2$:
    ld a, (hl)
    or a
    jp z, 20$
    push hl
    ldh (0xC3), a          ; kind
    ld a, l
    add a, #16
    ld l, a
    ld a, (hl+)
    or a
    jp z, 19$
    ldh (0xC4), a          ; colours
    ld a, (hl)
    ldh (0xC5), a          ; first piece
    ld a, l
    sub a, #12
    ld l, a
    ld a, (_shx)
    ld c, a
    ld a, (hl+)
    sub a, c
    ld c, a
    add a, #24
    cp a, #208
    jp nc, 19$
    ld a, c
    ldh (0xC7), a          ; x on the screen
    inc l
    ld a, (_shy)
    ld c, a
    ld a, (hl)
    sub a, c
    ld c, a
    add a, #8
    cp a, #180
    jp nc, 19$
    ld a, c
    ldh (0xC8), a
    push de
    ldh a, (0xC3)
    ld l, a
    ld h, #0
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, #_kg
    add hl, de
    pop de
    ldh a, (0xC4)
    bit 5, a
    ld c, #8
    jr z, 3$
    inc hl
    ld c, #0xF8
3$:
    ldh a, (0xC7)
    add a, (hl)
    ldh (0xC7), a
    inc hl
    bit 7, c
    jr nz, 4$
    inc hl
4$:
    ldh a, (0xC8)
    add a, (hl)
    ldh (0xC8), a
    inc hl
    ld a, c
    ldh (0xC6), a          ; to the next piece
    ld a, (hl+)
    ldh (0xC9), a
    ld h, (hl)             ; H: rows
    ld a, e                ; room for eight more at most
    cp a, #132
    jr nc, 19$
5$:
    ldh a, (0xC9)
    ld l, a                ; L: across
    ldh a, (0xC7)
    ld c, a
6$:
    ldh a, (0xC8)
    ld (de), a
    inc e
    ld a, c
    ld (de), a
    ldh a, (0xC6)
    add a, c
    ld c, a
    inc e
    ldh a, (0xC5)
    ld (de), a
    add a, #2
    ldh (0xC5), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    dec l
    jr nz, 6$
    dec h
    jr z, 19$
    ldh a, (0xC8)
    add a, #16
    ldh (0xC8), a
    jr 5$
19$:
    pop hl
20$:
    ld a, l
    add a, #32
    ld l, a
    jr nc, 21$
    inc h
21$:
    ld a, h
    cp a, #0xC8
    jr nz, 22$
    bit 7, l
    jr z, 22$
    ld hl, #0xC700         ; after the twelfth comes the first
22$:
    dec b
    jp nz, 2$
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}

/* copies an alien, DE to BC (both on 32-byte lines): work on one at a fixed place is twice as quick */
void copy32(const void *from, void *to) __naked NONBANKED {
  from; to;
  __asm
    ld h, d
    ld l, e
    ld d, b
    ld e, c
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, (hl+)
    ld (de), a
    inc e
    ret
  __endasm;
}

/* bullets with one plain picture */
void bullets_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld hl, #0xC600
    ld b, #16
1$:
    ld a, (hl)
    or a
    jr z, 3$
    ld a, e
    cp a, #160
    jr nc, 9$
    ld c, l
    ld a, l
    add a, #13
    ld l, a
    ld a, (hl-)
    or a
    jr z, 2$
    ldh (0xC4), a
    inc l
    inc l
    ld a, (hl)
    ldh (0xC5), a
    ld a, c
    add a, #2
    ld l, a
    ld a, (_shx)
    cpl
    add a, #5
    add a, (hl)            ; x - shx + 4
    cp a, #172
    jr nc, 2$
    ldh (0xC6), a
    inc l
    inc l
    ld a, (_shy)
    cpl
    add a, #9
    add a, (hl)
    cp a, #160
    jr nc, 2$
    ld (de), a
    inc e
    ldh (0xC7), a
    ldh a, (0xC5)
    bit 4, a
    jr nz, 5$
    ldh a, (0xC6)
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
2$:
    ld l, c
3$:
    ld a, l
    add a, #16
    ld l, a
    dec b
    jr nz, 1$
9$:
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
5$:                        ; a wide one: two pieces, turned over the right one comes first
    and a, #0xEF
    ldh (0xC5), a
    bit 3, a
    jr nz, 7$
    and a, #0x20
    swap a
    ld h, a                ; 2 or 0
    ldh a, (0xC6)
    sub a, #4
    ld (de), a
    inc e
    ldh a, (0xC4)
    add a, h
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    ld a, e
    cp a, #160
    jr nc, 6$
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    add a, #4
    ld (de), a
    inc e
    ldh a, (0xC4)
    add a, #2
    sub a, h
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
6$:
    ld h, #0xC6
    jr 2$
7$:                        ; one half of it, and the same in the mirror
    res 3, a
    ldh (0xC5), a
    ldh a, (0xC6)
    sub a, #4
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    ld a, e
    cp a, #160
    jp nc, 2$
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    add a, #4
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    xor a, #0x20
    ld (de), a
    inc e
    jp 2$
  __endasm;
}
void shots_draw(void) __naked NONBANKED {
  __asm
    ld a, (_shx)
    cpl
    add a, #5
    ldh (0xC6), a
    ld a, (_shy)
    cpl
    add a, #9
    ldh (0xC7), a
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    cp a, #160
    ret nc
    ld d, #0xC0
    ld hl, #0xC480
1$:
    ld a, (hl)
    or a
    jr z, 2$
    ld c, a
    ld a, l
    add a, #4
    ld l, a
    ldh a, (0xC6)
    add a, (hl)
    cp a, #172
    jr nc, 2$
    ld b, a
    inc l
    inc l
    inc l
    ldh a, (0xC7)
    add a, (hl)
    cp a, #160
    jr nc, 2$
    ld (de), a
    inc e
    ld a, b
    ld (de), a
    inc e
    ld a, c                ; its look: two bytes for each kind in high memory, with what changes from frame to frame put in by draw()
    and a, #7
    add a, a
    add a, #0xD0
    ld c, a
    ldh a, (c)
    ld (de), a
    inc e
    inc c
    ldh a, (c)
    ld (de), a
    inc e
    ld a, e
    cp a, #160
    jr nc, 3$
2$:
    ld a, l
    or a, #7
    ld l, a
    inc hl
    ld a, l
    cp a, #0x80
    jr nz, 1$
    ld a, h
    cp a, #0xC5
    jr nz, 1$
3$:
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}

/* sparks, smoke, blood, rings: counts them down and draws them. m: 0 one piece, 1 two, 2 mirrored; 0x80 every other frame,
   0x40 rises, 0x20 another picture near the end, 0x10 flips about */
void fx_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld hl, #_fx
    ld b, #14
1$:
    ld a, (hl)
    or a
    jp z, 9$
    cp a, #8
    jp z, 9$
    push hl
    inc hl
    ld a, (_shx)
    cpl
    add a, #5
    add a, (hl)
    ldh (0xC6), a
    inc hl
    ld a, (_shy)
    cpl
    add a, #9
    add a, (hl)
    ldh (0xC7), a
    inc hl
    ld a, (hl)
    dec a
    ld (hl), a
    ld c, a
    jr nz, 2$
    pop hl
    push hl
    ld (hl), #0
    jp 8$
2$:
    inc hl
    inc hl
    inc hl
    inc hl
    ld a, (hl)
    ldh (0xC8), a
    bit 7, a
    jr z, 3$
    bit 0, c
    jp z, 8$
    bit 6, a
    jr z, 3$
    pop hl
    push hl
    inc hl
    inc hl
    dec (hl)
    inc hl
    inc hl
    inc hl
    inc hl
    inc hl
3$:
    dec hl
    dec hl
    bit 5, a
    jr z, 4$
    ld a, c
    cp a, #6
    jr nz, 4$
    ld a, (hl)
    add a, #4
    ld (hl), a
4$:
    ld a, (hl+)
    ldh (0xC4), a
    ld a, (hl)
    ldh (0xC5), a
    ldh a, (0xC6)
    cp a, #173
    jr nc, 8$
    ldh a, (0xC7)
    cp a, #161
    jr nc, 8$
    ld a, e
    cp a, #160
    jr nc, 8$
    ldh a, (0xC8)
    bit 4, a
    jp z, 5$
    bit 0, c
    jp z, 5$
    ldh a, (0xC5)
    xor a, #0x60
    ldh (0xC5), a
    ldh a, (0xC8)
5$:
    and a, #3
    ld c, a
    jr z, 6$
    ldh a, (0xC6)
    sub a, #4
    ldh (0xC6), a
6$:
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    ld (de), a
    inc e
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    ld a, c
    or a
    jr z, 8$
    ld a, e
    cp a, #160
    jr nc, 8$
    ldh a, (0xC7)
    ld (de), a
    inc e
    ldh a, (0xC6)
    add a, #8
    ld (de), a
    inc e
    dec c
    jr nz, 7$
    ldh a, (0xC4)
    add a, #2
    ld (de), a
    inc e
    ldh a, (0xC5)
    ld (de), a
    inc e
    jr 8$
7$:
    ldh a, (0xC4)
    ld (de), a
    inc e
    ldh a, (0xC5)
    xor a, #0x20
    ld (de), a
    inc e
8$:
    pop hl
9$:
    ld a, l
    add a, #8
    ld l, a
    jr nc, 10$
    inc h
10$:
    dec b
    jp nz, 1$
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}

/* rain, ash, snow: seven points that drift and come back in on the other side */
u8 wx_dx, wx_dy, wx_t, wx_a, wx_n; static u8 wpt[14] = { 10,20, 48,130, 90,60, 134,100, 160,30, 70,150, 120,8 };
void weather_draw(void) __naked NONBANKED {
  __asm
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld a, (_wx_n)
    ld b, a
    ld hl, #_wpt
1$:
    ld a, (_wx_dx)
    add a, (hl)
    ld (hl+), a
    ld c, a
    ld a, (_wx_dy)
    add a, (hl)
    cp a, #168
    jr c, 3$
    cp a, #212
    jr c, 2$
    sub a, #88             ; above the top: in at the bottom
    jr 4$
2$:
    sub a, #168
4$:
    dec hl
    push af
    ld a, c
    add a, #61             ; somewhere else, so it never looks like a pattern
    ld c, a
    ld (hl+), a
    pop af
3$:
    ld (hl+), a
    ld a, c
    cp a, #168
    jr nc, 5$
    dec hl                 ; only now: nobody clears half a sprite behind the last one
    ld a, (hl+)
    ld (de), a
    inc e
    ld a, c
    ld (de), a
    inc e
    ld a, (_wx_t)
    ld (de), a
    inc e
    ld a, (_wx_a)
    ld (de), a
    inc e
5$:
    dec b
    jr nz, 1$
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}
