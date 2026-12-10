/* jDefense for the Datafrog SF3500 - native C port.
 *
 * Based on jDefense 0.3 Beta by Aaron Fan (code) and Kurt Nelson (graphics),
 * GNU GPL v2. Game rules, numbers, maps and artwork are read from the original
 * files; the path graph (pathgraph.c) is a line-for-line port of the Java.
 * Differences from the Java game are listed in README.md ("What differs").
 */
#include <SDL.h>
#include <SDL_image.h>
#include <SDL_ttf.h>
#include <dirent.h>
#include <sys/stat.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "hwdisp.h"
#include "joykey.h"
#include "pathgraph.h"

/* ------------------------------------------------------------------ layout */
#define W 640
#define H 480
#define TILE 35
#define BAR_H 95
#define FIELD_H (H - BAR_H)
#define SIM_MS 30                 /* the Java EnemyManager steps every 30 ms */
#define MAX_ENEMIES 768
#define MAX_TOWERS 160
#define MAX_BULLETS 192
#define MAX_NAMES 32
#define MAX_MAPS 96
#define MAX_CATS 16
#define MAX_LEVEL 5
#define K(k) (1u << JK_##k)

/* ---------------------------------------------------------------- palette */
static const SDL_Color C_WHITE = {255, 255, 255, 255}, C_GOLD = {255, 225, 120, 255},
    C_GREY = {170, 182, 196, 255}, C_DIM = {120, 132, 148, 255}, C_GREEN = {90, 235, 110, 255},
    C_RED = {255, 95, 85, 255}, C_YELLOW = {255, 238, 70, 255},
    C_BLACK = {0, 0, 0, 255};

/* -------------------------------------------------------------------- art */
static const char *artkeys[] = {
    "background", "background.menu", "background.menu.top", "background.splash",
    "course.NS", "course.EW", "course.NSEW", "course.split", "course.NW", "course.NE", "course.SW", "course.SE",
    "course.start", "course.stop",
    "tower.1", "tower.2", "tower.3", "tower.4",
    "tower.1.selected", "tower.2.selected", "tower.3.selected", "tower.4.selected",
    "tower.1.bullet", "tower.2.bullet", "tower.3.bullet", "tower.4.bullet",
    "enemy.1", "enemy.2", "cursor.valid", "cursor.invalid", "upgrade.valid", "upgrade.invalid"};
enum { A_BG, A_BAR, A_PLATE, A_SPLASH, A_HPATH, A_VPATH, A_CROSS, A_SPLIT, A_NW, A_NE, A_SW, A_SE, A_PORTAL, A_CASTLE,
       A_T1, A_T2, A_T3, A_T4, A_S1, A_S2, A_S3, A_S4, A_B1, A_B2, A_B3, A_B4, A_E1, A_E2, A_CUR, A_BADCUR,
       A_GREEN, A_RED, ART_COUNT };

static SDL_Surface *fb, *art[ART_COUNT], *pip_on, *pip_off, *splash_scaled;
static TTF_Font *fonts[5];
enum { F_SMALL, F_MED, F_BOLD, F_BIG, F_TINY };

/* ------------------------------------------------------------ name lists */
static char skin_names[MAX_NAMES][48], skin_titles[MAX_NAMES][48];
/* Maps live in maps/<category>/<name>.map; a leading "1-" in the folder name orders the categories and is not shown.
 * Loose maps/<name>.map files go to the last category, "Custom". */
static char map_names[MAX_MAPS][48], map_path[MAX_MAPS][112], map_key[MAX_MAPS][112];
static int map_cat[MAX_MAPS], best_wave[MAX_MAPS];
static char cat_names[MAX_CATS][48];
static int n_cats, cat_first[MAX_CATS], cat_len[MAX_CATS];
static int n_maps, n_skins, map_choice, skin_choice;
static char menu_error[96];

/* ------------------------------------------------------------ game rules */
static struct {
    int money, citizens, wave0, wave_time, enemy_number, hp_base, hp_exp, bounty0, bounty_exp, resale;
    int cost[5], base[5][3], delta[5][3], upcost[3][MAX_LEVEL];
} R;
static const char *kind_name[3] = {"speed", "range", "damage"};

/* game.config table (read once; the old port reopened the file for every lookup) */
static struct { char key[56]; int val; } cfgtab[160];
static int ncfg;
static void cfg_load(void) {
    FILE *f = fopen("game.config", "r");
    char line[256], *eq;
    ncfg = 0;
    if (!f) return;
    while (fgets(line, sizeof line, f) && ncfg < 160) {
        if (line[0] == '#') continue;
        eq = strchr(line, '=');
        if (!eq) continue;
        *eq++ = 0;
        if (!(eq[0] == '-' || (eq[0] >= '0' && eq[0] <= '9'))) continue;
        snprintf(cfgtab[ncfg].key, sizeof cfgtab[ncfg].key, "%s", line);
        cfgtab[ncfg++].val = atoi(eq);
    }
    fclose(f);
}
static int cfg(const char *key, int def) {
    int i;
    for (i = 0; i < ncfg; i++) if (strcmp(cfgtab[i].key, key) == 0) return cfgtab[i].val;
    return def;
}
static void rules_load(void) {
    char key[64];
    int t, k, i;
    R.money = cfg("game.money", 100);        R.citizens = cfg("game.citizens", 10);
    R.wave0 = cfg("game.wave.starting", 1);  R.wave_time = cfg("game.wave.time", 20);
    R.enemy_number = cfg("enemy.number", 8); R.hp_base = cfg("enemy.health.base", 10);
    R.hp_exp = cfg("enemy.health.exponent", 120);
    R.bounty0 = cfg("enemy.bounty.starting", 1); R.bounty_exp = cfg("enemy.bounty.exponent", 102);
    R.resale = cfg("tower.resaleValue", 50);
    for (t = 1; t <= 4; t++) {
        snprintf(key, sizeof key, "tower.%d.cost", t); R.cost[t] = cfg(key, t * 10);
        for (k = 0; k < 3; k++) {
            snprintf(key, sizeof key, "tower.%d.%s", t, kind_name[k]);
            R.base[t][k] = cfg(key, k == 0 ? 650 : k == 1 ? 200 : 5);
            snprintf(key, sizeof key, "tower.%d.%s.upgrade", t, kind_name[k]);
            R.delta[t][k] = cfg(key, k == 2 ? 5 : 50);
        }
    }
    for (k = 0; k < 3; k++)
        for (i = 0; i < MAX_LEVEL; i++) {
            snprintf(key, sizeof key, "tower.%s.upgrade.%d", kind_name[k], i);
            R.upcost[k][i] = cfg(key, (i + 1) * 10);
        }
}

/* --------------------------------------------------------- random numbers */
static unsigned rng_state = 1;
static unsigned rnd(unsigned n) {      /* xorshift32; avoids libm and keeps tests repeatable */
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 17; rng_state ^= rng_state << 5;
    return n ? rng_state % n : 0;
}

/* ------------------------------------------------------------ game state */
typedef struct {
    int x, y;                /* world pixels, top-left of the 35x35 box */
    int node, move_count, dx, dy, delay;
    double hp, maxhp;
    int wave, kind, alive, doomed;
    unsigned die_ms, seq;
} Enemy;
typedef struct {
    int tx, ty, type, speed, range, damage, level[3], spent;
    unsigned next_fire;
} Tower;
typedef struct {
    int active, type, slot;
    float x0, y0, x1, y1;
    unsigned seq, born, dur;
} Bullet;

static PathGraph pg;
static Enemy enemies[MAX_ENEMIES];
static Tower towers[MAX_TOWERS];
static Bullet bullets[MAX_BULLETS];
static int n_towers, money, citizens, wave, time_left, time_label, kills, speed_mult = 1;
static int no_save;
static unsigned sim_ms, spawn_seq, ms_to_second;
static int tower_type = 1, cur_x, cur_y, cam_x, cam_y, menu_open, menu_row, sell_armed, jump_i, poi_i;
static int poi[2 * PG_MAXHEADS * 2][2], n_poi;
static char toast_text[80], banner_text[80];
static unsigned toast_until, banner_until;

enum { S_TITLE, S_PLAY, S_PAUSE, S_OVER, S_HELP, S_SCORES };
static int screen = S_TITLE, help_return = S_TITLE, title_row, pause_row, pending_row = -1, new_best;
static int score_sel, score_pending = -1;     /* high-scores screen: selected map; -1 none pending, -2 reset-all pending, else map pending */

/* ------------------------------------------------------------ small utils */
static unsigned wall_ms(void);
static int clampi(int v, int lo, int hi) { return v < lo ? lo : v > hi ? hi : v; }
static int tile_at(int x, int y) { return (x >= 0 && x < pg.w && y >= 0 && y < pg.h) ? pg.tile[y][x] : 0; }
static int isqrt_i(unsigned long v) {
    unsigned long r = 0, bit = 1ul << 30;
    while (bit > v) bit >>= 2;
    while (bit) { if (v >= r + bit) { v -= r + bit; r = (r >> 1) + bit; } else r >>= 1; bit >>= 2; }
    return (int)r;
}
static void toast(unsigned now, const char *fmt, int a, int b) {
    snprintf(toast_text, sizeof toast_text, fmt, a, b);
    toast_until = now + 2200;
}
static int ci(const char *s, const char *t) {              /* case-insensitive compare */
    for (; *s && *t; s++, t++) {
        int a = *s >= 'A' && *s <= 'Z' ? *s + 32 : *s, b = *t >= 'A' && *t <= 'Z' ? *t + 32 : *t;
        if (a != b) return a - b;
    }
    return *s - *t;
}
static int name_cmp(const void *a, const void *b) {
    int d = ci((const char *)a, (const char *)b);
    if (!ci((const char *)a, "default")) return -1;
    if (!ci((const char *)b, "default")) return 1;
    return d;
}

/* ------------------------------------------------------- options + lists */
typedef struct { char catkey[48], name[48], path[112]; } MapEnt;
static MapEnt ments[MAX_MAPS];
static int ment_cmp(const void *a, const void *b) {
    const MapEnt *x = (const MapEnt *)a, *y = (const MapEnt *)b;
    int d = strcmp(x->catkey, y->catkey);
    if (d) return d;
    if (!ci(x->name, "default")) return -1;
    if (!ci(y->name, "default")) return 1;
    return ci(x->name, y->name);
}
static void add_map(const char *catkey, const char *file, const char *path) {
    size_t n = strlen(file);
    if (n_maps >= MAX_MAPS || n <= 4 || n >= 47 || strcmp(file + n - 4, ".map")) return;
    snprintf(ments[n_maps].catkey, sizeof ments[0].catkey, "%s", catkey);
    memcpy(ments[n_maps].name, file, n - 4); ments[n_maps].name[n - 4] = 0;
    snprintf(ments[n_maps].path, sizeof ments[0].path, "%s", path);
    n_maps++;
}
static const char *cat_label(const char *key) {          /* "2-Small and Fast" -> "Small and Fast" */
    const char *p = key;
    while (*p >= '0' && *p <= '9') p++;
    if (p != key && (*p == '-' || *p == ' ')) p++;
    return p != key ? p : key;
}
static void scan_maps(void) {
    DIR *d, *sub;
    struct dirent *e, *f;
    char path[160], path2[200];
    struct stat st;
    int i;
    n_maps = n_cats = 0;
    if (!(d = opendir("maps"))) return;
    while ((e = readdir(d))) {
        if (e->d_name[0] == '.' || strlen(e->d_name) > 44) continue;
        snprintf(path, sizeof path, "maps/%s", e->d_name);
        if (stat(path, &st) != 0) continue;
        if (S_ISDIR(st.st_mode)) {
            if (!(sub = opendir(path))) continue;
            while ((f = readdir(sub))) {
                if (f->d_name[0] == '.') continue;
                snprintf(path2, sizeof path2, "%s/%s", path, f->d_name);
                if (strlen(path2) < 112) add_map(e->d_name, f->d_name, path2);
            }
            closedir(sub);
        } else add_map("~Custom", e->d_name, path);
    }
    closedir(d);
    qsort(ments, (size_t)n_maps, sizeof ments[0], ment_cmp);
    for (i = 0; i < n_maps; i++) {
        const char *rel = ments[i].path + 5;                      /* skip "maps/" */
        size_t rl = strlen(rel);
        if (i == 0 || strcmp(ments[i].catkey, ments[i - 1].catkey)) {
            if (n_cats >= MAX_CATS) { n_maps = i; break; }
            snprintf(cat_names[n_cats], sizeof cat_names[0], "%s", cat_label(ments[i].catkey));
            cat_first[n_cats] = i; cat_len[n_cats] = 0; n_cats++;
        }
        cat_len[n_cats - 1]++;
        map_cat[i] = n_cats - 1;
        snprintf(map_names[i], sizeof map_names[0], "%s", ments[i].name);
        snprintf(map_path[i], sizeof map_path[0], "%s", ments[i].path);
        snprintf(map_key[i], sizeof map_key[0], "%.*s", (int)(rl > 4 ? rl - 4 : rl), rel);
    }
}
/* A map by its key ("2-Small and Fast/Sprint"), or, failing that, by plain name. */
static int find_map(const char *s) {
    int i;
    for (i = 0; i < n_maps; i++) if (!strcmp(map_key[i], s)) return i;
    for (i = 0; i < n_maps; i++) if (!strcmp(map_names[i], s)) return i;
    return -1;
}

static void scan_lists(void) {
    DIR *d;
    struct dirent *e;
    char path[160], line[160];
    int i;
    n_skins = 0;
    if ((d = opendir("skins"))) {
        while ((e = readdir(d)) && n_skins < MAX_NAMES) {
            FILE *f;
            if (e->d_name[0] == '.' || strlen(e->d_name) > 46) continue;
            snprintf(path, sizeof path, "skins/%s/skin.config", e->d_name);
            if (!(f = fopen(path, "r"))) continue;
            fclose(f);
            snprintf(skin_names[n_skins++], sizeof skin_names[0], "%s", e->d_name);
        }
        closedir(d);
    }
    qsort(skin_names, (size_t)n_skins, sizeof skin_names[0], name_cmp);
    for (i = 0; i < n_skins; i++) {
        FILE *f;
        snprintf(path, sizeof path, "skins/%s/skin.config", skin_names[i]);
        snprintf(skin_titles[i], sizeof skin_titles[0], "%s", skin_names[i]);
        if ((f = fopen(path, "r"))) {
            while (fgets(line, sizeof line, f))
                if (!strncmp(line, "name=", 5)) {
                    line[strcspn(line, "\r\n")] = 0;
                    if (line[5]) snprintf(skin_titles[i], sizeof skin_titles[0], "%.47s", line + 5);
                    break;
                }
            fclose(f);
        }
    }
}
static int find_name(char names[][48], int n, const char *s) {
    int i;
    for (i = 0; i < n; i++) if (!strcmp(names[i], s)) return i;
    return -1;
}
static void options_load(void) {
    FILE *f = fopen("native-options.cfg", "r");
    char line[128];
    if (!f) return;
    while (fgets(line, sizeof line, f)) {
        char *eq = strchr(line, '=');
        int i;
        if (!eq) continue;
        *eq++ = 0;
        eq[strcspn(eq, "\r\n")] = 0;
        if (!strcmp(line, "map") && (i = find_map(eq)) >= 0) map_choice = i;
        else if (!strcmp(line, "skin") && (i = find_name(skin_names, n_skins, eq)) >= 0) skin_choice = i;
        else if (!strncmp(line, "best.", 5) && (i = find_map(line + 5)) >= 0) best_wave[i] = atoi(eq);
    }
    fclose(f);
}
static void options_save(void) {
    FILE *f;
    int i;
    if (no_save) return;
    f = fopen("native-options.cfg", "w");
    if (!f) return;
    if (n_maps) fprintf(f, "map=%s\n", map_key[map_choice]);
    if (n_skins) fprintf(f, "skin=%s\n", skin_names[skin_choice]);
    for (i = 0; i < n_maps; i++) if (best_wave[i] > 0) fprintf(f, "best.%s=%d\n", map_key[i], best_wave[i]);
    fclose(f);
}

/* ----------------------------------------------------------- image loading */
static SDL_Surface *to_argb(SDL_Surface *s) {
    SDL_Surface *r;
    if (!s) return NULL;
    r = SDL_ConvertSurfaceFormat(s, SDL_PIXELFORMAT_ARGB8888, 0);
    SDL_FreeSurface(s);
    return r;
}
static SDL_Surface *to_screen_format(SDL_Surface *s) {
    SDL_Surface *r;
    if (!s) return NULL;
    r = SDL_ConvertSurface(s, fb->format, 0);
    SDL_FreeSurface(s);
    return r;
}
/* Area-average resize in integer maths (the splash is photographic text; nearest-neighbour looks ragged). */
static SDL_Surface *resize_area(SDL_Surface *src, int dw, int dh) {
    SDL_Surface *d = SDL_CreateRGBSurfaceWithFormat(0, dw, dh, 32, SDL_PIXELFORMAT_ARGB8888);
    int x, y;
    if (!d) return NULL;
    SDL_LockSurface(src);
    for (y = 0; y < dh; y++) {
        int y0 = y * src->h / dh, y1 = (y + 1) * src->h / dh;
        if (y1 <= y0) y1 = y0 + 1;
        for (x = 0; x < dw; x++) {
            int x0 = x * src->w / dw, x1 = (x + 1) * src->w / dw, sx, sy, n = 0;
            unsigned a = 0, r = 0, g = 0, b = 0;
            if (x1 <= x0) x1 = x0 + 1;
            for (sy = y0; sy < y1 && sy < src->h; sy++) {
                const unsigned *row = (const unsigned *)((const unsigned char *)src->pixels + sy * src->pitch);
                for (sx = x0; sx < x1 && sx < src->w; sx++) {
                    unsigned p = row[sx];
                    a += p >> 24; r += (p >> 16) & 255; g += (p >> 8) & 255; b += p & 255; n++;
                }
            }
            if (n) ((unsigned *)((unsigned char *)d->pixels + y * d->pitch))[x] =
                ((a / n) << 24) | ((r / n) << 16) | ((g / n) << 8) | (b / n);
        }
    }
    SDL_UnlockSurface(src);
    return d;
}
static SDL_Surface *placeholder(int w, int h, int r, int g, int b) {
    SDL_Surface *s = SDL_CreateRGBSurfaceWithFormat(0, w, h, 32, SDL_PIXELFORMAT_ARGB8888);
    if (s) SDL_FillRect(s, NULL, SDL_MapRGBA(s->format, (Uint8)r, (Uint8)g, (Uint8)b, 255));
    return s;
}

static int skin_prop(int skin, const char *key, char *out, size_t size) {
    FILE *f;
    char path[160], line[256], *eq;
    snprintf(path, sizeof path, "skins/%s/skin.config", skin_names[skin]);
    if (!(f = fopen(path, "r"))) return 0;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '#' || line[0] == '/') continue;
        eq = strchr(line, '=');
        if (!eq) continue;
        *eq++ = 0;
        if (strcmp(line, key)) continue;
        eq[strcspn(eq, "\r\n")] = 0;
        snprintf(out, size, "skins/%s/%s", skin_names[skin], eq);
        fclose(f);
        return 1;
    }
    fclose(f);
    return 0;
}

/* Optional HUD colours in skin.config: hud.label, hud.time, hud.citizens, hud.wave, hud.money = RRGGBB.
 * The Java game ignores these keys; skins without them get the defaults the original stone plate needs. */
enum { H_LABEL, H_TIME, H_CITIZENS, H_WAVE, H_MONEY, H_COUNT };
static const char *hud_keys[H_COUNT] = {"hud.label", "hud.time", "hud.citizens", "hud.wave", "hud.money"};
static SDL_Color hud_col[H_COUNT];
/* Optional wording in skin.config: hud.unit (default "MU") and hud.name.time / .citizens / .wave / .money. */
static char hud_unit[16] = "MU";
static char hud_name[H_COUNT - 1][20] = {"Next in", "Citizens", "Wave", "Money"};
static void set_text_key(const char *line, const char *key, char *dst, size_t size) {
    size_t kl = strlen(key);
    if (!strncmp(line, key, kl) && line[kl] == '=') {
        snprintf(dst, size, "%s", line + kl + 1);
        dst[strcspn(dst, "\r\n")] = 0;
    }
}
static void load_hud_colors(int skin) {
    static const SDL_Color def[H_COUNT] = {{0, 0, 0, 255}, {210, 160, 0, 255}, {70, 110, 255, 255}, {235, 50, 40, 255}, {40, 200, 60, 255}};
    char path[160], line[256];
    FILE *f;
    int i;
    for (i = 0; i < H_COUNT; i++) hud_col[i] = def[i];
    snprintf(hud_unit, sizeof hud_unit, "MU");
    snprintf(hud_name[0], sizeof hud_name[0], "Next in"); snprintf(hud_name[1], sizeof hud_name[1], "Citizens");
    snprintf(hud_name[2], sizeof hud_name[2], "Wave"); snprintf(hud_name[3], sizeof hud_name[3], "Money");
    snprintf(path, sizeof path, "skins/%s/skin.config", skin_names[skin]);
    if (!(f = fopen(path, "r"))) return;
    while (fgets(line, sizeof line, f)) {
        char *eq = strchr(line, '=');
        unsigned v;
        if (!eq) continue;
        set_text_key(line, "hud.unit", hud_unit, sizeof hud_unit);
        set_text_key(line, "hud.name.time", hud_name[0], sizeof hud_name[0]);
        set_text_key(line, "hud.name.citizens", hud_name[1], sizeof hud_name[1]);
        set_text_key(line, "hud.name.wave", hud_name[2], sizeof hud_name[2]);
        set_text_key(line, "hud.name.money", hud_name[3], sizeof hud_name[3]);
        *eq++ = 0;
        for (i = 0; i < H_COUNT; i++)
            if (!strcmp(line, hud_keys[i]) && sscanf(eq, "%6x", &v) == 1)
                hud_col[i] = (SDL_Color){(Uint8)(v >> 16), (Uint8)(v >> 8), (Uint8)v, 255};
    }
    fclose(f);
}

static void load_skin(void) {
    int i, loaded = 0, sw, sh, w2;
    char path[256];
    unsigned t_load = wall_ms();
    for (i = 0; i < ART_COUNT; i++) { if (art[i]) SDL_FreeSurface(art[i]); art[i] = NULL; }
    if (pip_on) SDL_FreeSurface(pip_on);
    if (pip_off) SDL_FreeSurface(pip_off);
    if (splash_scaled) SDL_FreeSurface(splash_scaled);
    pip_on = pip_off = splash_scaled = NULL;
    if (!n_skins) return;
    load_hud_colors(skin_choice);
    for (i = 0; i < ART_COUNT; i++) {
        SDL_Surface *s = NULL;
        path[0] = 0;
        if (skin_prop(skin_choice, artkeys[i], path, sizeof path)) s = IMG_Load(path);
        if (s) {
            loaded++;
            art[i] = (i == A_BG || i == A_BAR) ? to_screen_format(s) : to_argb(s);
        } else {
            fprintf(stderr, "jdefense: missing art %s (%s)\n", artkeys[i], path);
            art[i] = (i == A_BG || i == A_BAR) ? placeholder(W, 160, 0, 0, 12)
                   : (i == A_PLATE) ? placeholder(245, 70, 70, 70, 76)
                   : (i == A_SPLASH) ? NULL
                   : (i == A_CASTLE || i == A_PORTAL) ? placeholder(35, 70, 150, 90, 60)
                   : placeholder(i >= A_E1 && i <= A_E2 ? 30 : 35, 35, 150, 60, 150);
        }
    }
    fprintf(stderr, "jdefense: skin=%s assets=%d/%d\n", skin_names[skin_choice], loaded, ART_COUNT);
    /* upgrade pips shrink to 24x12 once, instead of scaling every frame */
    if (art[A_GREEN] && art[A_RED]) {
        pip_on = SDL_CreateRGBSurfaceWithFormat(0, 24, 12, 32, SDL_PIXELFORMAT_ARGB8888);
        pip_off = SDL_CreateRGBSurfaceWithFormat(0, 24, 12, 32, SDL_PIXELFORMAT_ARGB8888);
        if (pip_on) SDL_BlitScaled(art[A_GREEN], NULL, pip_on, NULL);
        if (pip_off) SDL_BlitScaled(art[A_RED], NULL, pip_off, NULL);
    }
    /* title picture: fit the height of the screen's upper part, crop the credits baked into the image */
    if (art[A_SPLASH]) {
        const int h2 = 372, fullh = h2 * 100 / 78;     /* picture keeps its aspect over its top 78%; credits sit below */
        SDL_Surface *full;
        sw = art[A_SPLASH]->w; sh = art[A_SPLASH]->h;
        w2 = sw * fullh / sh;
        full = resize_area(art[A_SPLASH], w2, fullh);
        splash_scaled = SDL_CreateRGBSurfaceWithFormat(0, W, h2, 32, SDL_PIXELFORMAT_ARGB8888);
        if (full && splash_scaled) {
            SDL_Rect src = {w2 > W ? (w2 - W) / 2 : 0, 0, w2 > W ? W : w2, h2};
            SDL_Rect dst = {w2 < W ? (W - w2) / 2 : 0, 0, 0, 0};
            SDL_FillRect(splash_scaled, NULL, 0xFF000000u);
            SDL_BlitSurface(full, &src, splash_scaled, &dst);
        }
        if (full) SDL_FreeSurface(full);
        if (splash_scaled) splash_scaled = to_screen_format(splash_scaled);   /* opaque + native format: plain copy each frame */
    }
    fprintf(stderr, "jdefense: skin load took %u ms\n", wall_ms() - t_load);
}

/* ------------------------------------------------------------- text cache */
typedef struct { SDL_Surface *s; char str[72]; unsigned rgb; int font; } TextEnt;
static TextEnt tcache[192];
static int n_tcache;
static SDL_Surface *text_surf(int font, const char *str, SDL_Color c) {
    unsigned rgb = ((unsigned)c.r << 16) | ((unsigned)c.g << 8) | c.b;
    int i;
    for (i = 0; i < n_tcache; i++)
        if (tcache[i].font == font && tcache[i].rgb == rgb && !strcmp(tcache[i].str, str)) return tcache[i].s;
    if (n_tcache == 192) {
        for (i = 0; i < n_tcache; i++) SDL_FreeSurface(tcache[i].s);
        n_tcache = 0;
    }
    if (!fonts[font] || !str[0]) return NULL;
    tcache[n_tcache].s = TTF_RenderUTF8_Blended(fonts[font], str, c);
    if (!tcache[n_tcache].s) return NULL;
    snprintf(tcache[n_tcache].str, sizeof tcache[n_tcache].str, "%s", str);
    tcache[n_tcache].rgb = rgb; tcache[n_tcache].font = font;
    return tcache[n_tcache++].s;
}
/* align: 0 left, 1 centre, 2 right of x */
static void text(int font, int x, int y, const char *str, SDL_Color c, int align, int shadow) {
    SDL_Surface *s = text_surf(font, str, c);
    SDL_Rect d;
    if (!s) return;
    d.x = align == 1 ? x - s->w / 2 : align == 2 ? x - s->w : x;
    d.y = y;
    if (shadow) {
        SDL_Surface *sh = text_surf(font, str, C_BLACK);
        SDL_Rect e = {d.x + 1, d.y + 1, 0, 0};
        if (sh) SDL_BlitSurface(sh, NULL, fb, &e);
    }
    SDL_BlitSurface(s, NULL, fb, &d);
}

static int text_w(int font, const char *str) {
    int w = 0, h = 0;
    if (fonts[font] && str[0]) TTF_SizeUTF8(fonts[font], str, &w, &h);
    return w;
}
/* Prices carry the skin's currency word ("MU", "nuts", "crumbs", "cookies"): use the small font, or the tiny one when the
 * word would not fit the space it is drawn in. */
static int fit_font(const char *str, int maxw) { return text_w(F_SMALL, str) <= maxw ? F_SMALL : F_TINY; }

/* -------------------------------------------------------- draw primitives */
static void fill(int x, int y, int w, int h, int r, int g, int b) {
    SDL_Rect d = {x, y, w, h};
    SDL_FillRect(fb, &d, SDL_MapRGB(fb->format, (Uint8)r, (Uint8)g, (Uint8)b));
}
static void frame_rect(int x, int y, int w, int h, SDL_Color c) {
    fill(x, y, w, 1, c.r, c.g, c.b); fill(x, y + h - 1, w, 1, c.r, c.g, c.b);
    fill(x, y, 1, h, c.r, c.g, c.b); fill(x + w - 1, y, 1, h, c.r, c.g, c.b);
}
static void shade(int x, int y, int w, int h, int passes) {     /* darken the framebuffer in place */
    int yy, i, p;
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > W) w = W - x;
    if (y + h > H) h = H - y;
    for (yy = y; yy < y + h; yy++) {
        Uint16 *row = (Uint16 *)((Uint8 *)fb->pixels + yy * fb->pitch) + x;
        for (i = 0; i < w; i++) {
            Uint16 v = row[i];
            for (p = 0; p < passes; p++) v = (Uint16)((v & 0xF7DE) >> 1);
            row[i] = v;
        }
    }
}
static void panel(int x, int y, int w, int h) {
    shade(x, y, w, h, 2);
    frame_rect(x, y, w, h, (SDL_Color){110, 122, 142, 255});
}
static void blit(SDL_Surface *s, int x, int y) {
    SDL_Rect d = {x, y, 0, 0};
    if (s) SDL_BlitSurface(s, NULL, fb, &d);
}
static void blit_c(SDL_Surface *s, int bx, int by, int bw, int bh) {   /* Java JLabel centres its icon */
    if (s) blit(s, bx + (bw - s->w) / 2, by + (bh - s->h) / 2);
}
static void ring(int cx, int cy, int r, Uint16 col, int dash) {
    int x = r, y = 0, err = 1 - r, n = 0;
    Uint16 *px = (Uint16 *)fb->pixels;
    int pitch = fb->pitch / 2;
#define PLOT(a, b) do { int X = cx + (a), Y = cy + (b); if (X >= 0 && X < W && Y >= 0 && Y < FIELD_H) px[Y * pitch + X] = col; } while (0)
    while (x >= y) {
        if (!dash || ((n / 3) & 1) == 0) {
            PLOT(x, y); PLOT(y, x); PLOT(-y, x); PLOT(-x, y); PLOT(-x, -y); PLOT(-y, -x); PLOT(y, -x); PLOT(x, -y);
        }
        n++; y++;
        if (err < 0) err += 2 * y + 1; else { x--; err += 2 * (y - x) + 1; }
    }
#undef PLOT
}

/* ------------------------------------------------------------ world mapping */
static int wx2s(int wx) { return wx - cam_x; }
static int wy2s(int wy) { return wy - cam_y; }
static void clamp_cam(void) {
    int wide = pg.w * TILE, tall = (pg.h + 1) * TILE;      /* one extra tile on top for portal/castle sprites */
    if (wide <= W) cam_x = -(W - wide) / 2;
    else { if (cam_x < 0) cam_x = 0; if (cam_x > wide - W) cam_x = wide - W; }
    if (tall <= FIELD_H) cam_y = -TILE - (FIELD_H - tall) / 2;
    else { if (cam_y < -TILE) cam_y = -TILE; if (cam_y > pg.h * TILE - FIELD_H) cam_y = pg.h * TILE - FIELD_H; }
}
static void center_on(int tx, int ty) {
    cam_x = tx * TILE + TILE / 2 - W / 2;
    cam_y = ty * TILE + TILE / 2 - FIELD_H / 2;
    clamp_cam();
}
static void follow_cursor(void) {
    if (pg.w * TILE > W) {
        if (cur_x * TILE - cam_x < TILE) cam_x = cur_x * TILE - TILE;
        if (cur_x * TILE - cam_x > W - 2 * TILE) cam_x = cur_x * TILE - (W - 2 * TILE);
    }
    if ((pg.h + 1) * TILE > FIELD_H) {
        if (cur_y * TILE - cam_y < TILE) cam_y = cur_y * TILE - TILE;
        if (cur_y * TILE - cam_y > FIELD_H - 2 * TILE) cam_y = cur_y * TILE - (FIELD_H - 2 * TILE);
    }
    clamp_cam();
}

/* ------------------------------------------------------------------- rules */
static double hp_for_wave(int w) {                     /* health.base * (exp/100)^w without libm */
    double h = R.hp_base, m = R.hp_exp / 100.0;
    int i;
    for (i = 0; i < w && h < 1e15; i++) h *= m;
    return h;
}
static int bounty_for_wave(int w) {
    double b = R.bounty0, m = R.bounty_exp / 100.0;
    int i;
    for (i = 0; i < w && b < 1e6; i++) b *= m;
    return (int)b;
}
static int tower_at(int tx, int ty) {
    int i;
    for (i = 0; i < n_towers; i++) if (towers[i].tx == tx && towers[i].ty == ty) return i;
    return -1;
}
static int next_cost(int kind, int level) { return level >= MAX_LEVEL ? 0 : R.upcost[kind][level]; }
static int sell_value(const Tower *t) { return t->spent * R.resale / 100; }
static void add_money(int d) { money += d; if (money > 9999999) money = 9999999; if (money < 0) money = 0; }

static void start_game(void) {
    int x, y, i;
    memset(enemies, 0, sizeof enemies); memset(towers, 0, sizeof towers); memset(bullets, 0, sizeof bullets);
    n_towers = 0; kills = 0; speed_mult = 1; sim_ms = 0; spawn_seq = 0; ms_to_second = 0;
    rules_load();
    money = R.money * pg.nheads;
    citizens = R.citizens * pg.ends;
    wave = R.wave0; time_left = time_label = R.wave_time;
    tower_type = 1; menu_open = 0; sell_armed = 0; jump_i = 0; poi_i = 0; toast_until = banner_until = 0; new_best = 0;
    n_poi = 0;
    for (i = 0; i < pg.nheads && n_poi < 60; i++) { poi[n_poi][0] = pg.nodes[pg.heads[i]].x; poi[n_poi++][1] = pg.nodes[pg.heads[i]].y; }
    for (y = 0; y < pg.h; y++) for (x = 0; x < pg.w; x++) if (pg.tile[y][x] == 'E' && n_poi < 120) { poi[n_poi][0] = x; poi[n_poi++][1] = y; }
    /* cursor: first open ground tile next to the first portal */
    cur_x = pg.nodes[pg.heads[0]].x; cur_y = pg.nodes[pg.heads[0]].y;
    {
        static const int near_[8][2] = {{1, 1}, {-1, 1}, {1, -1}, {-1, -1}, {2, 0}, {-2, 0}, {0, 2}, {0, -2}};
        for (i = 0; i < 8; i++) {
            int nx = cur_x + near_[i][0], ny = cur_y + near_[i][1];
            if (tile_at(nx, ny) == '~') { cur_x = nx; cur_y = ny; break; }
        }
    }
    cam_x = pg.nodes[pg.heads[0]].x * TILE + TILE / 2 - W / 2;   /* Java centres the first portal */
    cam_y = pg.nodes[pg.heads[0]].y * TILE + TILE / 2 - FIELD_H / 2;
    clamp_cam();
    screen = S_PLAY;
    fprintf(stderr, "jdefense: game start map=%s portals=%d money=%d citizens=%d\n", map_names[map_choice], pg.nheads, money, citizens);
}

static void spawn_wave(unsigned now) {
    int h, j, i, n = R.enemy_number, made = 0;
    double hp = hp_for_wave(wave);
    (void)now;
    for (h = 0; h < pg.nheads; h++)
        for (j = 0; j < n; j++) {
            Enemy *e = NULL;
            for (i = 0; i < MAX_ENEMIES; i++) if (!enemies[i].alive) { e = &enemies[i]; break; }
            if (!e) break;
            memset(e, 0, sizeof *e);
            e->alive = 1; e->node = pg.heads[h];
            e->x = pg.nodes[e->node].x * TILE; e->y = pg.nodes[e->node].y * TILE;
            e->delay = 8 * j; e->kind = (j % 2 == 0) ? 0 : 1;        /* Java: even ids look like enemy.1 */
            e->hp = e->maxhp = hp; e->wave = wave; e->seq = spawn_seq++;
            made++;
        }
    snprintf(banner_text, sizeof banner_text, "Wave %d   enemy health %.0f", wave, hp);
    banner_until = sim_ms + 2600;
    fprintf(stderr, "jdefense: wave=%d enemies=%d hp=%.1f\n", wave, made, hp);
    wave++;
    time_left = time_label = 20;                                      /* the Java resets to a literal 20 */
}

/* One EnemyManager step (Enemy.advance in the Java). */
static void enemy_step(Enemy *e) {
    PGNode *cur;
    if (e->delay > 0) { e->delay--; return; }
    if (e->move_count == 0) {
        cur = &pg.nodes[e->node];
        if (cur->nnext > 0) {
            int sx = cur->x, sy = cur->y, nx;
            switch (cur->dir) {
            case PG_NORTH: e->dx = 0; e->dy = -5; break;
            case PG_SOUTH: e->dx = 0; e->dy = 5; break;
            case PG_EAST: e->dx = 5; e->dy = 0; break;
            case PG_WEST: e->dx = -5; e->dy = 0; break;
            }
            nx = cur->next[rnd(cur->nnext)];
            e->node = nx;
            e->move_count = (abs(pg.nodes[nx].x - sx) + abs(pg.nodes[nx].y - sy)) * 7;
        } else {                       /* reached the castle */
            e->alive = 0;
            if (citizens > 0) {
                citizens--;
                if (citizens == 0) {
                    screen = S_OVER;
                    new_best = (wave - 1 > best_wave[map_choice]);
                    if (new_best) { best_wave[map_choice] = wave - 1; options_save(); }
                    fprintf(stderr, "jdefense: game over wave=%d kills=%d towers=%d\n", wave - 1, kills, n_towers);
                }
            }
        }
    } else {
        e->x += e->dx; e->y += e->dy;
        e->move_count--;
    }
}

static int alive_idx[MAX_ENEMIES], n_alive;
static void fire_tower(Tower *t) {
    Enemy *best = NULL;
    int i, r2 = t->range * t->range, tx = t->tx * TILE, ty = t->ty * TILE;
    for (i = 0; i < n_alive; i++) {
        Enemy *e = &enemies[alive_idx[i]];
        long dx, dy;
        if (e->doomed) continue;
        dx = e->x - tx; dy = e->y - ty;
        if (dx * dx + dy * dy > r2) continue;
        if (!best || e->seq < best->seq) best = e;      /* Java: first enemy in spawn order */
    }
    if (!best) { t->next_fire = sim_ms + 100; return; }          /* Java polls an idle tower every 100 ms */
    {
        Bullet *b = NULL;
        int dx = best->x - tx, dy = best->y - ty, k;
        unsigned dur = (unsigned)isqrt_i((unsigned long)((long)dx * dx + (long)dy * dy));
        if (dur < 60) dur = 60;
        for (k = 0; k < MAX_BULLETS; k++) if (!bullets[k].active) { b = &bullets[k]; break; }
        if (b) {
            b->active = 1; b->type = t->type; b->slot = (int)(best - enemies); b->seq = best->seq;
            b->x0 = (float)tx; b->y0 = (float)ty; b->x1 = (float)best->x; b->y1 = (float)best->y;
            b->born = sim_ms; b->dur = dur;
        }
        best->hp -= t->damage;
        if (best->hp <= 0) {            /* the bullet still has to arrive before the enemy disappears */
            best->doomed = 1; best->die_ms = sim_ms + dur;
            add_money(bounty_for_wave(best->wave)); kills++;
        }
        t->next_fire = sim_ms + (unsigned)(t->speed > 60 ? t->speed : 60);
    }
}

static void sim_tick(unsigned now) {
    int i;
    sim_ms += SIM_MS;
    for (i = 0; i < MAX_ENEMIES; i++) {
        Enemy *e = &enemies[i];
        if (!e->alive) continue;
        if (e->doomed && sim_ms >= e->die_ms) { e->alive = 0; continue; }
        enemy_step(e);
        if (screen != S_PLAY) return;
    }
    for (i = 0, n_alive = 0; i < MAX_ENEMIES; i++) if (enemies[i].alive) alive_idx[n_alive++] = i;
    for (i = 0; i < n_towers; i++) if (sim_ms >= towers[i].next_fire) fire_tower(&towers[i]);
    for (i = 0; i < MAX_BULLETS; i++) {
        Bullet *b = &bullets[i];
        if (!b->active) continue;
        if (sim_ms - b->born >= b->dur) { b->active = 0; continue; }
        if (enemies[b->slot].alive && enemies[b->slot].seq == b->seq) { b->x1 = (float)enemies[b->slot].x; b->y1 = (float)enemies[b->slot].y; }
    }
    ms_to_second += SIM_MS;
    while (ms_to_second >= 1000) {
        ms_to_second -= 1000;
        /* Java: the label shows the value BEFORE the decrement, and the wave goes out one tick after -1 */
        if (time_left > -1) { time_label = time_left; time_left--; } else spawn_wave(now);
    }
}

/* ---------------------------------------------------------- tower actions */
static int can_build(int tx, int ty) { return tile_at(tx, ty) == '~' && tower_at(tx, ty) < 0 && n_towers < MAX_TOWERS; }
static int build_tower(unsigned now, int tx, int ty, int type) {
    Tower *t;
    int k;
    if (tile_at(tx, ty) != '~') { toast(now, "Towers go on open ground", 0, 0); return 0; }
    if (tower_at(tx, ty) >= 0 || n_towers >= MAX_TOWERS) return 0;
    if (money < R.cost[type]) { char f[48]; snprintf(f, sizeof f, "Need %%d %s (have %%d)", hud_unit); toast(now, f, R.cost[type], money); return 0; }
    t = &towers[n_towers++];
    memset(t, 0, sizeof *t);
    t->tx = tx; t->ty = ty; t->type = type;
    t->speed = R.base[type][0]; t->range = R.base[type][1]; t->damage = R.base[type][2];
    t->spent = R.cost[type];
    t->next_fire = sim_ms;
    k = R.cost[type];
    add_money(-k);
    return 1;
}
static int upgrade_tower(unsigned now, Tower *t, int kind) {
    int c;
    if (t->level[kind] >= MAX_LEVEL) { toast(now, "Already at maximum", 0, 0); return 0; }
    c = next_cost(kind, t->level[kind]);
    if (money < c) { char f[48]; snprintf(f, sizeof f, "Need %%d %s (have %%d)", hud_unit); toast(now, f, c, money); return 0; }
    if (kind == 0) t->speed -= R.delta[t->type][0];
    else if (kind == 1) t->range += R.delta[t->type][1];
    else t->damage += R.delta[t->type][2];
    t->level[kind]++; t->spent += c; add_money(-c);
    return 1;
}
static void sell_tower(int idx) {
    add_money(sell_value(&towers[idx]));
    memmove(&towers[idx], &towers[idx + 1], (size_t)(n_towers - idx - 1) * sizeof(Tower));
    n_towers--;
}

/* ------------------------------------------------------------------ drawing */
static void draw_map_tile(int x, int y) {
    int sx = wx2s(x * TILE), sy = wy2s(y * TILE), id = -1;
    switch (pg.tile[y][x]) {
    case '=': id = A_HPATH; break;  case '|': id = A_VPATH; break;  case '#': id = A_CROSS; break;
    case 'Y': id = A_SPLIT; break;  case 'J': id = A_NW; break;     case 'L': id = A_NE; break;
    case '7': id = A_SW; break;     case 'r': id = A_SE; break;
    }
    if (id >= 0) blit(art[id], sx, sy);
}
static void draw_field(unsigned now) {
    SDL_Rect clip = {0, 0, W, FIELD_H}, full = {0, 0, W, H};
    int x, y, i, x0, x1, y0, y1;
    Tower *under = NULL;
    SDL_SetClipRect(fb, &clip);
    blit(art[A_BG], 0, 0);
    x0 = cam_x / TILE - 1; x1 = (cam_x + W) / TILE + 1; y0 = cam_y / TILE - 1; y1 = (cam_y + FIELD_H) / TILE + 2;
    x0 = clampi(x0, 0, pg.w); y0 = clampi(y0, 0, pg.h); x1 = clampi(x1, 0, pg.w); y1 = clampi(y1, 0, pg.h);
    for (y = y0; y < y1; y++) for (x = x0; x < x1; x++) draw_map_tile(x, y);
    i = tower_at(cur_x, cur_y);
    if (i >= 0) under = &towers[i];
    for (i = 0; i < n_towers; i++) {
        Tower *t = &towers[i];
        int sel = (t == under);
        blit_c(art[(sel ? A_S1 : A_T1) + t->type - 1], wx2s(t->tx * TILE), wy2s(t->ty * TILE), TILE, TILE);
    }
    for (i = 0; i < MAX_ENEMIES; i++) {
        Enemy *e = &enemies[i];
        int sx, sy;
        if (!e->alive) continue;
        sx = wx2s(e->x); sy = wy2s(e->y);
        if (sx < -TILE || sx > W || sy < -TILE || sy > FIELD_H) continue;
        blit_c(art[A_E1 + e->kind], sx, sy, TILE, TILE);
        if (e->hp < e->maxhp && !e->doomed) {                    /* health bar, only once damaged */
            int w = (int)(26.0 * e->hp / e->maxhp);
            if (w < 1) w = 1;
            fill(sx + 4, sy - 1, 27, 4, 0, 0, 0);
            fill(sx + 5, sy, w, 2, w > 13 ? 80 : 240, w > 13 ? 230 : 90, 70);
        }
    }
    for (y = y0; y < y1 + 1 && y < pg.h; y++) for (x = x0; x < x1; x++) {         /* portals and castles sit above the crowd */
        char c = pg.tile[y][x];
        if (c == 'S') blit_c(art[A_PORTAL], wx2s(x * TILE), wy2s((y - 1) * TILE), TILE, 2 * TILE);
        else if (c == 'E') blit_c(art[A_CASTLE], wx2s(x * TILE), wy2s((y - 1) * TILE), TILE, 2 * TILE);
    }
    for (i = 0; i < MAX_BULLETS; i++) {
        Bullet *b = &bullets[i];
        float p;
        if (!b->active) continue;
        p = (float)(sim_ms - b->born) / (float)b->dur;
        if (p > 1) p = 1;
        blit_c(art[A_B1 + b->type - 1], wx2s((int)(b->x0 + (b->x1 - b->x0) * p)), wy2s((int)(b->y0 + (b->y1 - b->y0) * p)), TILE, 20);
    }
    /* range rings: tower under the cursor, or the planned tower on empty ground */
    if (screen == S_PLAY || screen == S_PAUSE) {
        int cx = wx2s(cur_x * TILE) + TILE / 2, cy = wy2s(cur_y * TILE) + TILE / 2;
        if (under) {
            ring(cx, cy, under->range, SDL_MapRGB(fb->format, 255, 235, 120), 0);
            if (menu_open && menu_row == 1 && under->level[1] < MAX_LEVEL)
                ring(cx, cy, under->range + R.delta[under->type][1], SDL_MapRGB(fb->format, 120, 255, 140), 1);
        } else if (tile_at(cur_x, cur_y) == '~')
            ring(cx, cy, R.base[tower_type][1], SDL_MapRGB(fb->format, 150, 190, 255), 1);
        if (!under) blit_c(art[(tile_at(cur_x, cur_y) == '~' && money >= R.cost[tower_type]) ? A_CUR : A_BADCUR], wx2s(cur_x * TILE), wy2s(cur_y * TILE), TILE, TILE);
    }
    if (banner_until > sim_ms && screen == S_PLAY) {
        shade(W / 2 - 150, 6, 300, 26, 1);
        text(F_MED, W / 2, 9, banner_text, C_GOLD, 1, 1);
    }
    SDL_SetClipRect(fb, &full);
    (void)now;
}

static void draw_stat(int x, const char *label, const char *value, SDL_Color c) {
    text(F_SMALL, x, FIELD_H + 6, label, hud_col[H_LABEL], 1, 0);
    text(F_BOLD, x, FIELD_H + 22, value, c, 1, 1);
}
static void draw_tower_panel(const Tower *t, int active, unsigned now) {
    static const char *names[3] = {"Speed", "Range", "Power"};
    char b[64];
    int k, i, y;
    blit(art[A_T1 + t->type - 1], 8, FIELD_H + 6);
    snprintf(b, sizeof b, "Tower %d", t->type);
    text(F_SMALL, 26, FIELD_H + 44, b, C_GREY, 1, 0);
    for (k = 0; k < 3; k++) {
        int val = k == 0 ? t->speed : k == 1 ? t->range : t->damage, nv = val, cost = next_cost(k, t->level[k]);
        SDL_Color col = (active && menu_row == k) ? C_GOLD : C_WHITE;
        y = FIELD_H + 3 + k * 17;
        if (active && menu_row == k) fill(48, y - 1, 336, 17, 62, 74, 100);
        text(F_MED, 54, y, names[k], col, 0, 0);
        for (i = 0; i < MAX_LEVEL; i++) blit(i < t->level[k] ? pip_on : pip_off, 118 + i * 26, y + 2);
        if (t->level[k] >= MAX_LEVEL) text(F_SMALL, 255, y + 2, "MAX", C_GREEN, 0, 0);
        else {
            nv = k == 0 ? val - R.delta[t->type][0] : k == 1 ? val + R.delta[t->type][1] : val + R.delta[t->type][2];
            char pv[32];
            int cf;
            snprintf(pv, sizeof pv, "%d\xE2\x86\x92%d", val, nv);
            snprintf(b, sizeof b, "%d %s", cost, hud_unit);
            cf = fit_font(b, 380 - text_w(F_SMALL, "000\xE2\x86\x92" "000") - 252 - 10);    /* one size for the whole column */
            text(cf, 252, y + (cf == F_TINY ? 4 : 2), b, money >= cost ? C_GREEN : C_RED, 0, 0);
            text(F_SMALL, 380, y + 2, pv, C_GREY, 2, 0);
        }
        if (t->level[k] >= MAX_LEVEL) { snprintf(b, sizeof b, "%d", val); text(F_SMALL, 380, y + 2, b, C_GREY, 2, 0); }
    }
    y = FIELD_H + 3 + 3 * 17;
    if (active && menu_row == 3) fill(48, y - 1, 336, 17, 62, 74, 100);
    if (sell_armed && active && menu_row == 3) snprintf(b, sizeof b, "Press A again to sell for +%d %s", sell_value(t), hud_unit);
    else snprintf(b, sizeof b, "Sell   +%d %s", sell_value(t), hud_unit);
    text(F_MED, 54, y, b, (active && menu_row == 3) ? C_GOLD : C_WHITE, 0, 0);
    (void)now;
}
static void draw_palette(void) {
    int i;
    char b[48];
    for (i = 1; i <= 4; i++) {
        int x = 6 + (i - 1) * 62, sel = (i == tower_type), afford = money >= R.cost[i];
        if (sel) { fill(x, FIELD_H + 3, 58, 60, 50, 62, 90); frame_rect(x, FIELD_H + 3, 58, 60, C_GOLD); }
        blit(art[A_T1 + i - 1], x + 11, FIELD_H + 7);
        snprintf(b, sizeof b, "%d %s", R.cost[i], hud_unit);
        {
            int pf = fit_font(b, 58);
            text(pf, x + 29, FIELD_H + 46 + (pf == F_TINY ? 2 : 0), b, afford ? C_WHITE : C_RED, 1, 0);
        }
    }
    snprintf(b, sizeof b, "Tower %d", tower_type);
    text(F_MED, 262, FIELD_H + 3, b, C_GOLD, 0, 0);
    snprintf(b, sizeof b, "Range %d", R.base[tower_type][1]);
    text(F_SMALL, 262, FIELD_H + 24, b, C_GREY, 0, 0);
    snprintf(b, sizeof b, "Shot %d ms", R.base[tower_type][0]);
    text(F_SMALL, 262, FIELD_H + 39, b, C_GREY, 0, 0);
    snprintf(b, sizeof b, "Power %d", R.base[tower_type][2]);
    text(F_SMALL, 262, FIELD_H + 54, b, C_GREY, 0, 0);
}
static void draw_hud(unsigned now) {
    char b[48];
    int i = tower_at(cur_x, cur_y);
    const char *hint;
    blit(art[A_BAR], 0, FIELD_H);
    frame_rect(0, FIELD_H, W, 1, (SDL_Color){90, 100, 120, 255});
    if (i >= 0) draw_tower_panel(&towers[i], menu_open, now);
    else draw_palette();
    /* the stone plate with the four counters, as in the Java window */
    blit(art[A_PLATE], 394, FIELD_H + 2);
    snprintf(b, sizeof b, "%d", time_label);       draw_stat(394 + 29, hud_name[0], b, hud_col[H_TIME]);
    snprintf(b, sizeof b, "%d", citizens);         draw_stat(394 + 90, hud_name[1], b, hud_col[H_CITIZENS]);
    snprintf(b, sizeof b, "%d", wave);             draw_stat(394 + 144, hud_name[2], b, hud_col[H_WAVE]);
    snprintf(b, sizeof b, "%d", money);            draw_stat(394 + 199, hud_name[3], b, hud_col[H_MONEY]);
    if (speed_mult > 1) { snprintf(b, sizeof b, "x%d", speed_mult); text(F_BOLD, 632, FIELD_H + 76, b, C_YELLOW, 2, 1); }
    if (toast_until > now) { shade(0, FIELD_H - 24, W, 22, 1); text(F_MED, W / 2, FIELD_H - 24, toast_text, C_YELLOW, 1, 1); hint = NULL; }
    else if (menu_open) hint = "Up/Down choose   A buy / sell   B back";
    else if (i >= 0) hint = "A manage tower   X next wave   Y speed   Start menu";
    else hint = "A build   L1/R1 tower   X next wave   Y speed   Start menu";
    if (hint) text(F_SMALL, 8, FIELD_H + 77, hint, C_DIM, 0, 0);
}

static void draw_map_preview(int x, int y, int box) {
    PathGraph *p = &pg;
    int t, tx, ty, px, py;
    t = box / (p->w > p->h ? p->w : p->h);
    if (t < 2) t = 2;
    px = x + (box - t * p->w) / 2; py = y + (box - t * p->h) / 2;
    fill(x, y, box, box, 6, 8, 16);
    frame_rect(x, y, box, box, (SDL_Color){70, 80, 100, 255});
    for (ty = 0; ty < p->h; ty++) for (tx = 0; tx < p->w; tx++) {
        char c = p->tile[ty][tx];
        if (c == '~') continue;
        if (c == 'S') fill(px + tx * t, py + ty * t, t, t, 70, 230, 90);
        else if (c == 'E') fill(px + tx * t, py + ty * t, t, t, 240, 90, 70);
        else if (c == 'Y') fill(px + tx * t, py + ty * t, t, t, 255, 255, 255);
        else fill(px + tx * t, py + ty * t, t, t, 170, 180, 195);
    }
}

static const char *help_lines[] = {
    "D-pad        move the cursor (hold to run)",
    "A            build the chosen tower / manage a tower",
    "L1 / R1      choose tower type 1-4",
    "L2 / R2      jump to the previous / next tower",
    "Select       jump to portals and castles",
    "X            send the next wave now",
    "Y            game speed x1 / x2 / x3",
    "Start        pause menu     Select+Start  exit",
    "",
    "Stop the enemies reaching the castle. Each one that gets",
    "through costs a citizen. Kills pay money; spend it on",
    "towers, upgrades (speed, range, power) and sales (50%).",
    NULL};

static void draw_menu_rows(int x, int y, int w, const char **rows, const char **vals, int n, int sel, int pitch) {
    int i;
    for (i = 0; i < n; i++) {
        int yy = y + i * pitch;
        if (i == sel) fill(x, yy - 2, w, pitch - 2, 62, 78, 110);
        text(F_MED, x + 12, yy, rows[i], i == sel ? C_GOLD : C_WHITE, 0, 0);
        if (vals && vals[i]) text(F_MED, x + w - 10, yy, vals[i], i == sel ? C_GOLD : C_GREY, 2, 0);
    }
}

static void draw_screen(unsigned now) {
    char b0[96], b1[96], b2[64];
    if (screen == S_TITLE) {
        const char *rows[7] = {"Start Game", "Category", "Map", "Skin", "High scores", "How to play", "Quit"};
        const char *vals[7] = {NULL, b2, b0, b1, NULL, NULL, NULL};
        fill(0, 0, W, H, 0, 0, 0);
        if (splash_scaled) blit(splash_scaled, 0, 0);
        snprintf(b2, sizeof b2, "\xE2\x97\x82 %s \xE2\x96\xB8", n_maps ? cat_names[map_cat[map_choice]] : "-");
        snprintf(b0, sizeof b0, "\xE2\x97\x82 %s \xE2\x96\xB8", n_maps ? map_names[map_choice] : "-");
        snprintf(b1, sizeof b1, "\xE2\x97\x82 %s \xE2\x96\xB8", n_skins ? skin_titles[skin_choice] : "-");
        panel(110, 264, 420, 164);
        draw_menu_rows(116, 270, 300, rows, vals, 7, title_row, 22);
        if (n_maps && !menu_error[0]) draw_map_preview(432, 274, 88);
        if (menu_error[0]) text(F_SMALL, 476, 304, "bad map", C_RED, 1, 0);
        if (n_maps && best_wave[map_choice] > 0) {
            snprintf(b2, sizeof b2, "Best: wave %d", best_wave[map_choice]);
            text(F_SMALL, 476, 368, b2, C_GOLD, 1, 0);
        }
        if (menu_error[0]) text(F_SMALL, W / 2, 420, menu_error, C_RED, 1, 1);
        text(F_SMALL, W / 2, 432, "jDefense by Aaron Fan, graphics by Kurt Nelson  -  GNU GPL v2", C_GREY, 1, 1);
        text(F_SMALL, W / 2, 450, "D-pad choose   Left/Right change   A select   Select+Start exit", C_DIM, 1, 1);
        return;
    }
    if (screen == S_SCORES) {
        enum { VIS = 16, PITCH = 22, TOP = 68 };
        static int top_line;
        int lines = n_maps + n_cats, sel_line = score_sel + map_cat[score_sel] + 1, l, played = 0, i;
        char buf[96];
        fill(0, 0, W, H, 0, 0, 0);
        if (art[A_BG]) blit(art[A_BG], 0, 0);
        panel(40, 14, 560, 452);
        text(F_BOLD, W / 2, 22, "High scores", C_GOLD, 1, 0);
        for (i = 0; i < n_maps; i++) if (best_wave[i] > 0) played++;
        snprintf(buf, sizeof buf, "best wave reached on each map     %d of %d played", played, n_maps);
        text(F_SMALL, W / 2, 50, buf, C_DIM, 1, 0);
        /* keep the selected map (and its category title) in view */
        if (sel_line - (cat_first[map_cat[score_sel]] == score_sel ? 1 : 0) < top_line) top_line = sel_line - (cat_first[map_cat[score_sel]] == score_sel ? 1 : 0);
        if (sel_line >= top_line + VIS) top_line = sel_line - VIS + 1;
        if (top_line > lines - VIS) top_line = lines - VIS;
        if (top_line < 0) top_line = 0;
        for (l = top_line; l < lines && l < top_line + VIS; l++) {
            int y = TOP + (l - top_line) * PITCH, c = 0, m = -1;
            for (c = 0; c < n_cats; c++) {                                    /* what is on line l? */
                if (l == cat_first[c] + c) break;
                if (l > cat_first[c] + c && l <= cat_first[c] + c + cat_len[c]) { m = l - c - 1; break; }
            }
            if (m < 0) {
                text(F_MED, 60, y + 2, cat_names[c], C_GOLD, 0, 0);
                fill(60, y + 19, 520, 1, 120, 100, 50);
            } else {
                int pend = (score_pending == m) || score_pending == -2;
                if (m == score_sel) fill(56, y - 1, 528, PITCH - 2, pend ? 110 : 62, pend ? 50 : 78, pend ? 50 : 110);
                text(F_MED, 84, y + 2, map_names[m], m == score_sel ? C_GOLD : C_WHITE, 0, 0);
                if (best_wave[m] > 0) { snprintf(buf, sizeof buf, "wave %d", best_wave[m]); text(F_MED, 566, y + 2, buf, pend ? C_RED : C_GREEN, 2, 0); }
                else text(F_MED, 566, y + 2, "-", C_DIM, 2, 0);
            }
        }
        if (top_line > 0) text(F_SMALL, W - 58, 22, "\xE2\x96\xB2 more", C_DIM, 2, 0);
        if (top_line + VIS < lines) text(F_SMALL, W - 58, 444, "\xE2\x96\xBC more", C_DIM, 2, 0);
        if (score_pending == -2) text(F_MED, W / 2, 428, "Press Y again to erase ALL high scores", C_RED, 1, 0);
        else if (score_pending >= 0) { snprintf(buf, sizeof buf, "Press X again to reset %s", map_names[score_pending]); text(F_MED, W / 2, 428, buf, C_RED, 1, 0); }
        text(F_SMALL, W / 2, 448, "Up/Down map   L1/R1 category   X reset map   Y reset all   B back", C_DIM, 1, 0);
        return;
    }
    if (screen == S_HELP) {
        int i;
        fill(0, 0, W, H, 0, 0, 0);
        if (art[A_BG]) blit(art[A_BG], 0, 0);
        panel(36, 24, 568, 432);
        text(F_BOLD, W / 2, 36, "How to play", C_GOLD, 1, 0);
        for (i = 0; help_lines[i]; i++) text(F_MED, 60, 80 + i * 27, help_lines[i], C_WHITE, 0, 0);
        text(F_SMALL, W / 2, 432, "Press A or B to go back", C_DIM, 1, 0);
        return;
    }
    draw_field(now);
    draw_hud(now);
    if (screen == S_PAUSE) {
        const char *rows[6] = {"Resume", "Send next wave", "Game speed", "How to play", "Main menu", "Quit game"};
        const char *vals[6] = {NULL, NULL, b0, NULL, pending_row == 4 ? "A again to confirm" : NULL, pending_row == 5 ? "A again to confirm" : NULL};
        snprintf(b0, sizeof b0, "\xE2\x97\x82 x%d \xE2\x96\xB8", speed_mult);
        shade(0, 0, W, H, 1);
        panel(150, 90, 340, 6 * 30 + 44);
        text(F_BOLD, W / 2, 98, "Paused", C_GOLD, 1, 0);
        draw_menu_rows(156, 138, 328, rows, vals, 6, pause_row, 30);
    } else if (screen == S_OVER) {
        shade(0, 0, W, H, 1);
        panel(150, 100, 340, 210);
        text(F_BIG, W / 2, 112, "Game over", C_RED, 1, 1);
        snprintf(b0, sizeof b0, "The castle fell on wave %d", wave - 1);
        text(F_MED, W / 2, 168, b0, C_WHITE, 1, 0);
        snprintf(b1, sizeof b1, "%d enemies stopped   %d towers", kills, n_towers);
        text(F_SMALL, W / 2, 198, b1, C_GREY, 1, 0);
        if (new_best) text(F_MED, W / 2, 224, "New best for this map!", C_GOLD, 1, 0);
        else { snprintf(b2, sizeof b2, "Best on this map: wave %d", best_wave[map_choice]); text(F_SMALL, W / 2, 228, b2, C_GREY, 1, 0); }
        text(F_SMALL, W / 2, 262, "A  main menu        B  play again", C_DIM, 1, 0);
        text(F_SMALL, W / 2, 282, "(towers cannot be saved; the game is endless)", C_DIM, 1, 0);
    }
}

/* -------------------------------------------------------------------- input */
typedef struct { unsigned held_since, last; } Rep;
static Rep rep[4];
/* D-pad pulses: immediate on press, then repeat after a delay, faster the longer it is held. */
static unsigned dpad_pulses(unsigned keys, unsigned now) {
    static const unsigned bits[4] = {1u << JK_UP, 1u << JK_DOWN, 1u << JK_LEFT, 1u << JK_RIGHT};
    unsigned out = 0;
    int i;
    for (i = 0; i < 4; i++) {
        if (!(keys & bits[i])) { rep[i].held_since = 0; continue; }
        if (!rep[i].held_since) { rep[i].held_since = now ? now : 1; rep[i].last = now; out |= bits[i]; continue; }
        {
            unsigned held = now - rep[i].held_since, gap = held > 1200 ? 45 : held > 600 ? 70 : 110;
            if (held > 280 && now - rep[i].last >= gap) { rep[i].last = now; out |= bits[i]; }
        }
    }
    return out;
}

static int load_selected_map(void) {
    char path[96];
    int code;
    menu_error[0] = 0;
    if (!n_maps) { snprintf(menu_error, sizeof menu_error, "No maps found in maps/"); return 0; }
    snprintf(path, sizeof path, "%s", map_path[map_choice]);
    code = pg_load(&pg, path);
    if (code != PG_GOOD) { snprintf(menu_error, sizeof menu_error, "%s: %s", map_names[map_choice], pg_error(code)); return 0; }
    return 1;
}

static void back_to_title(void) {
    screen = S_TITLE; pending_row = -1; menu_open = 0;
    load_selected_map();
}

/* Returns 0 to quit. */
static int handle_input(unsigned keys, unsigned pressed, unsigned now, unsigned wall) {
    unsigned pulse = dpad_pulses(keys, wall);
    static int sel_state;                  /* 1 = Select held alone, 2 = another button joined it */
    if ((keys & (K(SELECT) | K(START))) == (K(SELECT) | K(START))) return 0;

    if (screen == S_TITLE) {
        if (pulse & K(UP)) title_row = (title_row + 6) % 7;
        if (pulse & K(DOWN)) title_row = (title_row + 1) % 7;
        if (title_row == 1 && n_maps && (pulse & (K(LEFT) | K(RIGHT)))) {          /* category: jump to its first map */
            int c = (map_cat[map_choice] + ((pulse & K(RIGHT)) ? 1 : n_cats - 1)) % n_cats;
            map_choice = cat_first[c];
            load_selected_map(); options_save();
        }
        if (title_row == 2 && n_maps && (pulse & (K(LEFT) | K(RIGHT)))) {          /* map: cycle inside the category */
            int c = map_cat[map_choice], k = map_choice - cat_first[c];
            k = (k + ((pulse & K(RIGHT)) ? 1 : cat_len[c] - 1)) % cat_len[c];
            map_choice = cat_first[c] + k;
            load_selected_map(); options_save();
        }
        if (title_row == 3 && n_skins && (pulse & (K(LEFT) | K(RIGHT)))) {
            skin_choice = (skin_choice + ((pulse & K(RIGHT)) ? 1 : n_skins - 1)) % n_skins;
            load_skin(); options_save();
        }
        if (pressed & K(A)) {
            if (title_row <= 3) { if (load_selected_map()) start_game(); }
            else if (title_row == 4) { score_sel = map_choice; score_pending = -1; screen = S_SCORES; }
            else if (title_row == 5) { help_return = S_TITLE; screen = S_HELP; }
            else return 0;
        }
        if (pressed & K(START) && load_selected_map()) start_game();
    } else if (screen == S_HELP) {
        if (pressed & (K(A) | K(B) | K(START))) screen = help_return;
    } else if (screen == S_SCORES) {
        if (n_maps && (pulse & K(UP))) { score_sel = (score_sel + n_maps - 1) % n_maps; score_pending = -1; }
        if (n_maps && (pulse & K(DOWN))) { score_sel = (score_sel + 1) % n_maps; score_pending = -1; }
        if (n_maps && (pressed & (K(L1) | K(R1)))) {                          /* jump between categories */
            int c = (map_cat[score_sel] + ((pressed & K(R1)) ? 1 : n_cats - 1)) % n_cats;
            score_sel = cat_first[c]; score_pending = -1;
        }
        if (pressed & K(X)) {                                                 /* reset this map: press twice */
            if (score_pending == score_sel) { best_wave[score_sel] = 0; options_save(); score_pending = -1; }
            else score_pending = score_sel;
        }
        if (pressed & K(Y)) {                                                 /* reset everything: press twice */
            if (score_pending == -2) { memset(best_wave, 0, sizeof best_wave); options_save(); score_pending = -1; }
            else score_pending = -2;
        }
        if (pressed & (K(B) | K(START) | K(A))) { screen = S_TITLE; score_pending = -1; }
    } else if (screen == S_OVER) {
        if (pressed & K(A)) back_to_title();
        else if (pressed & K(B)) { if (load_selected_map()) start_game(); }
    } else if (screen == S_PAUSE) {
        if (pulse & K(UP)) { pause_row = (pause_row + 5) % 6; pending_row = -1; }
        if (pulse & K(DOWN)) { pause_row = (pause_row + 1) % 6; pending_row = -1; }
        if (pause_row == 2 && (pulse & (K(LEFT) | K(RIGHT)))) speed_mult = (speed_mult + ((pulse & K(RIGHT)) ? 0 : 1)) % 3 + 1;
        if (pressed & (K(B) | K(START))) screen = S_PLAY;
        else if (pressed & K(A)) {
            switch (pause_row) {
            case 0: screen = S_PLAY; break;
            case 1: spawn_wave(now); screen = S_PLAY; break;
            case 2: speed_mult = speed_mult % 3 + 1; break;
            case 3: help_return = S_PAUSE; screen = S_HELP; break;
            case 4: if (pending_row == 4) back_to_title(); else pending_row = 4; break;
            case 5: if (pending_row == 5) return 0; pending_row = 5; break;
            }
        }
    } else {                                    /* S_PLAY */
        int ti = tower_at(cur_x, cur_y);
        if (menu_open && ti < 0) menu_open = 0;
        if (menu_open) {
            Tower *t = &towers[ti];
            if (pulse & K(UP)) { menu_row = (menu_row + 3) % 4; sell_armed = 0; }
            if (pulse & K(DOWN)) { menu_row = (menu_row + 1) % 4; sell_armed = 0; }
            if (pressed & (K(B) | K(START))) { menu_open = 0; sell_armed = 0; if (pressed & K(START)) screen = S_PAUSE; }
            else if (pressed & K(A)) {
                if (menu_row < 3) upgrade_tower(now, t, menu_row);
                else if (!sell_armed) sell_armed = 1;
                else { sell_tower(ti); menu_open = 0; sell_armed = 0; }
            }
        } else {
            int dx = !!(pulse & K(RIGHT)) - !!(pulse & K(LEFT)), dy = !!(pulse & K(DOWN)) - !!(pulse & K(UP));
            if (dx || dy) {
                cur_x += dx; cur_y += dy;
                cur_x = clampi(cur_x, 0, pg.w - 1);
                cur_y = clampi(cur_y, 0, pg.h - 1);
                follow_cursor();
            }
            if (pressed & K(L1)) tower_type = tower_type == 1 ? 4 : tower_type - 1;
            if (pressed & K(R1)) tower_type = tower_type == 4 ? 1 : tower_type + 1;
            if (pressed & K(A)) {
                if (ti >= 0) { menu_open = 1; menu_row = 0; sell_armed = 0; }
                else build_tower(now, cur_x, cur_y, tower_type);
            }
            if ((pressed & K(L2)) && n_towers) { jump_i = (jump_i + n_towers - 1) % n_towers; cur_x = towers[jump_i].tx; cur_y = towers[jump_i].ty; center_on(cur_x, cur_y); }
            if ((pressed & K(R2)) && n_towers) { jump_i = (jump_i + 1) % n_towers; cur_x = towers[jump_i].tx; cur_y = towers[jump_i].ty; center_on(cur_x, cur_y); }
            if (pressed & K(X)) { spawn_wave(now); }
            if (pressed & K(Y)) { speed_mult = speed_mult % 3 + 1; toast(now, "Game speed x%d", speed_mult, 0); }
            if (pressed & K(START)) { screen = S_PAUSE; pause_row = 0; pending_row = -1; }
            /* Select alone jumps between portals and castles; Select+Start is the exit chord above */
            if (pressed & K(SELECT)) sel_state = 1;
            if ((keys & K(SELECT)) && (pressed & ~K(SELECT))) sel_state = 2;
            if (!(keys & K(SELECT)) && sel_state) {
                if (sel_state == 1 && n_poi) { poi_i = (poi_i + 1) % n_poi; cur_x = poi[poi_i][0]; cur_y = poi[poi_i][1]; center_on(cur_x, cur_y); }
                sel_state = 0;
            }
        }
    }
    return 1;
}

/* ---------------------------------------------------------------- test hooks */
typedef struct { int frame, hold; unsigned keys; } ScriptEv;
static ScriptEv script[256];
static int n_script;
static const char *key_names[] = {"LEFT", "RIGHT", "UP", "DOWN", "A", "B", "L1", "R1", "X", "Y", "START", "SELECT", "L2", "R2"};
static void parse_script(const char *s) {
    char buf[2048], *tok, *save = NULL;
    snprintf(buf, sizeof buf, "%s", s);
    for (tok = strtok_r(buf, " ,", &save); tok && n_script < 256; tok = strtok_r(NULL, " ,", &save)) {
        char *colon = strchr(tok, ':'), *k, *ks = NULL, *star;
        ScriptEv *e = &script[n_script];
        int i;
        if (!colon) continue;
        *colon++ = 0;
        e->frame = atoi(tok); e->hold = 1; e->keys = 0;
        if ((star = strchr(colon, '*'))) { *star++ = 0; e->hold = atoi(star); }
        for (k = strtok_r(colon, "+", &ks); k; k = strtok_r(NULL, "+", &ks))
            for (i = 0; i < JK_COUNT; i++) if (!strcmp(k, key_names[i])) e->keys |= 1u << i;
        n_script++;
    }
}
static unsigned script_keys(int frame) {
    unsigned k = 0;
    int i;
    for (i = 0; i < n_script; i++) if (frame >= script[i].frame && frame < script[i].frame + script[i].hold) k |= script[i].keys;
    return k;
}

static int bot_type;           /* test switch --bot-type N: always build tower N */
/* Greedy test player: builds near the path and upgrades, to soak-test long games. */
static void bot_play(unsigned now) {
    static int cool;
    int x, y, bx = -1, by = -1, best = -1, i;
    if (screen != S_PLAY) return;
    if (cool-- > 0) return;
    cool = 20;
    if (money >= R.cost[2] + 10) {
        for (y = 0; y < pg.h; y++) for (x = 0; x < pg.w; x++) {
            int near_ = 0, dx, dy;
            if (!can_build(x, y)) continue;
            for (dy = -2; dy <= 2; dy++) for (dx = -2; dx <= 2; dx++) { int c = tile_at(x + dx, y + dy); if (c && c != '~') near_++; }
            if (near_ > best) { best = near_; bx = x; by = y; }
        }
        if (bx >= 0) build_tower(now, bx, by, bot_type ? bot_type : 1 + (int)(rnd(4) % 4));
    }
    for (i = 0; i < n_towers; i++) { int k; for (k = 0; k < 3; k++) if (money > 60 && towers[i].level[k] < MAX_LEVEL) upgrade_tower(now, &towers[i], k); }
}

/* --------------------------------------------------------------------- main */
static unsigned wall_ms(void) { return SDL_GetTicks(); }

int main(int argc, char **argv) {
    unsigned keys, prior = 0, pressed, now, wall = 0, acc = 0, last_wall;
    int set_best = 0, running = 1, headless = 0, frames = -1, i, frame = 0, autostart = 0, bot = 0, exit_code = 0;
    const char *shot_file[8] = {0};
    int shot_frame[8], n_shot = 0;
    unsigned seed = 0;
    static unsigned short warmup[W * H];
    unsigned perf_t0 = 0, perf_draw = 0, perf_present = 0;
    int perf_n = 0;

    setvbuf(stdout, NULL, _IOLBF, 0); setvbuf(stderr, NULL, _IOLBF, 0);
    cfg_load();
    scan_maps();
    scan_lists();
    { int sp = find_name(skin_names, n_skins, "space"); if (sp >= 0) skin_choice = sp; }   /* the Java default skin */
    options_load();
    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--headless")) headless = 1;
        else if (!strcmp(argv[i], "--frames") && i + 1 < argc) frames = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--map") && i + 1 < argc) { int m = find_map(argv[++i]); if (m >= 0) map_choice = m; }
        else if (!strcmp(argv[i], "--bot-type") && i + 1 < argc) bot_type = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--set-best") && i + 1 < argc) set_best = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--skin") && i + 1 < argc) { int s = find_name(skin_names, n_skins, argv[++i]); if (s >= 0) skin_choice = s; }
        else if (!strcmp(argv[i], "--script") && i + 1 < argc) parse_script(argv[++i]);
        else if (!strcmp(argv[i], "--shot") && i + 1 < argc && n_shot < 8) {
            char *c = strchr(argv[++i], ':');
            if (c) { *c++ = 0; shot_frame[n_shot] = atoi(argv[i]); shot_file[n_shot++] = c; }
        }
        else if (!strcmp(argv[i], "--seed") && i + 1 < argc) seed = (unsigned)atoi(argv[++i]);
        else if (!strcmp(argv[i], "--start")) autostart = 1;
        else if (!strcmp(argv[i], "--bot")) bot = 1;
        else if (!strcmp(argv[i], "--graph")) {                 /* print the path graph and exit (no SDL needed) */
            printf("MAP %s code=%d", map_names[map_choice], pg_load(&pg, map_path[map_choice]));
            printf(" ends=%d heads=%d\n", pg.ends, pg.nheads);
            return 0;
        }
        else { fprintf(stderr, "usage: %s [--headless --frames N --start --map NAME --skin NAME --script \"F:KEY+KEY*HOLD ...\" --shot F:file.bmp --seed N --bot]\n", argv[0]); return 2; }
    }
    if (!n_maps) { fprintf(stderr, "no maps\n"); return 1; }
    no_save = headless;
    if (set_best) for (i = 0; i < n_maps; i++) best_wave[i] = set_best;       /* test hook */
    rng_state = seed ? seed : 0x9E3779B9u ^ SDL_GetTicks();
    if (!rng_state) rng_state = 1;

    if (!headless) {
        if (hwdisp_init() != 0) { fprintf(stderr, "hwdisp init failed\n"); return 1; }
        hwdisp_present(warmup, W, H, W * 2);
    }
    setenv("SDL_VIDEODRIVER", "dummy", 1);
    if (SDL_Init(0) < 0) { fprintf(stderr, "SDL: %s\n", SDL_GetError()); hwdisp_deinit(); return 1; }
    if ((IMG_Init(IMG_INIT_PNG) & IMG_INIT_PNG) == 0) { fprintf(stderr, "PNG init: %s\n", IMG_GetError()); SDL_Quit(); hwdisp_deinit(); return 1; }
    fb = SDL_CreateRGBSurfaceWithFormat(0, W, H, 16, SDL_PIXELFORMAT_RGB565);
    if (!fb) { fprintf(stderr, "framebuffer: %s\n", SDL_GetError()); return 1; }
    if (TTF_Init() == 0) {
        fonts[F_SMALL] = TTF_OpenFont("fonts/DejaVuSans.ttf", 12);
        fonts[F_MED] = TTF_OpenFont("fonts/DejaVuSans.ttf", 14);
        fonts[F_BOLD] = TTF_OpenFont("fonts/DejaVuSans-Bold.ttf", 20);
        fonts[F_BIG] = TTF_OpenFont("fonts/DejaVuSans-Bold.ttf", 34);
        fonts[F_TINY] = TTF_OpenFont("fonts/DejaVuSans.ttf", 10);
    }
    if (!fonts[F_SMALL] || !fonts[F_MED] || !fonts[F_BOLD] || !fonts[F_BIG] || !fonts[F_TINY]) {
        fprintf(stderr, "font: %s\n", TTF_GetError());
        return 1;
    }
    if (!headless) joykey_init();
    fprintf(stderr, "jdefense: startup maps=%d skins=%d\n", n_maps, n_skins);
    if (!n_skins) { fprintf(stderr, "jdefense: no skins found\n"); return 1; }
    load_skin();
    load_selected_map();
    if (autostart && !menu_error[0]) start_game();
    if (headless && frames < 0) frames = 300;

    last_wall = wall_ms();
    while (running) {
        unsigned t_a, t_b, t_c;
        if (headless) { wall = (unsigned)frame * SIM_MS; keys = script_keys(frame); now = wall; }
        else { wall = wall_ms(); keys = joykey_read(); now = wall; }
        pressed = keys & ~prior; prior = keys;
        if (pressed && getenv("JDEF_DEBUG")) fprintf(stderr, "jdefense: input raw=0x%04x pressed=0x%04x screen=%d\n", joykey_read_raw(), pressed, screen);
        running = handle_input(keys, pressed, sim_ms, wall);
        (void)now;
        if (screen == S_PLAY) {
            if (bot) bot_play(sim_ms);
            if (headless) acc = SIM_MS * (unsigned)speed_mult;
            else { acc += (wall - last_wall) * (unsigned)speed_mult; if (acc > 300) acc = 300; }
        } else acc = 0;
        last_wall = wall;
        while (acc >= SIM_MS && screen == S_PLAY) { sim_tick(sim_ms); acc -= SIM_MS; }
        t_a = wall_ms();
        draw_screen(sim_ms);
        t_b = wall_ms();
        if (!headless) hwdisp_present(fb->pixels, W, H, fb->pitch);
        t_c = wall_ms();
        for (i = 0; i < n_shot; i++)
            if (shot_frame[i] == frame && SDL_SaveBMP(fb, shot_file[i]) != 0) { fprintf(stderr, "jdefense: screenshot: %s\n", SDL_GetError()); exit_code = 1; }
        frame++;
        if (headless && frame > frames) break;
        if (!headless) {
            perf_draw += t_b - t_a; perf_present += t_c - t_b;
            if (++perf_n == 600) {
                fprintf(stderr, "jdefense: perf 600 frames in %u ms (draw %u ms, present %u ms)\n", wall_ms() - perf_t0, perf_draw, perf_present);
                perf_n = 0; perf_draw = perf_present = 0; perf_t0 = wall_ms();
            }
            { unsigned used = wall_ms() - wall; SDL_Delay(used < 28 ? 30 - used : 2); }
        }
    }
    if (headless) {
        int hp_sum = 0;
        for (i = 0; i < MAX_ENEMIES; i++) if (enemies[i].alive) hp_sum++;
        int best_sum = 0;
        for (i = 0; i < n_maps; i++) best_sum += best_wave[i];
        printf("RESULT screen=%d wave=%d money=%d citizens=%d towers=%d kills=%d enemies=%d best_sum=%d\n", screen, wave, money, citizens, n_towers, kills, hp_sum, best_sum);
    }
    fprintf(stderr, "jdefense: normal exit screen=%d wave=%d\n", screen, wave);
    for (i = 0; i < ART_COUNT; i++) if (art[i]) SDL_FreeSurface(art[i]);
    for (i = 0; i < 5; i++) if (fonts[i]) TTF_CloseFont(fonts[i]);
    TTF_Quit(); IMG_Quit(); SDL_FreeSurface(fb);
    if (!headless) hwdisp_deinit();
    SDL_Quit();
    return exit_code;
}
