#pragma bank 14
#include "sb.h"
#include "snd.h"
#include "ui.h"
#include "gore_tab.h"
/* Blood, and its rules: it comes in strokes, as the heart beats, weaker and further apart; it flies as a stream that falls,
   never as a mist; whatever comes down leaves a stain, and stains stay. Pools spread, run over the edge and drip; who steps in one leaves
   prints; which weapon it was decides what comes off. Machines don't bleed, and what fire took is burnt shut.
   Every place of the map has its own tile, so blood is painted into the ground itself: no sprite is needed for what has come to rest, and
   there is no limit to how much of it there is. A cell that gets some is fetched from the cartridge once, brought to the four colours of the
   blood's palette (tools/gore.py), kept in work RAM and sent to the screen again whenever something is added.
   Nothing here may change the game: it draws its chances from vrnd(), and only one of two consoles may have it. */
u8 cs_[NE], gore_t; static u8 cv_[NE], ct_[NE], cb_[NE];      /* the dead: how, what is missing, since when, until the next beat */
enum { C_NONE, C_FALL, C_STAND, C_LEGS, C_CRAWL, C_BURN, C_LIE, C_GONE };
static u8 __at(0xC0C0) tb_[16]; static u8 __at(0xC0D0) ge_[8]; static u8 __at(0xDEC0) rm_[64]; static u8 __at(0xDF00) ar_[64]; static u8 __at(0xDF40) good_[8];
typedef struct { u8 k, a; u16 y, x; i8 vx, vy; } gib;        /* its picture (0: free), its colours */
#define NG 16
static gib __at(0xDF50) gb[NG]; static u8 __at(0xDC80) jq[128];      /* gb: one page */
enum { G_DROP = T_DROP, G_THIN = T_THIN, G_HEAD = T_HEAD, G_ARM = T_ARM, G_LEG = T_LEG, G_CHUNK = T_CHUNK };

/* ---------------------------------------------------------------- the loops */
u8 jh, jt; static u8 gm_, top_, gc, gr, wb_, dc_[32], dr_[32], dh, dt, gb_, ab_, cb2_; u8 na_, roam_; static u16 wa_, ga_, ca2_; static u8 *at_;      /* gm_: 0 columns, 1 rows (the way up), 2 a giant's room */
static u8 sq_[24], gl_n;
FN void w_in(void) __naked {
  __asm
    ld a, (_wb_)
    ldh (_SVBK_REG + 0), a
    ld hl, #_wa_
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld de, #0xC0C0
    .rept 16
    ld a, (hl+)
    ld (de), a
    inc e
    .endm
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ret
  __endasm;
}
FN void w_out(void) __naked {
  __asm
    ld a, (_wb_)
    ldh (_SVBK_REG + 0), a
    ld hl, #_wa_
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld de, #0xC0C0
    .rept 16
    ld a, (de)
    ld (hl+), a
    inc e
    .endm
    ld a, #1
    ldh (_SVBK_REG + 0), a
    ret
  __endasm;
}
/* tb_ to the colours of the blood's palette. m: eight bytes, see table() in tools/gore.py */
FN void remap(const u8 *m) __naked {
  m;
  __asm
    ld h, d
    ld l, e
    ld de, #0xC0C0
1$:
    ld a, (de)
    ld b, a
    inc e
    ld a, (de)
    ld c, a
    push de
    and a, b
    and a, (hl)
    inc l
    ld d, a
    ld a, b
    and a, (hl)
    inc l
    xor a, d
    ld d, a
    ld a, c
    and a, (hl)
    inc l
    xor a, d
    xor a, (hl)
    inc l
    ld e, a
    ld a, b
    and a, c
    and a, (hl)
    inc l
    ld d, a
    ld a, b
    and a, (hl)
    inc l
    xor a, d
    ld d, a
    ld a, c
    and a, (hl)
    inc l
    xor a, d
    xor a, (hl)
    ld b, e
    pop de
    ld (de), a
    dec e
    ld a, b
    ld (de), a
    inc e
    inc e
    ld a, l
    sub a, #7
    ld l, a
    bit 4, e
    jr z, 1$
    ret
  __endasm;
}
FN u8 red(const u8 *m) __naked {                             /* eight rows of a mask. 0: it was red there before */
  m;
  __asm
    ld hl, #0xC0C0
    ld bc, #0x0800
1$:
    ld a, (de)             ; new: the mask without what has the low bit clear and the high one set
    inc de
    push de
    ld e, a
    ld a, (hl+)
    cpl
    and a, (hl)
    cpl
    and a, e
    or a, c
    ld c, a
    ld a, (hl)
    or a, e
    ld (hl-), a
    ld a, e
    cpl
    and a, (hl)
    ld (hl+), a
    inc hl
    pop de
    dec b
    jr nz, 1$
    ld a, c
    ret
  __endasm;
}
FN u8 some(const u8 *m) __naked {                           /* is there anything in it */
  m;
  __asm
    ld h, d
    ld l, e
    ld a, (hl+)
    .rept 7
    or a, (hl)
    inc hl
    .endm
    ret
  __endasm;
}
FN void over(void) __naked {                                 /* sq_: low, high, what it covers */
  __asm
    ld de, #_sq_
    ld hl, #0xC0C0
1$:
    ld a, (de)
    ld b, a
    inc de
    ld a, (de)
    ld c, a
    inc de
    ld a, (de)
    inc de
    push de
    cpl
    ld d, a
    and a, (hl)
    or a, b
    ld (hl+), a
    ld a, d
    and a, (hl)
    or a, c
    ld (hl+), a
    pop de
    ld a, l
    cp a, #0xD0
    jr nz, 1$
    ret
  __endasm;
}
/* All of them fall: one half in this picture, the other in the next, two steps at once. All of them are drawn, every time.
   ge_: those that have come upon something, FFC0 of them. Speeds are sixteenths of a pixel, like those of the shots */
FN void gibs(void) __naked {
  __asm
    xor a, a
    ldh (0xC0), a
    ld hl, #0xDF50
    ld a, (_tick)
    and a, #1
    jr z, 1$
    ld l, #0x58
1$:
    ld b, #8
2$:
    ld a, (hl)
    or a, a
    jp z, 9$
    ld c, l
    ld a, l
    add a, #7
    ld l, a
    ld a, (hl)
    add a, #6
    bit 7, a
    jr nz, 3$
    cp a, #60
    jr c, 3$
    ld a, #60
3$:
    ld (hl-), a
    ld d, a
    ld e, #0
    sra d
    rr e
    sra d
    rr e
    sra d
    rr e
    ld a, (hl)             ; how fast to the side
    ldh (0xC6), a
    ld l, c
    inc l
    inc l
    ld a, (hl)
    add a, e
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl+), a
    ldh (0xC7), a
    ldh a, (0xC6)
    ld d, a
    ld e, #0
    sra d
    rr e
    sra d
    rr e
    sra d
    rr e
    ld a, (hl)
    add a, e
    ld (hl+), a
    ld a, (hl)
    adc a, d
    ld (hl), a
    ld e, a
    ld a, (_camx)
    ld d, a
    ld a, e
    sub a, d
    add a, #16
    cp a, #192
    jr nc, 7$
    ld a, (_camy)
    ld d, a
    ldh a, (0xC7)
    sub a, d
    cp a, #160
    jr c, 4$
    cp a, #200
    jr c, 7$
    jr 8$                  ; above the screen
4$:
    ld h, #0xDF            ; on its way up nothing stops it
    ld a, c
    add a, #7
    ld l, a
    bit 7, (hl)
    jr nz, 8$
    ldh a, (0xC7)
    and a, #0xF8
    ld l, a
    ld h, #0x34
    add hl, hl
    add hl, hl
    ld a, e
    rrca
    rrca
    rrca
    and a, #0x1F
    or a, l
    ld l, a
    ld a, (hl)
    and a, #3
    jr z, 8$
    ldh a, (0xC0)
    cp a, #8
    jr nc, 8$
    inc a
    ldh (0xC0), a
    add a, #0xCF
    ld l, a
    ld h, #0xC0
    ld (hl), c
    jr 8$
7$:
    ld h, #0xDF
    ld l, c
    ld (hl), #0
8$:
    ld h, #0xDF
    ld l, c
9$:
    ld a, l
    add a, #16
    ld l, a
    dec b
    jp nz, 2$

    ld a, (_camx)
    ld b, a
    ld a, (_shx)
    add a, b
    cpl
    add a, #5
    ldh (0xC6), a
    ld a, (_camy)
    ld b, a
    ld a, (_shy)
    add a, b
    cpl
    add a, #9
    ldh (0xC7), a
    ld a, (_gl_n)          ; how many there were: from nine on drops take turns, those that have just moved are seen
    cp a, #9
    ld a, #112
    jr c, 10$
    xor a, a
10$:
    ldh (0xC3), a
    xor a, a
    ldh (0xC4), a          ; how many there are
    ld a, (_tick)
    and a, #0x0C
    add a, a
    add a, a
    add a, a
    ldh (0xC5), a
    ld a, (_on)
    add a, a
    add a, a
    ld e, a
    ld d, #0xC0
    ld hl, #0xDF50
    ld b, #16
11$:
    ld a, (hl)
    or a, a
    jr z, 15$
    ldh a, (0xC4)
    inc a
    ldh (0xC4), a
    ldh a, (0xC3)
    ld c, a
    ld a, e
    cp a, c
    jr c, 12$
    cp a, #160
    jr nc, 16$
    ld a, (hl)
    cp a, #T_HEAD
    jr nc, 12$
    ld a, (_tick)
    add a, a
    add a, a
    add a, a
    xor a, l
    and a, #8
    jr nz, 15$
12$:
    ld c, l
    inc l
    inc l
    inc l
    ldh a, (0xC7)
    add a, (hl)
    cp a, #160
    jr nc, 14$
    ld (de), a
    inc l
    inc l
    ldh a, (0xC6)
    add a, (hl)
    cp a, #168
    jr nc, 17$
    inc e
    ld (de), a
    inc e
    ld l, c
    ld a, (hl+)
    ld (de), a
    inc e
    cp a, #T_HEAD
    ld a, (hl)
    jr c, 13$
    ldh a, (0xC5)          ; what is whole tumbles
    xor a, (hl)
13$:
    ld (de), a
    inc e
    jr 14$
17$:
    xor a, a               ; beside the screen: nothing may be left of it
    ld (de), a
14$:
    ld l, c
15$:
    ld a, l
    add a, #8
    ld l, a
    dec b
    jr nz, 11$
16$:
    ldh a, (0xC4)
    ld (_gl_n), a
    ld a, e
    srl a
    srl a
    ld (_on), a
    ret
  __endasm;
}
#include "alien.h"                                          /* its e would be taken for a register up there */
/* ---------------------------------------------------------------- one cell of the ground */
FN void place(u8 c, u8 r) { u8 n = (u8)(r << 5) | c; gc = c; gr = r; wb_ = 2+(r >> 3); wa_ = 0xD000 | ((u16)n << 4); at_ = gm_ == 1 ? (u8 *)(0xD800+(((u16)r << 5) | c)) : gm_ ? ar_+((u8)((r-13) << 5) | c) : ca+(((u16)c << 4) | r); }
/* on the way up only the 24 newest rows have tiles of their own: those below the screen gave theirs away, and above the end of the stage there never were any */
#define LOST(r) (gm_ == 1 && (((r)+(u8)cols-16) & 31) > 23)
FN u8 full(void) { return ((dt+1) & 31) == dh; }
/* where the cartridge has the cell */
FN u16 from(void) {
  const seg_t *q;
  if (gm_ == 2) { gb_ = ab_; return ga_+((u16)(u8)(na_-(u8)((16-gr)*20)+gc) << 4); }
  if (gm_) { q = segs+sn_[gr]; gb_ = q->tb; return (u16)q->t+(u16)((gr+16) & 31)*320+((u16)gc << 4); }
  q = segs+sn_[gc]; gb_ = q->tb; return (u16)q->t+((u16)gc << 8)+((u16)gr << 4);
}
/* and where the screen has it */
FN u16 dest(void) {
  u8 k, b;
  if (gm_ == 2) { u16 n = (u16)(na_-(u8)((16-gr)*20)+gc)+1; return ((n & 128 ? 0x8000 : 0x9000)+((u16)(u8)n << 4)) | (u8)(n >> 8); }
  if (gm_) { k = uk_[gr]; b = k > 11; if (b) k -= 12; return (k < 6 ? 0x9000 : 0x8800)+(u16)(k < 6 ? k : k-6)*320+((u16)gc << 4)+b; }
  k = gc & 15; return (k < 8 ? 0x9000 : 0x8000)+((u16)k << 8)+((u16)gr << 4)+(gc >> 4);
}
/* gets the cell at a point ready in tb_. 0: no blood there; 1: go on; 2: later. wall: it is no ground, so it has to look the same in the new colours */
FN u8 own(u8 x, u8 y, u8 wall) {
  u8 c = x >> 3, r = y >> 3, a;
  if (gm_) { if (c > 19 || (gm_ == 2 && (u8)(r-13) > 1) || LOST(r)) return 0; } else if (r < top_ || r > 15) return 0;
  place(c, r); a = *at_;
  if (a & 0x10) { w_in(); return 1; } if (full()) return 2; if ((a & 7) == 7) { w_in(); return 1; }
  { u8 g = cell(x, y), w = good_[a & 7]; if ((g & C_BAD) || (wall && (!w || (w == 3 && !(g & C_WALL))))) return 0; }      /* 3: nothing but air behind it */
  { u16 p = from(); copy_far(gb_, (u8 *)p, tb_, 16); } remap(rm_+((a & 7) << 3)); return 1;
}
FN void put_back(void) { w_out(); if (!(*at_ & 0x10)) { *at_ |= 0x10; dc_[dt] = gc; dr_[dt] = gr; dt = (dt+1) & 31; } }
/* what has changed goes to the screen, as far as the blank has room; twelve are for the status bar */
FN void attrs(void) {
  u16 d; u8 c = gc & 16;
  if (!gm_) { cq(gc); return; }
  if (gm_ == 1) { d = 0x9801+((u16)gr << 5)+c; vq(1, (u16)(at_-gc)+c, d, 1); return; }
  if (!gc) memset(at_+26, *at_, 6); else if (gc == 19) memset(at_+1, *at_, 6);      /* a room is wider than the screen: it shows when the ground shakes */
  d = (roam_ ? 0x9C61 : 0x9801)+((u16)gr << 5); if (!gc || c) vq(1, (u16)(at_-gc)+16, d+16, 1); if (!c) vq(1, (u16)(at_-gc), d, 1);
}
FN void flush(void) {
  u8 a, l = 255;
  while (dh != dt) {
    if (vq_left < (gm_ ? 28 : 40)) return;                   /* drawing and colours of a cell have to go in the same blank */
    place(dc_[dh], dr_[dh]); dh = (dh+1) & 31; a = *at_; if (!(a & 0x10) || LOST(gr)) continue;      /* the screen has moved on, something else is there now */
    *at_ = (a & 0xE8) | 7; vq_b = wb_; vq(0, wa_, dest(), 1); vq_b = 1; if ((a & 7) != 7) { if (gm_ || l != gc) attrs(); l = gc; }
  }
}

/* ---------------------------------------------------------------- things to paint, one cell each: they wait until there is time */
enum { J_DOT, J_SPLAT, J_TOP, J_PX, J_RUN, J_PRINT, J_PIECE, J_BODY, J_NONE = J_BODY+4 };
/* the last eight places are for bodies and what came off them */
FN void job(u8 k, u8 x, u8 y, u8 a) { u8 n = (jt+1) & 31; u8 *q; if (n == jh || (k < J_PIECE && ((n-jh) & 31) > 23)) return; q = jq+(u8)(jt << 2); *q++ = k; *q++ = x; *q++ = y; *q = a; jt = n; }
static u8 js, jx, jm[8];
FN u8 work(const u8 *q) {                                    /* 0: it has to wait; 1: done; 2: some of it */
  u8 k = q[0], x = q[1], y = q[2], a = q[3], i;
  if (k == J_NONE) { js = jx = 0; return 1; }
  if (k == J_SPLAT) {                                        /* up to nine cells, one after the other */
    while (js != 24) {                                       /* js, jx: how far down and across, in points */
      copy_far(B_SPLAT, (u8 *)(A_SPLAT+(u16)(u8)((a << 2) | ((x >> 1) & 3))*96+(jx << 2)+(u8)(8+js-(y & 7))), jm, 8);
      if (some(jm)) { i = own(x+jx, y+js, 1); if (i == 2) return 0; } else i = 0; if (jx == 16) { jx = 0; js += 8; } else jx += 8; if (i && red(jm)) { put_back(); return 2; }
    }
    js = 0; return 1;
  }
  if (k > J_SPLAT && k != J_RUN && !(cell(x, k < J_PIECE ? y : y+4) & (C_WALL | C_LEDGE))) return 1;      /* the floor may have come in from the right only after this was written down */
  i = own(x, y, k < J_TOP); if (i != 1) return !i;
  if (k == J_DOT) i = red(mask_+((u16)(u8)((a << 4) | ((y & 6) << 1) | ((x & 6) >> 1)) << 3));
  else if (k == J_TOP) i = red(mask_+256+(((a << 3) | (x & 7)) << 3));
  else if (k > J_PRINT) { if (k == J_PIECE) copy_far(B_STAY, (u8 *)(A_STAY+(u16)a*24), sq_, 24); else copy_far(B_LYING, (u8 *)(A_LYING+(u16)a*96+(u8)(k-J_BODY)*24), sq_, 24); over(); }
  else {                                                     /* a few rows from the point down: a: how many of them */
    u8 b = 0x80 >> (x & 7), n = 1, *p = tb_; i = 0;
    if (k == J_PX) { b = x & 4 ? 15 : 0xF0; n = a; } else if (k == J_RUN) { p += (y & 7) << 1; if (a) b |= b >> 1; if ((y & 7) != 7) n = 2; } else { b |= b >> 1; b |= b >> 1; }
    while (1) { i |= b & ~(~*p & p[1]); *p++ &= ~b; *p++ |= b; if (!--n) { if (k != J_PX) break; k = J_RUN; b &= vrnd(); n = 1; } }      /* the lower edge of a pool is ragged */
  }
  if (!i) return 1;
  put_back(); return 1;
}

/* ---------------------------------------------------------------- what flies */
static u8 gn_ = 0x50, po_i, dr_i, gh_n;
#define RED_ 3                                               /* the palette of the fire, whose darkest colour is blood now */
/* p: the colours. What is whole goes before a drop */
FN void fling(u8 k, u8 p, u8 x, u8 y, i8 vx, i8 vy) {
  u8 *g, n = 4; do { gn_ += 8; if (gn_ == 0xD0) gn_ = 0x50; g = (u8 *)(0xDF00 | gn_); if (!*g || *g < T_HEAD) break; } while (--n); if (!n && k < T_HEAD) return;
  *g++ = k; *g++ = p; *g++ = 0; *g++ = y; *g++ = 0; *g++ = x; *g++ = (u8)vx; *g = (u8)vy;
}
FN u8 rnd3(void) { return ((u16)vrnd()*3) >> 8; }
FN i8 any(u8 n) { return (i8)(u8)(((u16)vrnd()*n) >> 8)-(i8)(n >> 1); }      /* around nothing */
/* a stroke of blood: n pieces one behind the other, a stream as long as it is strong */
FN void spurt(u8 x, u8 y, i8 vx, i8 vy, u8 n) { u8 r = vrnd(); if (load > 175 || gl_n > 11) n = (n+1) >> 1; vx += (r & 7)-3; vy += ((r >> 3) & 7)-3; while (n) { fling(n == 1 ? T_DROP : T_THIN, RED_, x, y, vx, vy); x += vx >> 2; y += vy >> 3; vy += 2; n--; } }

/* ---------------------------------------------------------------- what has come down */
#define NPO 6
typedef struct { u8 x, y, l, r, n, t; } puddle; static puddle po[NPO]; static struct { u8 x, y, n, t; } rn[NPO]; static u8 po_q, rn_q;      /* _q: there may be some */
FN u8 ground(u8 x, u8 y) { return (cell(x, y) & (C_WALL | C_LEDGE)) && !((cell(x, y) & C_BAD) | (cell(x, y-4) & C_WALL)); }
FN void pool(u8 x, u8 y, u8 n) {                             /* n: how far it gets */
  u8 i, j = 0, b = 255; for (i = 0; i != 5 && !ground(x, y); i++) y += 8; if (i == 5) return; y &= 0xF8;
  for (i = 0; i != NPO; i++) { if (po[i].n && po[i].y == y && NEAR(po[i].x, x, 10)) { po[i].n += n >> 1; if (po[i].n > 60) po[i].n = 60; return; } if (po[i].n < b) { b = po[i].n; j = i; } }
  po[j].x = x; po[j].y = y; po[j].l = 0; po[j].r = 0; po[j].n = n; po[j].t = 0; po_q = 1;
}
FN void pools(void) {                                        /* one of them at a time */
  u8 i = po_i, q, h, s, w; puddle *p = po+i; if (!po_q) return; do { p++; if (++i == NPO) { i = 0; p = po; } if (p->n) break; } while (i != po_i); po_i = i; if (!p->n) { po_q = 0; return; }
  s = ++p->t & 1; h = p->y; q = p->x & 0xFC; w = s ? p->r : p->l; if (s) { q += w; p->r = w+4; } else { q -= w+4; p->l = w+4; } if ((u8)(SCRX(q)-176) < 64) { p->n = 0; return; } p->n = p->n > 1 ? p->n-2 : 0;
  if (!(cell(q, h) & (C_WALL | C_LEDGE))) { if (s) p->r = w; else p->l = w; if (!(p->t & 6)) fling(T_THIN, RED_, s ? q+4 : q-1, h+3, 0, 0); return; }      /* over the edge */
  if (cell(q, h-4) & C_WALL) { if (s) p->r = w; else p->l = w; return; }
  job(J_PX, q, h, w < 8 ? 2 : 1);
}
/* it runs down a wall */
FN void drip(u8 x, u8 y, u8 n) { u8 i; for (i = 0; i != NPO; i++) if (!rn[i].n) { rn[i].x = x; rn[i].y = y; rn[i].n = n; rn[i].t = 0; rn_q = 1; return; } }
FN void drips(void) {
  u8 i, c; if (!rn_q) return; for (i = 0; i != NPO; i++) { if (++dr_i == NPO) dr_i = 0; if (rn[dr_i].n) break; } i = dr_i; if (!rn[i].n) { rn_q = 0; return; } rn[i].n--;
  if ((u8)(SCRX(rn[i].x)-168) < 80) { rn[i].n = 0; return; } c = cell(rn[i].x, rn[i].y); if (c & (C_WALL | C_LEDGE)) { rn[i].n = 0; job(J_TOP, rn[i].x, rn[i].y & 0xF8, 1); return; }
  job(J_RUN, rn[i].x, rn[i].y, rn[i].n < 2); rn[i].y += 2;
}
/* the wall behind somebody gets its share: n blots and some specks. ang: where it goes, 0: everywhere */
FN void splat(u8 x, u8 y, u8 ang, u8 n) {
  u8 i, k, a, b; i8 dx = ang ? SX(ang) >> 2 : 0, dy = ang ? SY(ang) >> 3 : 0; k = dx > 5 ? 0 : dx < -5 ? 3 : 6;
  for (i = 0; i <= n; i++) {
    a = x+dx+any(i ? 26 : 8); b = y+dy+any(i ? 24 : 8); if ((u8)(SCRX(a)-168) < 80) continue;
    job(J_SPLAT, a-8, b-8, (i == n ? 9 : k)+rnd3()); if (i != n && (vrnd() & 3)) drip(a+(k == 6 ? 0 : k ? 4 : -4), b+3, 4+(vrnd() & 7)); x += dx >> 1;
  }
}
FN void land(gib *g) {
  u8 x = ((u8 *)&g->x)[1], y = ((u8 *)&g->y)[1], k = g->k, t = y & 0xF8, in = cell(x, t-4) & C_WALL;
  if (k < T_HEAD) { g->k = 0; if (in) job(J_DOT, g->vx > 0 ? x-4 : x+4, y, vrnd() & 1); else job(J_TOP, x, t, vrnd() & 1); return; }
  if (in && !(cell(g->vx > 0 ? x-8 : x+8, y) & C_WALL)) { g->x -= (i16)g->vx << 6; g->vx = -(g->vx/2); return; }
  ((u8 *)&g->y)[1] = t-1; if (g->vy > 22) { g->vy = -(g->vy >> 1)+(i8)(vrnd() & 3); g->vx /= 2; job(J_TOP, x, t, 1); return; }
  g->k = 0; if (cell(x, t-4) & (C_WALL | C_BAD)) return; job(J_PIECE, x, t-4, (u8)(k-T_HEAD) | (vrnd() & 1)); if (k == T_CHUNK || k == T_HEAD) pool(x, t, 5+(vrnd() & 3));
}

/* ---------------------------------------------------------------- what happens to somebody. All of it at once would be too much for one picture: it is written down, and done while there is time */
enum { W_HEAD = 1, W_ARM = 2, W_ARMS = 4, W_LEGS = 8 };
typedef struct { u8 s, x, y, ang, pal, w, n, j, b, p; i8 vx; } fate;      /* the next thing to do (0: all is done); what comes off, how many lumps, drops and blots, how big a pool */
static fate fq[4]; static u8 fq_n, fq_c;
FN fate *fated(u8 x, u8 y, u8 ang) { fate *f; if (++fq_n == 4) fq_n = 0; f = fq+fq_n; if (!f->s) fq_c++; memset(f, 0, sizeof *f); f->s = 1; f->x = x; f->y = y; f->ang = ang; f->pal = RED_; f->vx = ang ? SX(ang) >> 2 : 0; return f; }
FN void lumps(u8 n, u8 x, u8 y, i8 vx) { while (n) { fling(T_CHUNK, RED_ | (vrnd() & 0x60), x+any(14), y+any(12), vx+any(48), -22-(vrnd() & 31)); n--; } }
FN void limb(const fate *f, u8 k, i8 dx, i8 dy) { fling(k, f->pal | (vrnd() & 0x60), f->x+dx, f->y+dy, f->vx+(dx << 1)+any(22), -32-(vrnd() & 23)); }
FN u8 fulfil(void) {                                         /* one thing. 0: there is nothing to do */
  fate *f = fq; u8 x, y, w; if (!fq_c) return 0; while (!f->s) f++; x = f->x; y = f->y; w = f->w;
  switch (f->s++) {
    case 1: if (w & W_HEAD) limb(f, T_HEAD, 0, -9); if (w & W_ARM) limb(f, T_ARM, 0, -4); if (w & W_ARMS) { limb(f, T_ARM, -4, -3); limb(f, T_ARM, 4, -3); } if (w & W_LEGS) { limb(f, T_LEG, -3, 4); limb(f, T_LEG, 3, 4); } if (w) break; f->s++;
    case 2: if (f->n) { lumps(f->n, x, y, f->vx); break; } f->s++;
    case 3: if (f->j) { w = f->ang ? 0 : 16; spurt(x, y-4, f->vx-w, -26, f->j); if (gore > 1) spurt(x, y-4, (f->vx >> 1)+w, -40, f->j); break; } f->s++;
    case 4: if (f->b) splat(x, y-2, f->ang, f->b-1); if (f->p) pool(x, y, f->p); f->s = 0; fq_c--;
  }
  return 1;
}
void gore_hit(u8 i, u8 ang) BANKED {                         /* not dead yet, or not only this one */
  u8 x = ex[i], y = ey[i]-4+(vrnd() & 7), r; i8 vx = SX(ang) >> 2; if (gh_n) return; gh_n = 1;
  spurt(x+(vx >> 1), y, vx, (SY(ang) >> 2)-14, gore); if (gore > 1) { r = vrnd(); if (r < 90) spurt(x, y, -vx >> 1, -22, 1); if (!(r & 7)) job(J_SPLAT, x+vx-8, y-8, 9+rnd3()); }
}
/* a lot of it, everywhere: n lumps and what comes with them */
void gore_burst(u8 x, u8 y, u8 n) BANKED { fate *f = fated(x, y, 0); f->n = gore > 1 ? n : (n+1) >> 1; f->j = n > 3 ? 3 : 2; f->p = 8+(n << 2); if (n > 2) { f->b = 3; fx_new(X_GORE, x, y, 9, 0); } }
void gore_hero(u8 i, u8 right, u8 dead) BANKED { fate *f = fated(PXH(pl+i), PYH(pl+i)-10, right ? 48 : 16); f->j = 2; f->b = 2; if (dead) { f->j = 3; f->p = 20; } }
static u8 soak, redder;                                              /* how much of it the soldiers wear */
static u8 near_;
/* -> how he falls, 0: like always, 255: nothing is left of him */
u8 gore_die(u8 i, u8 ang, u8 how) BANKED {
  alien *a = en+i; u8 bx = ex[i], by = ey[i], k = a->kind, r = vrnd(), c = C_FALL, v = 0, w = how & (H_CUT | H_BALL), big = a->sz > 6, all = 0; fate *f;
  near_ = NEAR(bx, PXH(pl+lead), 44); if (near_ && soak < 96) { soak += gore << 1; if (!(soak & 0x0E)) redder = 1; }
  ct_[i] = cb_[i] = 0; cv_[i] = 0; if (a->burn && !(how & (H_BLAST | H_HAND))) how |= H_FIRE;
  f = fated(bx, by, ang); f->j = gore+1;
  if (!gp_[k]) {                                             /* no soldier: it bursts */
    if (how & H_FIRE) { f->j = 1; return C_FALL; }
    f->n = gore > 1 ? big ? 5 : 2 : big ? 2 : 0; f->b = gore+1; f->p = big ? 26 : 10; return C_FALL;
  }
  if (gore > 1) {
    if (how & H_FIRE) c = C_BURN;
    else if (how & H_BLAST || ((how & H_HAND) && !w) || ((how & H_MINI) && r < 130)) all = 1;
    else if (w == H_CUT) c = how & H_HAND ? r < 160 ? C_STAND : C_LEGS : r < 150 ? C_CRAWL : C_LEGS;
    else if (w == H_BALL) { if (near_) { if (r < 90) all = 1; else c = r < 170 ? C_LEGS : C_CRAWL; } else if (r < 90) c = C_STAND; else if (r < 190) v = 2; }
    else if (r < 80) c = C_STAND; else if (r < 150) v = 2;
  } else if (how & H_FIRE) v = 5; else if ((how & H_HAND) && w) c = C_STAND;
  if (big && c != C_BURN && r < 200) all = 1;
  if ((!a->gnd && !(a->flags & F_FIX) && k != K_SNIPER) || k == K_JET || co) { if (c == C_STAND) v = 1; if (c == C_LEGS || c == C_CRAWL) all = 1; if (c == C_BURN) v = 5; c = C_FALL; }      /* in the air nobody stands; and two consoles must agree on where he is */
  f->pal = a->pal; f->b = gore+1;
  if (all) { f->w = W_HEAD | W_ARMS | W_LEGS; f->n = big ? 6 : 3; f->j = 3; f->b = 4; f->p = 26; fx_new(X_GORE, bx, by, 9, 0); sfx(S_BIGGORE); return co ? C_GONE : 255; }
  if (c == C_STAND) v = 1; if (v == 1) f->w = W_HEAD; if (v == 2) f->w = W_ARM;
  if (c == C_LEGS) { f->w = W_HEAD | W_ARMS; f->n = 2; v = 4; } if (c == C_CRAWL) { f->w = W_LEGS; v = 3; f->p = 20; }
  if (v == 5 || c == C_BURN) f->j = f->b = 0; cv_[i] = v; return c;
}
/* what there is of him on the ground becomes a part of the ground */
FN u8 bury(u8 i, u8 bx, u8 by) {
  u8 v = cv_[i], j, x0 = (bx-12) & 0xF8, n = 0, a = (ly_[en[i].kind]*6+v) << 1; if (en[i].dir) a |= 1;
  if (gm_ != 2 && (gm_ || (u8)((by-4) >> 3) >= top_)) for (j = 0; j != 4; j++, x0 += 8) if (ground(x0+4, by)) { job(J_BODY+j, x0, by-4, a); n++; }
  if (v != 5) pool(bx, by-2, gore > 1 ? 24 : 16); return n;
}
/* the heart: a stroke, then a pause that grows, and every stroke is weaker */
static u8 m_;
FN void beat(u8 i, u8 up, i8 vx) { u8 t = ct_[i]; if (cb_[i]) { cb_[i]--; return; } cb_[i] = m_ == 4 ? 1+(t >> 5) : m_ == 2 ? 4+(t >> 4) : 7+(t >> 3); spurt(x, y-up, vx, t > 80 ? -14 : -46+(i8)(t >> 1), t < 50 ? gore+1 : gore); if (!(t & 1)) job(J_TOP, x+any(12), y, 1); }
/* somebody comes down on one who isn't quite dead */
FN u8 trodden(void) { u8 i; soldier *m = pl; for (i = 0; i != 2; i++, m++) if ((m->act == A_SLIDE || m->act == A_SLAM || (!m->gnd && m->vy > 0)) && NEAR(PXH(m), x, 9) && NEAR(PYH(m), y-4, 9)) return 1; return 0; }
u8 gore_body(void) BANKED {                                  /* one of the dead, in E; 0: gone */
  u8 i = ei, c = cs_[i] & 15, t, g = gp_[e->kind]; fate *f;
  m_ = !e->gnd || co || cs_[i] == C_FALL ? 1 : c == C_STAND || c == C_LEGS || c == C_LIE ? 4 : 2;      /* so many steps at once: see aliens_step() */
  if (cs_[i] < 128 && (e->t <= m_ || (e->t -= m_, 0))) { if (co) { if (c == C_FALL && e->gnd) bury(i, x, y); return 0; } if (lc_n > gore) gore_evict(); cs_[i] |= 128; lc_n++; }
  ct_[i] = t = (ct_[i]+m_) & (u8)-m_;
  look = cv_[i] == 1 ? g+7 : g-1; if (co || c == C_GONE) { if (e->gnd) e->vx = 0; if (!(t & 3) && c != C_GONE && cv_[i] != 5) spurt(x, y-8, 0, -10, 1); return 1; }
  if (gore > 1 && c > C_FALL && c < C_LIE && t > 12 && trodden()) { f = fated(x, y-6, 0); f->pal = e->pal; f->w = c == C_LEGS ? W_LEGS : c == C_CRAWL ? W_HEAD | W_ARMS : W_ARMS | W_LEGS; f->n = 3; f->j = 2; f->b = 2; f->p = 26; fx_new(X_GORE, x, y-6, 9, 0); sfx(S_BIGGORE); quake(3); return 0; }
  switch (c) {
    case C_FALL: if (e->gnd) { if ((u8)(e->vx+3) < 7) e->vx = 0; else e->vx -= e->vx/4; if (++cb_[i] > 9) goto lie; } else if (!(t & 3) && cv_[i] != 5) spurt(x, y-10, e->vx >> 1, -12, 1); if (t > 200) return 0; return 1;
    case C_STAND: e->vx = 0; look = t < 46 ? g : g+1; beat(i, t < 46 ? 23 : 16, e->dir ? 5 : -5); if (t > (gore > 1 ? 92 : 60)) goto lie; return 1;
    case C_LEGS: e->vx = 0; look = g+2; beat(i, 11, any(12)); if (t > 54) goto lie; return 1;
    case C_CRAWL: look = g+3+((t >> 4) & 1); if (e->wall || edge() || (t & 16)) e->vx = 0; else go(12); if (!(t & 3) && e->gnd) job(J_PX, x, y, 1); beat(i, 4, e->dir ? 16 : -16); if (t > 130) goto lie; return 1;
    case C_BURN: look = g+5+((t >> 2) & 1); if (t & 4) e->flash = 2; if (e->wall || (e->gnd && edge())) e->dir ^= 1; if (t == 24) e->dir ^= 1; go(m_ == 2 ? 40 : 20); if (!(t & 3)) fx_new(t & 4 ? X_FIRE : X_SMOKE, x+any(9), y-8-(vrnd() & 15), 9, 0); if (t > 58) { cs_[i] = (cs_[i] & 128) | C_FALL; cv_[i] = 5; cb_[i] = 0; e->vy = -22; e->gnd = 0; } return 1;
    case C_LIE: e->vx = 0; look = e->shown; return --cb_[i];
  }
lie:
  e->vx = 0; if (!e->gnd) return t < 220; if (!bury(i, x, y)) { fx_new(X_POP, x, y-7, 0, 0); return 0; } look = e->shown; cs_[i] = (cs_[i] & 128) | C_LIE; cb_[i] = 4; return 1;
}
/* somebody needs the place: the one who has been dead the longest gives it up */
u8 gore_evict(void) BANKED {
  u8 i, j = 255, b = 0, t; if (co) return 0;
  for (i = 0; i != NE; i++) if (cs_[i] > 127 && i != ei) { t = (cs_[i] & 15) == C_LIE ? 255 : ct_[i]; if (t >= b) { b = t; j = i; } } if (j == 255) return 0;
  if ((cs_[j] & 15) != C_LIE && en[j].gnd) { if ((cs_[j] & 15) == C_BURN) cv_[j] = 5; bury(j, ((u8 *)&en[j].x)[1], ((u8 *)&en[j].y)[1]); } alien_gone(j); return 1;
}

/* ---------------------------------------------------------------- shoes */
static u8 fx_[2], wet[2];
FN u8 blood_at(u8 x, u8 y) { u8 a; if (gm_) { if (x > 159 || (gm_ == 2 && y != 104)) return 0; } else if ((u8)(y >> 3) < top_ || y > 127) return 0; place(x >> 3, y >> 3); a = *at_; if (!(a & 0x10) && (a & 7) != 7) return 0; w_in(); return tb_[1] & ~tb_[0] & (0x80 >> (x & 7)); }
FN void shoes(void) {
  u8 i = tick >> 1 & 1, x, y; soldier *m = pl+i; if (m->act != A_RUN || !m->gnd) return; x = PXH(m); y = PYH(m); if (NEAR(x, fx_[i], 7)) return; fx_[i] = x;
  if (blood_at(x, y)) { wet[i] = 9; if (!(vrnd() & 3)) spurt(x, y-2, m->vx > 0 ? 6 : -6, -12, 1); } else if (wet[i]) { wet[i]--; if (cell(x, y) & (C_WALL | C_LEDGE)) job(J_PRINT, x, y, 1); }
}

/* ---------------------------------------------------------------- once in every picture */
static u8 cull_, hungry, turn_;
FN u8 off(u8 x, u8 y) { return gm_ == 1 ? (u8)(SCRY(y)-132) < 100 : (u8)(SCRX(x)-168) < 72; }
/* the screen has moved on: whatever waits for a place that is behind it now would come down in the wrong one */
FN void cull(void) {
  u8 i; u8 *q; fate *f = fq; puddle *p = po;
  for (i = jh; i != jt; i = (i+1) & 31) { q = jq+(u8)(i << 2); if (off(q[1], q[2])) *q = J_NONE; }
  for (i = 0; i != 4; i++, f++) if (f->s && off(f->x, f->y)) { f->s = 0; fq_c--; }
  for (i = 0; i != NPO; i++, p++) { if (p->n && off(p->x, p->y)) p->n = 0; if (rn[i].n && off(rn[i].x, rn[i].y)) rn[i].n = 0; }
}
FN void rest(void) { if (tick & 1) { drips(); shoes(); } else pools(); }
void gore_draw(void) BANKED {
  u8 t, n, s, w; gh_n = 0; if (redder && vq_left > 48) { redder = 0; gore_pal(); vq_left -= 24; } gibs(); s = t = spent();
  w = *(u8 *)0xFFC0; for (n = 0; n != w; n++) land((gib *)(0xDF00 | ge_[n]));
  w = load < 130 ? 104 : load > 200 ? 34 : 234-load; if (!(tick & 7)) w += 30;      /* the busier the fight, the longer it waits */
  n = gm_ == 1 ? camy : camx; if ((n ^ cull_) & 0xE0) { cull_ = n; cull(); }
  if (s < w) { hungry = 0; if (!fulfil()) rest(); }
  else if (++hungry > 3 && s < 110) {                        /* but not for ever: one thing at a time gets done even in the thick of it */
    hungry = 0; if (jh != jt && (++turn_ & 3)) { if (work(jq+(u8)(jh << 2)) == 1) jh = (jh+1) & 31; } else if (!fulfil()) rest();
  }
  while (jh != jt && (s = spent()) < w) { n = work(jq+(u8)(jh << 2)); if (!n) break; if (n == 1) jh = (jh+1) & 31; }
  if (dh != dt) flush(); s = spent(); gore_t = s > t && s != 255 ? s-t : 0;
}
/* the colours: fire gets a dark edge the colour of blood, and the soldiers get redder the more they do at close quarters */
#define RED5 (22 | 2 << 5 | 2 << 10)
FN u16 mix(u16 c, u8 k) { u8 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31; r += ((i8)(22-r)*(i8)k)/8; g -= (u8)(g*k)/8; b -= (u8)(b*k)/8; return r | (u16)g << 5 | (u16)b << 10; }
void gore_pal(void) BANKED {
  u16 *o = (u16 *)obp; u8 i, k = gore ? soak >> 4 : 0; if (k > 4) k = 4; pal_new |= P_OB; o[13] = gore ? RED5 : obj_pal[13]; for (i = 1; i != 8; i++) if (i & 3) o[i] = mix(obj_pal[i], (i & 3) == 2 ? k : k >> 1);
}
FN void still(void) { level_show(); on = 40; frame(); }      /* in the middle of the game: the picture stays */
FN void pieces(u8 live) { while (vq_left < 24) if (live) still(); else frame(); if (gore) vq(ART(GOREFX), 0x8000+(T_GORE0 << 4), 16); else vq(ART(FX)+(T_GORE0-32 << 4), 0x8000+(T_GORE0 << 4), 16); }
FN void none(void) { memset(gb, 0, sizeof gb); memset(fq, 0, sizeof fq); fq_n = fq_c = 0; memset(po, 0, sizeof po); memset(rn, 0, sizeof rn); jh = jt = dh = dt = js = jx = 0; wet[0] = wet[1] = 0; gore_t = 0; }
void gore_opt(void) BANKED { static const u8 v[4] = { 1, 2, 0, 0 }; gore = v[(opt >> 4) & 3]; }
void gore_new(u8 bank, const u8 *p, u8 mode, u8 top) BANKED { none(); gm_ = mode; top_ = top; copy_far(bank, p, rm_, 64); copy_far(bank, p+64, good_, 8); soak = redder = 0; pieces(0); gore_pal(); }
void gore_room(const giant_t *g) BANKED { gore_new(g->pb, g->p+320, 2, 0); roam_ = g->roam; ab_ = g->ab; na_ = (u8)g->na; ga_ = (u16)g->a; cb2_ = g->cb; ca2_ = (u16)g->c+(roam_ ? 832 : 1440); copy_far(cb2_, (u8 *)ca2_, ar_, 64); }
/* another setting while the game stands still. Without blood everything is again as the cartridge has it */
void gore_set(void) BANKED {
  u8 c, r, a; const seg_t *q; gore_opt(); none(); pieces(1); gore_pal(); if (gore) return;
  for (r = 0; r != 32; r++) for (c = 0; c != 32; c++) {
    if (gm_ == 1 ? c > 19 : gm_ ? c > 19 || (u8)(r-13) > 1 : r > 15 || r < top_) continue; if (LOST(r)) continue;
    place(c, r); a = *at_; if ((a & 7) != 7 && !(a & 0x10)) continue;
    while (vq_left < 24) still();
    if (gm_ == 2) a = peek_far(cb2_, ca2_+((u8)((r-13) << 5) | c)); else { q = segs+sn_[gm_ ? r : c]; a = (a & 8) | (peek_far(q->ab, (u16)q->a+(gm_ ? ((u16)((r+16) & 31) << 5) | c : ((u16)c << 4) | r)) & 7); }
    *at_ = a; { u16 p = from(); vq(gb_, p, dest(), 1); } attrs();
  }
}
