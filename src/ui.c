#pragma bank 11
#include "ui_in.h"
#include "story.h"
/* Title, story, menus and the cartridge's memory. */
u8 dirty_[18], black, first;                                /* first: who goes first */
/* the pictures from a to b (PIC_ names) with their words */
void ui_story(u8 a, u8 b) BANKED { u8 i; for (; a <= b; a++) { picture(a); lit_(); for (i = st_first[a-1]; i != st_first[a]; i++) if (page(st_page[i], 13)) { dark_(); return; } dark_(); } }

/* ---------------------------------------------------------------- the cartridge's memory. Two places take turns: the newest one that adds up counts, so
   the power can go at any moment and at most the last stretch is lost */
save_t __at(0xD600) sv; rec_t __at(0xD680) rec; med_t __at(0xD6C0) med; u8 opt;
#define SLOT(i) ((u8 *)(0xA000+((u16)(i) << 8)))
FN u16 sum(const u8 *p, u8 n) { u8 a = 0x5A, b = 0xC3; while (n) { a += *p++; b += a; b = b << 1 | b >> 7; n--; } return a | (u16)b << 8; }
static u8 seq_[4], at_[4], alone;                           /* alone: the cable went, this game is nobody's to save */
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
void save_med(void) BANKED { set_(6, &med, sizeof med); }
u8 medals(void) BANKED { u8 n = 0; u16 g = med.got; while (g) { n += (u8)g & 1; g >>= 1; } return n; }
void ui_home(void) BANKED { alone = lk_why = 0; if (!get_(0, &sv, sizeof sv)) memset(&sv, 0, sizeof sv); }                 /* the game for one is the one to go on with */
void ui_boot(void) BANKED {
  black = 1; first = 0; memset(at_, 1, 4); memset(seq_, 0, 4); ui_home(); if (!get_(2, &rec, sizeof rec)) { memset(&rec, 0, sizeof rec); rec.opt = O_SHAKE | O_FLASH | O_MUSIC | O_BRUTAL; seq_[1] = 0; } if (!get_(6, &med, sizeof med)) memset(&med, 0, sizeof med); opt = rec.opt; gore_opt(); mus_on = opt & O_MUSIC ? 1 : 0;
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
  static const char *const on_[5] = { "SCREEN SHAKE", "FLASHES", "MUSIC", "GORE", "ERASE GAME" }; u8 i = 0, k, n, sure = 0;
  while (1) {
    choice(on_[i], 16); clear(17, 1); if (i == 4) print(2, 17, sure ? "A once more: gone" : "A: erase the game", TXT); else if (i == 3) print(5, 17, gore > 1 ? "A: is BRUTAL" : gore ? "A: is BLOODY" : "A: is OFF", TXT); else print(6, 17, opt & (1 << i) ? "A: is ON " : "A: is OFF", TXT);
    do tick_(); while (!hit[0]); k = hit[0]; n = sure; sure = 0;
    if (k & J_LEFT) { i = i ? i-1 : 4; sfx(S_MOVE); } if (k & J_RIGHT) { i = i == 4 ? 0 : i+1; sfx(S_MOVE); }
    if (k & J_A) { if (i == 3) { opt = gore_next(); gore_opt(); rec.opt = opt; sfx(gore ? S_BIGGORE : S_OK); } else if (i == 4) { if (n) { memset(&sv, 0, sizeof sv); set_(0, &sv, sizeof sv); set_(0, &sv, sizeof sv); sfx(S_BOOM); return; } sure = 1; sfx(S_WARN); } else { opt ^= 1 << i; rec.opt = opt; if (i == 2) { mus_on = opt & O_MUSIC ? 1 : 0; song(mus_on ? M_TITLE : 0); } sfx(S_OK); } }
    if (k & (J_B | J_START)) { save_rec(); sfx(S_BACK); return; }
  }
}
void ui_log(u8 n) BANKED { picture(PIC_LOG); clear(12, 6); bold(4, 12, "LOG   OF 7", TXT); tm_[(12 << 5)+8] = 228+n; lit_(); sfx(S_EVID); page(log_t[n], 13); dark_(); }
/* the medals: which ones, and how to get the one that is pointed at */
static const char *const md_t[N_MEDAL] = { "Tap B at a big one\nthat staggers.", "Rip 5 big ones in\none stage.", "A chain of 15\nkills.", "A chain of 40\nkills.", "Parry 10 times in\none stage.", "A stage without\none hit.", "Rip a giant that\nis stunned.", "Rank S in any\nstage.", "Do what a contract\nasks for.", "Own all eight\nweapons.", "A stage with two\nconsoles.", "Endless run:\nfive legs.", "Endless run:\nten legs.", "Boss rush:\nall seven giants.", "Get out of the\nsecond hive.", "Get out of there\non Hard." };
FN void medals_(void) {
  static const u16 ic[4] = { 0x0C41, 0x3DA4, 0x1E9F, 0x6FBF }; u8 i, k; char w[12]; plain(); memcpy(want+4, ic, 8); vq(B_ICONS, A_ICONS+640, 0x8800, 8); now_();
  bold(0, 0, "MEDALS", TXT); numr(17, 0, medals(), TXT); print(17, 0, "/16", TXT); rule(1); rule(10); rule(15); print(0, 16, "Each: 2 more cores", TXT); print(0, 17, "to begin a game with", TXT);
  for (i = 0; i != 16; i++) { u16 o = ((u16)(i & 8 ? 6 : 2) << 5)+2+((i & 7) << 1); k = med.got >> i & 1 ? 128 : 132; tm_[o] = k; tm_[o+1] = k+1; tm_[o+32] = k+2; tm_[o+33] = k+3; ta_[o] = ta_[o+1] = ta_[o+32] = ta_[o+33] = 1; dirty_[o >> 5] = dirty_[(o >> 5)+1] = 1; }
  i = 0; lit_();
  while (1) {
    clear(11, 4); word_(Y_M0+i, w); bold(0, 11, med.got >> i & 1 ? w : "NOT YET", TXT); print(0, 13, md_t[i], TXT); for (k = 0; k != 2; k++) put(2+k+((i & 7) << 1), i & 8 ? 8 : 4, '_', TXT);
    do tick_(); while (!KEYS); for (k = 0; k != 2; k++) put(2+k+((i & 7) << 1), i & 8 ? 8 : 4, ' ', TXT); k = KEYS; if (k & (J_UP | J_DOWN)) i ^= 8; else if (k & J_LEFT) i = (i-1) & 15; else if (k & J_RIGHT) i = (i+1) & 15; else break; sfx(S_MOVE);
  }
  sfx(S_OK); dark_();
}
/* what has been done so far */
FN void book(void) {
  u8 i, n = 0;
again:
  plain(); bold(0, 0, "SERVICE BOOK", TXT); rule(1); print(9, 2, "Normal Hard", TXT);
  for (i = 0; i != 7; i++) { put(0, 3+i, '1'+i, TXT); if (i < rec.open) { print(2, 3+i, place[i], TXT); bold(16-(i == 1), 3+i, " ", TXT); } else print(2, 3+i, "? ? ?", TXT); clear(3+i, 0); { char c[2]; c[1] = 0; c[0] = rank_c[rec.rank[0][i]]; bold(16, 3+i, c, TXT); c[0] = rank_c[rec.rank[1][i]]; bold(19, 3+i, c, TXT); } if (rec.logs & (1 << i)) n++; }
  rule(10); print(0, 11, "Endless", TXT); num(10, 11, rec.run[0], TXT); num(16, 11, rec.run[1], TXT); print(0, 12, "Rush", TXT); if (rec.rush[0]) clock_(8, 12, rec.rush[0], TXT); else print(8, 12, "--:--", TXT); if (rec.rush[1]) clock_(14, 12, rec.rush[1], TXT); else print(14, 12, "--:--", TXT);
  print(0, 13, "Best score", TXT); numr(20, 13, rec.best*10, TXT); print(0, 14, "Logs", TXT); put(5, 14, '0'+n, TXT); print(6, 14, "/7", TXT); print(10, 14, "Medals", TXT); numr(20, 14, medals(), TXT); rule(15); print(0, 16, n ? "A: read the logs" : "The logs are hidden.", TXT); print(0, 17, "SELECT: the medals", TXT); lit_();
  while (!(KEYS & (OKAY | J_B | J_SELECT))) tick_(); if (KEYS & J_SELECT) { sfx(S_OK); medals_(); n = 0; goto again; } if ((KEYS & J_A) && n) { sfx(S_OK); for (i = 0; i != 7; i++) if (rec.logs & (1 << i)) ui_log(i); n = 0; goto again; } sfx(S_BACK); dark_();
}
/* -> which game; the difficulty goes to diff, the stage of a mission to stage */
FN u8 mission_(void) {
  u8 i = 0, k; while (1) {
    choice(place[i], 16); clear(17, 1); print(2, 17, "Normal", TXT); put(9, 17, rank_c[rec.rank[0][i]], TXT); print(12, 17, "Hard", TXT); put(17, 17, rank_c[rec.rank[1][i]], TXT); if (!(rec.logs & (1 << i))) put(19, 17, '?', TXT);
    do tick_(); while (!KEYS); k = KEYS; if (k & J_LEFT) { i = i ? i-1 : rec.open-1; sfx(S_MOVE); } if (k & J_RIGHT) { i++; if (i >= rec.open) i = 0; sfx(S_MOVE); } if (k & OKAY) { sfx(S_OK); stage = i; return 1; } if (k & J_B) { sfx(S_BACK); return 0; }
  }
}
/* who goes first: both of them full length, and the one who isn't chosen stands in the dark. The left half has palettes 0-3, the right one 4-6. 0: back */
static const char *const who_t[2] = { "Twin pistols, rams,\none heart more.", "Shotgun, and phases\nthrough anything." };
FN u8 who_(void) {
  u8 i = first, q, k, go = 0, lv[2]; u16 *b = (u16 *)bgp; picture(PIC_CHOOSE); memcpy(b+28, want+28, 8); lv[0] = lv[1] = 0; black = 0;
  while (1) {
    clear(12, 6); if (i) { put(11, 12, '{', TXT); bold(13, 12, "VEY", TXT); put(17, 12, '}', TXT); } else { put(1, 12, '{', TXT); bold(3, 12, "RUSK", TXT); put(8, 12, '}', TXT); }
    print(1, 14, who_t[i], TXT); print(1, 17, "SELECT: swap later", TXT);
    do {
      for (q = 0; q != 2; q++) { k = q == i ? 8 : go ? 0 : 3; if (lv[q] != k) { if (lv[q] < k) lv[q]++; else lv[q]--; for (k = q ? 16 : 0; k != (q ? 28 : 16); k++) b[k] = want[k] == txt_pal[0] ? txt_pal[0] : lit(want[k], lv[q]); pal_new = P_BG; } }
      tick_(); if (go && !--go) { dark_(); return 1; }
    } while (go || !KEYS);
    if (KEYS & (J_LEFT | J_RIGHT)) { i = KEYS & J_RIGHT ? 1 : 0; sfx(S_MOVE); } else if (KEYS & OKAY) { first = i; go = 24; sfx(S_TAG); } else if (KEYS & J_B) { sfx(S_BACK); dark_(); return 0; }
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
    if (r == M_CONT) diff = sv.diff; else if (r != M_LINK) { u8 q = pick_(dl, 2, diff); if (q == 255) continue; diff = q; if (!link && !who_()) { picture(PIC_TITLE); clear(15, 3); lit_(); continue; } }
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

