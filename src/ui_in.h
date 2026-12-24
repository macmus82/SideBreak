/* what both files of screens are made of. Every screen is put together in the dark or in work RAM and arrives in one piece */
#include "sb.h"
#include "snd.h"
#include "ui.h"
#undef FN
#define FN static
#define tm_ ((u8 *)0xD100)                                /* the words of the screen: letters and their colours, 18 rows of 32 */
#define ta_ ((u8 *)0xD340)
#define want ((u16 *)0xD580)
extern u8 dirty_[18], black;
#define TXT 0x0F                                          /* colours 7, letters live in the second bank */
static const char *const place[7] = { "LANDFALL", "SITE THIRTEEN", "THE FLUE", "NIGHT TRAIN", "COLD STORE", "SECOND HIVE", "THE HEART" };
FN void now_(void) { while (vq_left < VQ_ROOM) frame(); }
FN void show(void) { u8 y; for (y = 0; y != 18; y++) if (dirty_[y]) { if (vq_left < 12) return; vq(1, (u16)tm_+((u16)y << 5), 0x9800+((u16)y << 5), 2); vq(1, (u16)ta_+((u16)y << 5), 0x9801+((u16)y << 5), 2); dirty_[y] = 0; } }
FN void tick_(void) { show(); on = 0; frame(); }
FN u16 lit(u16 c, u8 k) { u8 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31; r = (r*k) >> 3; g = (g*k) >> 3; b = (b*k) >> 3; return r | (u16)g << 5 | (u16)b << 10; }
FN void light_(u8 k) { u8 i; u16 *b = (u16 *)bgp; for (i = 0; i != 64; i++) b[i] = lit(want[i], k); pal_new = P_BG | P_OB; }
FN void dark_(void) { u8 k; if (black) return; memcpy(want, bgp, 128); for (k = 7; k != 255; k--) { light_(k); tick_(); } black = 1; }
FN void lit_(void) { u8 k; for (k = 1; k != 9; k++) { light_(k); tick_(); } black = 0; }
FN void put(u8 x, u8 y, u8 c, u8 a) { u16 o = ((u16)y << 5)+x; tm_[o] = c-32; ta_[o] = a; dirty_[y] = 1; }
FN void print(u8 x, u8 y, const char *s, u8 a) { u8 x0 = x; while (*s) { if (*s == '\n') { y++; x = x0; } else put(x++, y, *s, a); s++; } }
FN void clear(u8 y, u8 n) { while (n) { u16 o = (u16)y << 5; memset(tm_+o, 0, 32); memset(ta_+o, TXT, 32); dirty_[y] = 1; y++; n--; } }
/* heavy letters, the ones of the status bar */
FN u8 heavy(char c) { return c >= 'A' && c <= 'Z' ? 201+c-'A' : c >= '0' && c <= '9' ? 227+c-'0' : c == '-' ? 239 : c == '/' ? 240 : c == ':' ? 241 : c == '!' ? 238 : c == '.' ? 237 : 200; }
FN void bold(u8 x, u8 y, const char *s, u8 a) { while (*s) { u16 o = ((u16)y << 5)+x; tm_[o] = heavy(*s++); ta_[o] = a; dirty_[y] = 1; x++; } }
FN u8 len(const char *s) { u8 n = 0; while (*s++) n++; return n; }
FN void num(u8 x, u8 y, u32 n, u8 a) { char b[11]; u8 i = 10; b[10] = 0; do { b[--i] = '0'+(u8)(n%10); n /= 10; } while (n); print(x, y, b+i, a); }
FN void numr(u8 x, u8 y, u32 n, u8 a) { u32 v = n; do { x--; v /= 10; } while (v); num(x, y, n, a); }      /* ends before column x */
FN void clock_(u8 x, u8 y, u16 s, u8 a) { u16 m = s/60; u8 r = s%60; if (m > 99) m = 99; put(x, y, '0'+(u8)m/10, a); put(x+1, y, '0'+(u8)m%10, a); put(x+2, y, ':', a); put(x+3, y, '0'+r/10, a); put(x+4, y, '0'+r%10, a); }
FN void rule(u8 y) { u8 i; for (i = 0; i != 20; i++) put(i, y, '_', TXT); }

static const u16 txt_pal[4] = { 0x0C41, 0x0C41, 0x1E9F, 0x6FBF };
FN void letters_in(void) { vq(ART(LETTERS), 0x9001, 64); now_(); vq(ART(LETTERS)+1024, 0x9401, 32); vq(ART(HUD), 0x8C81, 50); now_(); vq(ART(HUD)+800, 0x8FA1, 6); now_(); }
FN void begin_(void) { dark_(); memset(bgp, 0, 128); pal_new = P_BG | P_OB; wy = 144; ly_first(); ly_add(0, 0, 0); ly_last(); now_(); on = 0; frame(); }
/* a picture and room for words below it */
FN void picture(u8 n) {
  u8 b = pics[n].bank; u16 p = (u16)pics[n].p, k, d; u8 c;
  begin_(); k = peek_far(b, p) | (u16)peek_far(b, p+1) << 8; copy_far(b, (u8 *)(p+8), want, 56); memcpy(want+28, txt_pal, 8); memcpy(want+32, obj_pal, 40); copy_far(b, (u8 *)(p+64), tm_, 1152); for (c = 0; c != 18; c++) dirty_[c] = 0;
  vq(b, p+64, 0x9800, 36); vq(b, p+640, 0x9801, 36); now_(); p += 1216; d = 0x8800;
  while (k) { c = k > 64 ? 64 : k; vq(b, p, d, c); now_(); p += (u16)c << 4; k -= c; d += (u16)c << 4; if (d == 0x9800) d = 0x8801; }
  letters_in();
}
FN void plain(void) { u8 i; begin_(); memset(want, 0, 128); for (i = 4; i != 32; i += 4) memcpy(want+i, txt_pal, 8); memcpy(want+32, obj_pal, 40); clear(0, 18); for (i = 0; i != 4; i++) { show(); now_(); } letters_in(); }
#define KEYS (hit[0] | hit[1])                              /* with two consoles both players can press */
#define HELD (pad[0] | pad[1])
#define OKAY (J_A | J_START)

/* ---------------------------------------------------------------- words that are typed */
FN u8 page(const char *s, u8 y) {                            /* 1: skip everything */
  u8 x = 0, x0 = y, n = 0, q; clear(y, 5); tick_();
  while (*s) {
    if (*s == '\n') { y++; x = 0; } else { put(x++, y, *s, TXT); if (*s != ' ' && !(n++ & 1)) sfx(S_TYPE); }
    q = s[0]; s++; tick_(); if (!(HELD & (J_A | J_B))) tick_(); if (q == '.' || q == ':') { for (q = 0; q != 8 && !(HELD & (J_A | J_B)); q++) tick_(); } if (KEYS & J_START) return 1;
  }
  for (n = 0; ; n++) { put(19, x0+4, n & 16 ? ' ' : 127, TXT); tick_(); if (KEYS & J_START) return 1; if (KEYS & J_A) break; }
  sfx(S_OK); return 0;
}
FN void choice(const char *s, u8 y) { u8 n = len(s), x = (20-n) >> 1; clear(y, 1); bold(x, y, s, TXT); put(x-2, y, '{', TXT); put(x+n+1, y, '}', TXT); }
FN void under(const char *s, u8 y) { clear(y, 1); print((20-len(s)) >> 1, y, s, TXT); }
