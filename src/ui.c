#pragma bank 11
#include "ui_in.h"
#include "story.h"
/* Title, story, menus and the cartridge's memory. */
u8 dirty_[18], black;
/* the pictures from a to b (PIC_ names) with their words */
void ui_story(u8 a, u8 b) BANKED { u8 i; for (; a <= b; a++) { picture(a); lit_(); for (i = st_first[a-1]; i != st_first[a]; i++) if (page(st_page[i], 13)) { dark_(); return; } dark_(); } }

/* ---------------------------------------------------------------- the cartridge's memory. Two places take turns: the newest one that adds up counts, so
   the power can go at any moment and at most the last stretch is lost */
save_t __at(0xD600) sv; rec_t __at(0xD680) rec; u8 opt;
#define SLOT(i) ((u8 *)(0xA000+((u16)(i) << 8)))
FN u16 sum(const u8 *p, u8 n) { u8 a = 0x5A, b = 0xC3; while (n) { a += *p++; b += a; b = b << 1 | b >> 7; n--; } return a | (u16)b << 8; }
static u8 seq_[3], at_[3], alone;                           /* alone: the cable went, this game is nobody's to save */
FN u8 get_(u8 s, void *to, u8 n) {                           /* n: size with counter and sum at the end */
  u8 i, g, r = 255; ENABLE_RAM; SWITCH_RAM(0);
  for (i = 0; i != 2; i++) { u8 *p = SLOT(s+i); if (p[0] != 0x53 || (p[n-2] | (u16)p[n-1] << 8) != sum(p, n-2)) continue; g = p[1]; if (r == 255 || (i8)(g-seq_[s >> 1]) > 0) { r = i; seq_[s >> 1] = g; } }
  if (r != 255) { memcpy(to, SLOT(s+r), n); at_[s >> 1] = r; } DISABLE_RAM; return r != 255;
}
FN void set_(u8 s, void *from, u8 n) {
  u8 *f = from, *p, i; u16 c; f[0] = 0x53; f[1] = ++seq_[s >> 1]; c = sum(f, n-2); f[n-2] = (u8)c; f[n-1] = c >> 8; at_[s >> 1] ^= 1; p = SLOT(s+at_[s >> 1]);
  ENABLE_RAM; SWITCH_RAM(0); p[0] = 0; for (i = 1; i != n; i++) p[i] = f[i]; p[0] = 0x53; DISABLE_RAM;
}
void save_game(void) BANKED { if (lk_why) alone = 1; if (!alone) set_(co ? 4 : 0, &sv, sizeof sv); }      /* games for two have their own place */
void save_rec(void) BANKED { set_(2, &rec, sizeof rec); }
void ui_home(void) BANKED { alone = lk_why = 0; if (!get_(0, &sv, sizeof sv)) memset(&sv, 0, sizeof sv); }                 /* the game for one is the one to go on with */
void ui_boot(void) BANKED {
  black = 1; at_[0] = at_[1] = at_[2] = 1; seq_[0] = seq_[1] = seq_[2] = 0; ui_home(); if (!get_(2, &rec, sizeof rec)) { memset(&rec, 0, sizeof rec); rec.opt = O_SHAKE | O_FLASH | O_MUSIC; seq_[1] = 0; } opt = rec.opt; mus_on = opt & O_MUSIC ? 1 : 0;
  vq(ART(FX), 0x8200, 32); now_(); vq(ART(FX)+512, 0x8400, 64); now_();
}

/* ---------------------------------------------------------------- one line to choose from: left and right */
static const char rank_c[6] = "-CBAS";
static const char *const mode_n[10] = { "CONTINUE", "NEW GAME", "ENDLESS RUN", "BOSS RUSH", "MISSION", "LINK CABLE", "SERVICE BOOK", "OPTIONS", "NORMAL", "HARD" };
static const char *const mode_t[10] = { "", "Down the second hole", "How deep can you go?", "Seven giants, timed", "Any stage once more", "Two consoles", "Ranks and records", "", "For the first time", "They shoot first" };
FN u8 pick_(const u8 *l, u8 n, u8 i) {                       /* 255: back */
  u8 was = co;
  while (1) {
    choice(mode_n[l[i]], 16); if (l[i] == M_CONT) { clear(17, 1); print(2, 17, "Stage", TXT); put(8, 17, '0'+sv.stage, TXT); print(12, 17, sv.diff ? "Hard" : "Normal", TXT); } else under(mode_t[l[i]], 17);
    do { tick_(); vrs += 77; rs += 3; } while (!KEYS && was == co); if (was != co) return 255;
    if (KEYS & J_LEFT) { i = i ? i-1 : n-1; sfx(S_MOVE); } else if (KEYS & J_RIGHT) { i = i+1 == n ? 0 : i+1; sfx(S_MOVE); }
    if (KEYS & OKAY) { sfx(S_OK); return i; } if (KEYS & J_B) { sfx(S_BACK); return 255; }
  }
}
FN void options(void) {
  static const char *const on_[4] = { "SCREEN SHAKE", "FLASHES", "MUSIC", "ERASE GAME" }; u8 i = 0, k, n, sure = 0;
  while (1) {
    choice(on_[i], 16); clear(17, 1); if (i == 3) print(2, 17, sure ? "A once more: gone" : "A: erase the game", TXT); else print(6, 17, opt & (1 << i) ? "A: is ON " : "A: is OFF", TXT);
    do tick_(); while (!hit[0]); k = hit[0]; n = sure; sure = 0;
    if (k & J_LEFT) { i = (i-1) & 3; sfx(S_MOVE); } if (k & J_RIGHT) { i = (i+1) & 3; sfx(S_MOVE); }
    if (k & J_A) { if (i == 3) { if (n) { memset(&sv, 0, sizeof sv); set_(0, &sv, sizeof sv); set_(0, &sv, sizeof sv); sfx(S_BOOM); return; } sure = 1; sfx(S_WARN); } else { opt ^= 1 << i; rec.opt = opt; if (i == 2) { mus_on = opt & O_MUSIC ? 1 : 0; song(mus_on ? M_TITLE : 0); } sfx(S_OK); } }
    if (k & (J_B | J_START)) { save_rec(); sfx(S_BACK); return; }
  }
}
void ui_log(u8 n) BANKED { picture(PIC_LOG); clear(12, 6); bold(4, 12, "LOG   OF 7", TXT); tm_[(12 << 5)+8] = 228+n; lit_(); sfx(S_EVID); page(log_t[n], 13); dark_(); }
/* what has been done so far */
FN void book(void) {
  u8 i, n = 0;
again:
  plain(); bold(0, 0, "SERVICE BOOK", TXT); rule(1); print(9, 2, "Normal Hard", TXT);
  for (i = 0; i != 7; i++) { put(0, 3+i, '1'+i, TXT); if (i < rec.open) { print(2, 3+i, place[i], TXT); bold(16-(i == 1), 3+i, " ", TXT); } else print(2, 3+i, "? ? ?", TXT); clear(3+i, 0); { char c[2]; c[1] = 0; c[0] = rank_c[rec.rank[0][i]]; bold(16, 3+i, c, TXT); c[0] = rank_c[rec.rank[1][i]]; bold(19, 3+i, c, TXT); } if (rec.logs & (1 << i)) n++; }
  rule(10); print(0, 11, "Endless", TXT); num(10, 11, rec.run[0], TXT); num(16, 11, rec.run[1], TXT); print(0, 12, "Rush", TXT); if (rec.rush[0]) clock_(8, 12, rec.rush[0], TXT); else print(8, 12, "--:--", TXT); if (rec.rush[1]) clock_(14, 12, rec.rush[1], TXT); else print(14, 12, "--:--", TXT);
  print(0, 13, "Best score", TXT); numr(20, 13, rec.best*10, TXT); print(0, 14, "Logs", TXT); put(8, 14, '0'+n, TXT); print(9, 14, "/7", TXT); if (rec.ends & 2) print(12, 14, "the end", TXT); rule(15); print(0, 17, n ? "A: read the logs" : "The logs are hidden.", TXT); lit_();
  while (!(KEYS & (OKAY | J_B))) tick_(); if ((KEYS & J_A) && n) { sfx(S_OK); for (i = 0; i != 7; i++) if (rec.logs & (1 << i)) ui_log(i); n = 0; goto again; } sfx(S_BACK); dark_();
}
/* -> which game; the difficulty goes to diff, the stage of a mission to stage */
FN u8 mission_(void) {
  u8 i = 0, k; while (1) {
    choice(place[i], 16); clear(17, 1); print(2, 17, "Normal", TXT); put(9, 17, rank_c[rec.rank[0][i]], TXT); print(12, 17, "Hard", TXT); put(17, 17, rank_c[rec.rank[1][i]], TXT); if (!(rec.logs & (1 << i))) put(19, 17, '?', TXT);
    do tick_(); while (!KEYS); k = KEYS; if (k & J_LEFT) { i = i ? i-1 : rec.open-1; sfx(S_MOVE); } if (k & J_RIGHT) { i++; if (i >= rec.open) i = 0; sfx(S_MOVE); } if (k & OKAY) { sfx(S_OK); stage = i; return 1; } if (k & J_B) { sfx(S_BACK); return 0; }
  }
}
FN u8 menu(u8 link) {
  static u8 i; u8 l[8], n, r; static const u8 dl[2] = { M_EASY, M_HARD };
  while (!link || co) {
    n = 0; if (sv.stage) l[n++] = M_CONT; l[n++] = M_NEW; l[n++] = M_RUN; l[n++] = M_RUSH; if (rec.open && !link) l[n++] = M_PICK; if (!link) { l[n++] = M_LINK; l[n++] = M_BOOK; l[n++] = M_OPT; } if (i >= n || link) i = 0;
    r = pick_(l, n, i); if (r == 255) { if (link) return 255; continue; } i = r; r = l[r];
    if (r == M_OPT) { options(); continue; }
    if (r == M_BOOK) { book(); picture(PIC_TITLE); clear(15, 3); lit_(); continue; }
    if (r == M_PICK && !mission_()) continue;
    if (r == M_CONT) diff = sv.diff; else if (r != M_LINK) { u8 q = pick_(dl, 2, diff); if (q == 255) continue; diff = q; }
    return r;
  }
  return 255;
}
u8 ui_title(void) BANKED {
  u8 r, t = 0; picture(PIC_TITLE); song(M_TITLE); clear(15, 3); bold(4, 16, "PRESS START", TXT); lit_();
  while (!(hit[0] & (OKAY | J_B))) { tick_(); rs += 7; if (!(++t & 31)) { if (t & 32) clear(16, 1); else bold(4, 16, "PRESS START", TXT); } } sfx(S_TITLE);
  r = menu(0); if (!rs) rs = 0xACE1; if (r != M_LINK) song(0); dark_(); return r;
}

/* two consoles: wait for the other one, then both see the same menu and either player can choose. Which game, or 255 */
u8 ui_link(void) BANKED {
  u8 i, r, t = 0;
  picture(PIC_TITLE); lk_why = 0; if (!get_(4, &sv, sizeof sv)) memset(&sv, 0, sizeof sv); clear(15, 3); bold(3, 16, "LOOKING FOR", TXT); bold(15, 16, "P2", TXT); under("B: back", 17); lit_(); SC_REG = 0x80;
  while (1) { tick_(); if (hit[0] & J_B) { SC_REG = 0; sfx(S_BACK); dark_(); return 255; } if (!(++t & 15)) { put(18, 16, t & 16 ? '.' : ' ', TXT); } if (!(t & 1) && link_try()) break; }
  sfx(S_TAG); for (i = 0; i != 18; i++) dirty_[i] = 0; clear(15, 3); choice("LINKED", 16); under(me ? "You are player 2" : "You are player 1", 17); for (i = 0; i != 70; i++) tick_();
  while (co) {
    r = menu(1); if (!co) break; if (r == 255) { link_stop(); dark_(); return 255; }
    sides = 0;
    while (co) { choice(me ^ sides ? "YOU ARE VEY" : "YOU ARE RUSK", 16); under("left/right: swap", 17); do tick_(); while (co && !KEYS); if (KEYS & (J_LEFT | J_RIGHT)) { sides ^= 1; sfx(S_MOVE); } if (KEYS & J_B) { sfx(S_BACK); break; } if (KEYS & OKAY) { sfx(S_OK); song(0); dark_(); return co ? r : 255; } }
  }
  clear(15, 3); choice("LINK LOST", 16); sfx(S_NO); for (i = 0; i != 120; i++) tick_(); dark_(); return 255;
}

