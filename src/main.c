#include "sb.h"
#include "snd.h"
#include "ui.h"
/* SIDEBREAK. This file never leaves the first bank: interrupts, copies, small helpers. */
u8 __at(0xC000) oam[160]; u8 __at(0xC100) vqb[256]; u8 __at(0xC200) bgp[64]; u8 __at(0xC240) obp[64]; u8 __at(0xC280) hudb[64]; u8 __at(0xC2C0) cqb[16]; u8 __at(0xC2D0) lyt[48];
u8 __at(0xC400) ex[16]; u8 __at(0xC410) ey[16]; u8 __at(0xC420) er[16]; u8 __at(0xC430) eh[16]; u8 __at(0xD000) cm[1024]; u8 __at(0xD400) ca[512]; effect __at(0xC300) fx[NF];
volatile u8 ready, frames, pal_g; u8 tick, vq_t, vq_e, vq_h, vq_left, cq_t, cq_e, cq_h, pal_new, hud_new, hud_go, wy, due, ly_new, ly_n; u8 on;
u8 *fd_p; u8 fd_t, fd_a, fd_m; u16 rs, vrs; u8 pad[2], pad0[2], hit[2], let[2]; u8 co, me, sides;
static u8 save_b; u16 __at(0xC0A0) barn[4]; u8 vq_b = 1, gore, lc_n;
const i8 sn64[80] = { 0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64,64,64,63,61,59,56,53,49,45,41,36,30,24,19,12,6,0,-6,-12,-19,-24,-30,-36,-41,-45,-49,-53,-56,-59,-61,-63,-64,-64,-64,-63,-61,-59,-56,-53,-49,-45,-41,-36,-30,-24,-19,-12,-6,0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64 };

/* ---------------------------------------------------------------- the blank
   Nothing is worked out here. The game hands over a finished list (post(): ready = 1) and this performs it. Every piece is
   started only while the screen line says there is time; what is left over is done in the next blank. The game may go on
   meanwhile and put more on the lists: only what was there at post() is touched, and only this moves vq_h and cq_h.
   Interrupts stay on, so the sample player and the cable are never late; only the look at the clock and the start of a
   copy are one: an interrupt in between would push the copy out of the blank.
   High memory: FFEA the place in the list of screen lines, FFEB where that list begins.
   The last palette of the ground is two: blood above, the status bar's own four colours below. C0A0: the bar's as the game wants them (barn),
   C0A8 as they are shown, C0B0 the blood's as they are shown. */
FN void vbl_isr(void) __naked NONBANKED {
  __asm
    ldh a, (_SVBK_REG + 0)
    push af
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ld hl, #_frames
    inc (hl)
    ld a, (_ready)
    or a
    jr z, 1$
    ld a, (_ly_new)
    ldh (0xEB), a
1$:                        ; the top of the screen, every time: the status bar has changed it
    ldh a, (0xEB)
    ld l, a
    ld h, #0xC2
    ld a, (hl+)
    ldh (_SCX_REG + 0), a
    ld a, (hl+)
    ldh (_SCY_REG + 0), a
    ld a, (hl+)
    ldh (_LCDC_REG + 0), a
    ld a, (hl+)
    ldh (_LYC_REG + 0), a
    ld a, l
    ldh (0xEA), a
    ld a, #0xB8            ; the last palette, which the status bar has changed
    ldh (_BCPS_REG + 0), a
    ld hl, #0xC0B0
    ld c, #0x69
    .rept 8
    ld a, (hl+)
    ldh (c), a
    .endm
    ld a, (_ready)
    or a
    jp z, 90$
    ld a, #0xC0
    call 0xFFE0            ; sprite table, from high memory
    ei
    ld a, (_wy)
    ldh (_WY_REG + 0), a
    ld a, (_pal_g)
    or a
    jr z, 20$
    ld e, a
    bit 0, e
    jr z, 12$
    ld hl, #_bgp
    ld a, #0x80
    ldh (_BCPS_REG + 0), a
    ld c, #0x69
    call 80$
    ld l, #0x38
    ld bc, #0xC0B0
    .rept 8
    ld a, (hl+)
    ld (bc), a
    inc c
    .endm
    ld hl, #0xC0A0
    ld c, #0xA8
    .rept 8
    ld a, (hl+)
    ld (bc), a
    inc c
    .endm
12$:
    bit 1, e
    jr z, 13$
    ld hl, #_obp
    ld a, #0x80
    ldh (_OCPS_REG + 0), a
    ld c, #0x6B
    call 80$
13$:
    xor a
    ld (_pal_g), a
20$:
    ld a, (_vq_e)          ; pictures
    ld b, a
    ld a, (_vq_h)
    cp a, b
    jr z, 40$
    ld l, a
    ld h, #0xC1
    ldh a, (__current_bank)
    ld (_save_b), a
21$:
    di                     ; nothing may come between looking at the clock and starting
    ldh a, (_LY_REG + 0)
    cp #144
    jr c, 30$
    add a, a               ; every piece knows the last line on which it may begin: twice that, with the bank of the target in bit 0
    ld e, a
    inc l
    ld a, (hl)
    dec l
    cp a, e
    jr c, 30$
    ld a, (hl+)
    ldh (__current_bank), a
    ld (#0x2000), a
    ld a, (hl+)
    ldh (_VBK_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA1_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA2_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA3_REG + 0), a
    ld a, (hl+)
    ldh (_HDMA4_REG + 0), a
    ld a, (hl+)
    ldh (_SVBK_REG + 0), a
    rlca                   ; highest bit: the next piece belongs to it, not even an interrupt comes between
    ld a, (hl)
    ldh (_HDMA5_REG + 0), a
    jr c, 22$
    ei
22$:
    inc l
    ld a, l
    cp a, b
    jr nz, 21$
30$:
    ei
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ld a, l
    ld (_vq_h), a
    xor a
    ldh (_VBK_REG + 0), a
    ld a, (_save_b)
    ldh (__current_bank), a
    ld (#0x2000), a
    ld a, l
    cp a, b
    jp nz, 90$             ; no time left: the rest next time
40$:
    ld a, (_cq_h)          ; columns of the map and their colours: half a line each
    ld hl, #_cq_e
    cp a, (hl)
    jp z, 60$
    ld l, a
    ld h, #0xC2
    ld e, (hl)
    ld a, e
    swap a
    ld l, a
    and a, #1
    add a, #0xD4
    ld h, a
    ld a, l
    and a, #0xF0
    ld l, a
    ld d, #0x98
    ld bc, #0x2001
    di
    ldh a, (_LY_REG + 0)
    cp #144
    jr c, 90$
    cp #153
    jr nc, 90$
    ld a, c
    ldh (_VBK_REG + 0), a
    .rept 8
    ld a, (hl+)
    ld (de), a
    ld a, e
    add a, b
    ld e, a
    .endm
    inc d
    .rept 8
    ld a, (hl+)
    ld (de), a
    ld a, e
    add a, b
    ld e, a
    .endm
    dec hl                 ; the row below the picture is the last one upside down: it shows when the ground shakes
    ld a, (hl)
    xor a, #0x40
    inc d
    ld (de), a
    xor a
    ldh (_VBK_REG + 0), a
    ei
    ld a, (_cq_h)
    inc a
    and a, #0xCF
    ld (_cq_h), a
    jp 40$
60$:
    xor a
    ld (_ready), a
90$:
    ei
    call _vbl_tail
    pop af
    ldh (_SVBK_REG + 0), a
    ret
80$:                       ; 64 bytes of colour
    ld b, #8
81$:
    .rept 8
    ld a, (hl+)
    ldh (c), a
    .endm
    dec b
    jr nz, 81$
    ret
  __endasm;
}
void vbl_tail(void) NONBANKED { snd_tick(); }
/* On its way down the screen: waits for the end of the line and moves the rest of the picture. The skies stand still that way, and the
   status bar has its own tiles and no sprites on it */
void lcd_isr(void) __naked NONBANKED {
  __asm
    push af
    push hl
    ldh a, (0xEA)
    ld l, a
    ld h, #0xC2
    inc l
    inc l
    ld a, (hl)
    cp a, #0xF5
    jr z, 5$
    dec l
    dec l
1$:
    ldh a, (_STAT_REG + 0)
    and a, #3
    jr nz, 1$
    ld a, (hl+)
    ldh (_SCX_REG + 0), a
    ld a, (hl+)
    ldh (_SCY_REG + 0), a
    ld a, (hl+)
    ldh (_LCDC_REG + 0), a
    ld a, (hl+)
    ldh (_LYC_REG + 0), a
    ld a, l
    ldh (0xEA), a
    pop hl
    pop af
    reti
5$:                        ; the status bar has its own colours too: all is ready before the line ends, and then it takes 40 cycles of at least 83
    push bc
    ld a, #255
    ldh (_LYC_REG + 0), a
    ld a, #0xB8
    ldh (_BCPS_REG + 0), a
    ld hl, #0xC0A8
    ld bc, #0xF569
6$:
    ldh a, (_STAT_REG + 0)
    and a, #3
    jr nz, 6$
    ld a, b
    ldh (_LCDC_REG + 0), a
    .rept 8
    ld a, (hl+)
    ldh (c), a
    .endm
    pop bc
    pop hl
    pop af
    reti
  __endasm;
}
#define LC_BAR 0xF5                                       /* tiles at 8000, no sprites */
void ly_first(void) NONBANKED { ly_n = ly_new == 0xD0 ? 0xE8 : 0xD0; }
u8 ly_x;                                                  /* 8: the lines take the second map (the giants' floors, the tide) */
void ly_add(u8 line, u8 sx, u8 sy) NONBANKED { u8 *p = (u8 *)(0xC200 | ly_n); if (ly_n != 0xD0 && ly_n != 0xE8) p[-1] = line-1; *p++ = sx; *p++ = sy; *p++ = LC_GAME | ly_x; *p = 255; ly_n += 4; }
void ly_last(void) NONBANKED { u8 b; ly_x = 0; if (wy < 144) { ly_add(wy, 0, 0); ((u8 *)(0xC200 | ly_n))[-2] = LC_BAR; } b = ly_new == 0xD0 ? 0xE8 : 0xD0; ly_new = b; }

/* ---------------------------------------------------------------- lists for the blank */
void vq(u8 bank, u16 src, u16 dst, u8 n) NONBANKED {
  u8 *p = vqb+vq_t;                                     /* a ring of 32: this end is ours, the other one is the blank's */
  u8 k = n+4, l = (u8)(152*2); while (k > 14 && l > (u8)(147*2)) { k -= 14; l -= 2; }      /* the copier does 14 tiles a line; the blank ends with line 153 */
  *p++ = bank; *p++ = l | (dst & 1); *p++ = src >> 8; *p++ = (u8)src; *p++ = (dst >> 8) & 0x1F; *p++ = (u8)dst & 0xF0; *p++ = vq_b; *p = n-1;
  vq_t += 8; n += 3; vq_left = vq_left > n ? vq_left-n : 0;
}
/* the colours of the ground have changed. Copying them takes as long as 24 tiles, which the others have to know */
void bg_new(void) NONBANKED { pal_new |= P_BG; vq_left = vq_left > 24 ? vq_left-24 : 0; }
void cq(u8 col) NONBANKED { cqb[cq_t & 15] = col; cq_t = (cq_t+1) & 0xCF; vq_left = vq_left > 8 ? vq_left-8 : 0; }
/* waits until the blank has taken over the last picture. Before anything it may still read is changed: sprites, colours, status bar */
void settle(void) NONBANKED { while (ready) { __asm__("halt\nnop"); } }
/* hands a finished picture to the blank, and doesn't wait */
void post(void) NONBANKED {
  static u8 was = 40; u8 *p = oam+(on << 2), n = was; was = on;
  while (on < n) { *p = 0; p += 4; on++; }            /* put away what the last picture used and this one doesn't */
  on = 0;
  if (hud_go && vq_left > 11) { hud_go = 0; vq(1, (u16)hudb, 0x9C00, 2); vq(1, (u16)hudb+32, 0x9C20, 2); }
  vq_e = vq_t; cq_e = cq_t; pal_g = pal_new; pal_new = 0; vq_left = VQ_ROOM; ready = 1;
}
/* a picture for everything that isn't the game itself: menus, fades, loading. on = 40: the figures stay as they are */
void frame(void) NONBANKED { settle(); post(); settle(); due = frames+1; pads(); tick++; }
void wait(u8 n) NONBANKED { while (n--) frame(); }

/* ---------------------------------------------------------------- small things */
void copy_far(u8 bank, const void *src, void *dst, u16 n) NONBANKED { u8 b = _current_bank; SWITCH_ROM(bank); memcpy(dst, src, n); SWITCH_ROM(b); }
u8 peek_far(u8 bank, u16 src) NONBANKED { u8 b = _current_bank, v; SWITCH_ROM(bank); v = *(const u8 *)src; SWITCH_ROM(b); return v; }
u8 rnd(void) NONBANKED { rs ^= rs << 7; rs ^= rs >> 9; rs ^= rs << 8; return (u8)rs; }
u8 vrnd(void) NONBANKED { vrs ^= vrs << 7; vrs ^= vrs >> 9; vrs ^= vrs << 8; return (u8)vrs; }
u8 rndn(u8 n) NONBANKED { return (u8)(((u16)rnd()*n) >> 8); }
/* s*k/64, rounded towards nothing. A = s, E = k; answer in A */
i8 mul6(i8 s, u8 k) __naked NONBANKED {
  s; k;
  __asm
    ld c, a
    bit 7, a
    jr z, 1$
    cpl
    inc a
1$:
    ld hl, #0
    ld d, h
    .rept 8
    add hl, hl
    add a, a
    jr nc, .+3
    add hl, de
    .endm
    add hl, hl
    add hl, hl
    ld a, h
    bit 7, c
    ret z
    cpl
    inc a
    ret
  __endasm;
}
/* angle by the longer and the shorter side, both brought under 16. Everything is measured from a point a little before the screen's corner,
   because places are on a ring */
static const u8 atn[256] = { 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,8,8,8,8,8,8,8,8,8,8,8,8,8,8,0,5,8,8,8,8,8,8,8,8,8,8,8,8,8,8,0,3,6,8,8,8,8,8,8,8,8,8,8,8,8,8,0,2,5,7,8,8,8,8,8,8,8,8,8,8,8,8,0,2,4,6,7,8,8,8,8,8,8,8,8,8,8,8,0,2,3,5,6,7,8,8,8,8,8,8,8,8,8,8,0,1,3,4,5,6,7,8,8,8,8,8,8,8,8,8,0,1,2,4,5,6,7,7,8,8,8,8,8,8,8,8,0,1,2,3,4,5,6,7,7,8,8,8,8,8,8,8,0,1,2,3,4,5,6,6,7,7,8,8,8,8,8,8,0,1,2,3,4,4,5,6,6,7,8,8,8,8,8,8,0,1,2,2,3,4,5,5,6,7,7,8,8,8,8,8,0,1,2,2,3,4,4,5,6,6,7,7,8,8,8,8,0,1,1,2,3,3,4,5,5,6,6,7,7,8,8,8,0,1,1,2,3,3,4,4,5,6,6,6,7,7,8,8 };
u8 ang_to(u8 x0, u8 y0, u8 x1, u8 y1) NONBANKED {
  u8 ax, ay, q = 0, r; r = 48-camx; x0 += r; x1 += r; r = 48-camy; y0 += r; y1 += r;
  if (x1 >= x0) { ax = x1-x0; q |= 1; } else ax = x0-x1;
  if (y1 >= y0) ay = y1-y0; else { ay = y0-y1; q |= 2; }
  while ((ax | ay) & 0xF0) { ax >>= 1; ay >>= 1; }
  if (ax < ay) r = atn[(u8)(ay << 4) | ax]; else r = 16-atn[(u8)(ax << 4) | ay];
  if (q & 2) r = 32-r;                                /* measured from down towards left */
  return q & 1 ? (64-r) & 63 : r;
}
u8 dist8(u8 x0, u8 y0, u8 x1, u8 y1) NONBANKED { u8 a, b; u16 d; a = 48-camx; x0 += a; x1 += a; a = 48-camy; y0 += a; y1 += a; a = x0 > x1 ? x0-x1 : x1-x0; b = y0 > y1 ? y0-y1 : y1-y0; d = a > b ? (u16)a+(b >> 1)-(b >> 3) : (u16)b+(a >> 1)-(a >> 3); return d > 255 ? 255 : (u8)d; }

void spr(u8 y, u8 x, u8 t, u8 a) NONBANKED { u8 *p; if (on >= 40) return; p = oam+(on << 2); *p++ = y; *p++ = x; *p++ = t; *p = a; on++; }
/* a soldier. fd_p: count, then (y, x, x when he looks left, palette) of each piece */
static u8 fd_y, fd_x;
void fig_draw(u8 y, u8 x) NONBANKED {
  fd_y = y; fd_x = x;
  __asm
    ld a, (_on)
    ld e, a
    ld hl, #_fd_p
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld a, (hl+)
    ld b, a
    add a, e
    cp #41
    jr nc, 9$
    ld (_on), a
    ld a, e
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld a, (_fd_t)
    ld c, a
1$:
    ld a, (_fd_y)
    add a, (hl)
    inc hl
    ld (de), a
    inc e
    ld a, (_fd_m)
    or a
    jr z, 2$
    inc hl
    ld a, (_fd_x)
    add a, (hl)
    jr 3$
2$:
    ld a, (_fd_x)
    add a, (hl)
    inc hl
3$:
    inc hl
    ld (de), a
    inc e
    ld a, c
    ld (de), a
    add a, #2
    ld c, a
    inc e
    ld a, (_fd_a)
    xor a, (hl)
    inc hl
    ld (de), a
    inc e
    dec b
    jr nz, 1$
9$:
  __endasm;
}

/* A = x, E = y: flags of the cell there. Keeps B, C, DE */
u8 cell(u8 x, u8 y) __naked NONBANKED {
  x; y;
  __asm
    ld h, #0x34
    push af
    ld a, e
    and a, #0xF8
    ld l, a
    add hl, hl
    add hl, hl
    pop af
    rrca
    rrca
    rrca
    and a, #0x1F
    or a, l
    ld l, a
    ld a, (hl)
    ret
  __endasm;
}
/* A = x, E = y: the first alien whose box holds the point, or 255. ex, ey, er, eh lie 16 apart in one page */
u8 scan(u8 x, u8 y) __naked NONBANKED {
  x; y;
  __asm
    ld b, a
    ld c, e
    ld hl, #_er
1$:
    ld a, (hl)
    or a
    jr z, 4$
    ld d, a
    res 5, l
    ld a, b
    sub a, (hl)
    add a, d
    sla d
    cp a, d
    jr nc, 3$
    ld a, l
    or a, #0x30
    ld l, a
    ld d, (hl)
    and a, #0x1F
    ld l, a
    ld a, c
    sub a, (hl)
    add a, d
    sla d
    cp a, d
    jr nc, 3$
    ld a, l
    and a, #0x0F
    ret
3$:
    ld a, l
    and a, #0x0F
    or a, #0x20
    ld l, a
4$:
    inc l
    ld a, l
    cp a, #0x2C
    jr nz, 1$
    ld a, #0xFF
    ret
  __endasm;
}
/* how much of this frame is gone, in screen lines. due: the blank at which the picture of this step should be taken over. 0: that is
   still more than a frame away, 255: it has gone by. Only pictures may depend on it, never the game */
static u8 blanks(void) NONBANKED { u8 f, p; do { f = frames; p = IF_REG & VBL_IFLAG; } while (f != frames); return p ? f+1 : f; }      /* one may have begun and still wait for another interrupt */
u8 spent(void) NONBANKED { u8 l, d = due-blanks(); if (d == 1) { l = LY_REG; return l > 143 ? l-144 : l+10; } return d && d < 128 ? 0 : 255; }
/* a clock of screen lines, for differences up to 255 */
u8 lines(void) NONBANKED { u8 l, f; do { f = blanks(); l = LY_REG; } while (f != blanks()); return (u8)(f*154)+(l > 143 ? l-144 : l+10); }
u8 big_n, bu_sp;
/* picture, colours, how it is drawn (src/fast.c) */
static const u8 fx_look[33] = { 0,0,0, T_MUZ,3,2, T_SPARK,3,0, T_GORE0,3,0x21, T_BIT0,3,0x21, T_FLAME1,0,0x80, T_RING,4,2, T_FLAME2,3,0x21, 0,0,0, T_DUST,2,0xC0, T_FLAME1,3,0x40 };
u8 fx_new(u8 k, u8 x, u8 y, u8 t, u8 a) NONBANKED {
  static u8 nx; u8 i = 0; effect *f = fx;
  while (i < NF && f->k) { f++; i++; }
  if (i == NF) { do { nx = nx+1 == NF ? 0 : nx+1; f = fx+nx; } while (f->k == X_BOOM && ++i < NF+3); if (f->k == X_BOOM) return 255; i = nx; }
  f->k = k; f->x = x; f->y = y; f->t = t; f->a = a;
  if (k == X_BOOM) big_n++;
  else { const u8 *q = fx_look+(k << 1)+k; if (k == X_POP) f->t = 12; f->p = *q++; f->q = *q++; f->m = *q; if (k == X_GORE) f->q = a; if (gore && (k == X_GORE || k == X_BIT)) { f->p = k == X_GORE ? T_SPLASH : T_SPRAY; f->q = 3; f->m = 2; } }      /* with blood about there are other pictures in the place of the sparks */
  return i;
}
u8 leech;                                              /* kills until somebody feels better */
void gain(u8 n) NONBANKED { if (charge == CH_FULL) return; n += (n >> 1)*boon[BN_SKY]; if (n >= CH_FULL-charge) { charge = CH_FULL; sfx(S_FULL); say(Y_FULL, 150); } else charge += n; }
void fx_clear(void) NONBANKED { memset(fx, 0, sizeof(effect)*NF); big_n = 0; }
u8 cell_was, cell_hot;                                /* since the last picture: one was given back; and one taken after that. The old picture may still show who had it */
u8 cells[40];                                         /* pieces of video memory for aliens, big blasts and weapons on the ground */
/* with two consoles the last eight are for the blasts and the beam alone: those come and go with the pictures, and the game must not notice */
u8 cell_get(u8 n) NONBANKED {
  u8 i, k, m = co ? N_CELLS-8 : N_CELLS;
  do { for (i = k = 0; i != m; i++) { k = cells[i] ? 0 : k+1; if (k == n) { k = i+1-n; while (n) { cells[i] = 1; i--; n--; } if (cell_was) cell_hot = 1; return k; } } } while (lc_n && gore_evict()); return 255;      /* the dead make room for the living */
}
/* asked for in the middle of drawing: one of the dead may already be in this picture, so the place he gives up is good for the next one. 254: ask again then */
u8 cell_big(void) NONBANKED { u8 i, n; if (!co) { n = lc_n; lc_n = 0; i = cell_get(8); lc_n = n; if (i == 255 && n && gore_evict()) i = 254; return i; } if (cells[N_CELLS-8]) return 255; for (i = N_CELLS-8; i != N_CELLS; i++) cells[i] = 1; return N_CELLS-8; }
void cell_free(u8 c, u8 n) NONBANKED { cell_was = 1; while (n) { cells[c] = 0; c++; n--; } }
void flash(u8 st, u8 t) NONBANKED { if (!(opt & O_FLASH) && st < 5) return; light_st = st; light_t = t; }
void quake(u8 n) NONBANKED { if (shake < n && (opt & O_SHAKE)) shake = n; }

static const u8 dma_code[] = { 0xE0, 0x46, 0x3E, 0x28, 0x3D, 0x20, 0xFD, 0xC9 };
void main(void) NONBANKED {
  u16 i; u8 *p;
  disable_interrupts(); DISPLAY_OFF; cpu_fast(); SVBK_REG = 1;
  rs = 0xACE1; vrs = 0x1D2B;
  for (p = (u8 *)0xC000, i = 0x880; i; i--) *p++ = 0;                      /* consoles start with rubbish in here */
  for (p = (u8 *)0xD000, i = 0x1000; i; i--) *p++ = 0;
  for (i = 0; i < 8; i++) ((u8 *)0xFFE0)[i] = dma_code[i];
  _shadow_OAM_base = 0;
  for (VBK_REG = 1; ; VBK_REG = 0) { for (p = (u8 *)0x8000, i = 0x2000; i; i--) *p++ = 0; if (!(VBK_REG & 1)) break; }
  for (i = 0; i < 64; i++) { BCPS_REG = i; BCPD_REG = 0; OCPS_REG = i; OCPD_REG = 0; }
  WX_REG = 7; wy = 144; cq_t = cq_e = cq_h = 0xC0; ly_new = 0xE8; ly_first(); ly_add(0, 0, 0); ly_last(); *(u8 *)0xFFEB = ly_new; *(u8 *)0xFFEA = ly_new+4;
  SCX_REG = SCY_REG = 0; STAT_REG = 0x40; LYC_REG = 255;
  vq_left = VQ_ROOM; TMA_REG = 128; TIMA_REG = 128; TAC_REG = 7;      /* 256 a second in double speed */
  snd_init(); add_VBL(vbl_isr); set_interrupts(VBL_IFLAG | LCD_IFLAG | TIM_IFLAG); LCDC_REG = LC_GAME; enable_interrupts();
  SWITCH_ROM(1);
  play();
}
