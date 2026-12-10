/* See pathgraph.h. Ported from GameFrame.java (parseMap, findPath) and
 * PathNode.java of jDefense 0.3 Beta, GPLv2, by Aaron Fan and Kurt Nelson. */
#include "pathgraph.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static PathGraph *G;
static unsigned char traveled[PG_MAXDIM][PG_MAXDIM];   /* traveled[y][x] */
static int overflow;

static int new_node(int x, int y, int dir) {
    PGNode *n;
    if (G->nnodes >= PG_MAXNODES) { overflow = 1; return G->nnodes - 1; }
    n = &G->nodes[G->nnodes];
    memset(n, 0, sizeof *n);
    n->x = (short)x; n->y = (short)y; n->dir = (signed char)dir;
    return G->nnodes++;
}

/* PathNode.setNext(): appends a child and returns it. */
static int set_next(int parent, int child) {
    PGNode *p = &G->nodes[parent];
    if (p->nnext < 4) p->next[p->nnext++] = (short)child;
    else overflow = 1;
    return child;
}

/* PathNode.contains() / containsHelper(): first node under the head's FIRST
 * child that sits on tile (x,y). The Java version has no cycle guard; ours
 * has one so a map with a looping junction cannot hang the device. */
static int contains_helper(int cur, int x, int y, unsigned char *seen) {
    int i;
    PGNode *n;
    if (cur < 0 || seen[cur]) return -1;
    seen[cur] = 1;
    n = &G->nodes[cur];
    if (n->x == x && n->y == y) return cur;
    for (i = 0; i < n->nnext; i++) {
        int r = contains_helper(n->next[i], x, y, seen);
        if (r >= 0) return r;
    }
    return -1;
}

static int contains(int head, int x, int y) {
    static unsigned char seen[PG_MAXNODES];
    PGNode *h = &G->nodes[head];
    memset(seen, 0, (size_t)G->nnodes);
    return contains_helper(h->nnext > 0 ? h->next[0] : -1, x, y, seen);
}

static int find_path(int x, int y, int px, int py, int pnode);

/* One exit of a junction, as in the four near-identical blocks of the Java. */
static int junction_exit(int x, int y, int cx, int cy, int dir, int pnode) {
    int pn;
    traveled[cy][cx] = 1;
    pn = new_node(x, y, dir);
    if (find_path(cx, cy, x, y, pn) == PG_GOOD) { set_next(pnode, pn); return 1; }
    return 0;
}

static int find_path(int x, int y, int px, int py, int pnode) {
    int w = G->w, h = G->h;
    char c;
    if (overflow) return PG_FUNKY;
    if (x < 0 || x >= w || y < 0 || y >= h || G->tile[y][x] == '~') return PG_NOEND;
    c = G->tile[y][x];

    if (c == 'E') {
        set_next(pnode, new_node(x, y, PG_END));
        G->ends++;
        return PG_GOOD;
    }
    if (c == 'Y') {
        int z, code = PG_NOEND;
        for (z = 0; z < G->nheads; z++) {
            int found = contains(G->heads[z], x, y);
            if (found >= 0) { set_next(pnode, found); return PG_GOOD; }
        }
        if (x > 0 && G->tile[y][x - 1] != '~' && !traveled[y][x - 1] && x - 1 != px)
            if (junction_exit(x, y, x - 1, y, PG_WEST, pnode)) code = PG_GOOD;
        if (x < w - 1 && G->tile[y][x + 1] != '~' && !traveled[y][x + 1] && x + 1 != px)
            if (junction_exit(x, y, x + 1, y, PG_EAST, pnode)) code = PG_GOOD;
        if (y > 0 && G->tile[y - 1][x] != '~' && !traveled[y - 1][x] && y - 1 != py)
            if (junction_exit(x, y, x, y - 1, PG_NORTH, pnode)) code = PG_GOOD;
        if (y < h - 1 && G->tile[y + 1][x] != '~' && !traveled[y + 1][x] && y + 1 != py)
            if (junction_exit(x, y, x, y + 1, PG_SOUTH, pnode)) code = PG_GOOD;
        if (code == PG_NOEND && px >= 0 && px < w && py >= 0 && py < h) traveled[py][px] = 0;
        return code;
    }
    if (c == '=' || c == '|' || c == '#')
        return find_path(x + (x - px), y + (y - py), x, y, pnode);
    if (c == 'J') {
        if (px == x - 1) return find_path(x, y - 1, x, y, set_next(pnode, new_node(x, y, PG_NORTH)));
        if (py == y - 1) return find_path(x - 1, y, x, y, set_next(pnode, new_node(x, y, PG_WEST)));
        return find_path(x + (x - px), y + (y - py), x, y, pnode);
    }
    if (c == 'L') {
        if (px == x + 1) return find_path(x, y - 1, x, y, set_next(pnode, new_node(x, y, PG_NORTH)));
        if (py == y - 1) return find_path(x + 1, y, x, y, set_next(pnode, new_node(x, y, PG_EAST)));
        return find_path(x + (x - px), y + (y - py), x, y, pnode);
    }
    if (c == '7') {
        if (px == x - 1) return find_path(x, y + 1, x, y, set_next(pnode, new_node(x, y, PG_SOUTH)));
        if (py == y + 1) return find_path(x - 1, y, x, y, set_next(pnode, new_node(x, y, PG_WEST)));
        return find_path(x + (x - px), y + (y - py), x, y, pnode);
    }
    if (c == 'r') {
        if (px == x + 1) return find_path(x, y + 1, x, y, set_next(pnode, new_node(x, y, PG_SOUTH)));
        if (py == y + 1) return find_path(x + 1, y, x, y, set_next(pnode, new_node(x, y, PG_EAST)));
        return find_path(x + (x - px), y + (y - py), x, y, pnode);
    }
    return PG_NOEND;
}

/* A neighbour a portal can leave through: any tile that is not ground or a portal. */
static int open_tile(int x, int y) {
    return x >= 0 && x < G->w && y >= 0 && y < G->h && G->tile[y][x] != '~' && G->tile[y][x] != 'S';
}

int pg_load(PathGraph *g, const char *file) {
    FILE *f = fopen(file, "r");
    char line[4096];
    int x, y, code = PG_GOOD, i;
    int sx[PG_MAXDIM * PG_MAXDIM], sy[PG_MAXDIM * PG_MAXDIM], ns = 0;
    static const int dx[4] = {-1, 1, 0, 0}, dy[4] = {0, 0, -1, 1};
    static const int dirs[4] = {PG_WEST, PG_EAST, PG_NORTH, PG_SOUTH};

    G = g;
    memset(g, 0, sizeof *g);
    overflow = 0;
    if (!f) return PG_NOFILE;
    if (!fgets(line, sizeof line, f)) { fclose(f); return PG_BADDIM; }
    g->w = atoi(line);
    if (!fgets(line, sizeof line, f)) { fclose(f); return PG_BADDIM; }
    g->h = atoi(line);
    if (g->w < 1 || g->h < 1 || g->w > PG_MAXDIM || g->h > PG_MAXDIM) { fclose(f); return PG_BADDIM; }
    for (y = 0; y < g->h; y++) {
        char *tok;
        if (!fgets(line, sizeof line, f)) { fclose(f); return PG_BADDIM; }
        tok = strtok(line, " \t\r\n");
        for (x = 0; x < g->w; x++) {
            if (!tok) { fclose(f); return PG_FUNKY; }
            g->tile[y][x] = tok[0];
            if (tok[0] == 'S') { sx[ns] = x; sy[ns++] = y; }
            tok = strtok(NULL, " \t\r\n");
        }
    }
    fclose(f);
    if (ns == 0 || ns > PG_MAXHEADS) return PG_NOEND;

    for (i = 0; i < ns && code == PG_GOOD; i++) {
        int head = new_node(sx[i], sy[i], PG_WEST), good = 0, d;
        g->heads[g->nheads++] = head;
        for (d = 0; d < 4; d++) {
            int nx = sx[i] + dx[d], ny = sy[i] + dy[d];
            if (open_tile(nx, ny)) {
                int pn;
                memset(traveled, 0, sizeof traveled);
                pn = set_next(head, new_node(sx[i], sy[i], dirs[d]));
                code = find_path(nx, ny, sx[i], sy[i], pn);   /* Java: last exit's code wins */
                good = 1;
            }
        }
        if (!good) code = PG_NOEND;
    }
    if (overflow) code = PG_FUNKY;
    return code;
}

const char *pg_error(int code) {
    switch (code) {
    case PG_NOFILE: return "The map file cannot be loaded.";
    case PG_NOEND:  return "The map has discontinuities in the path.";
    case PG_BADDIM: return "The map has erroneous dimensions.";
    case PG_FUNKY:  return "Something funky happened loading this map.";
    }
    return "ok";
}

/* Same output shape as the Java harness (Dump.java): ids are first-visit
 * order, lines are printed after the children (post-order). */
static int dump_id[PG_MAXNODES];
static int dump_count;
static void dump_node(const PathGraph *g, int n, void (*out)(const char *)) {
    char line[160], kids[96] = "";
    int i, id;
    if (dump_id[n] >= 0) return;
    id = dump_id[n] = dump_count++;
    for (i = 0; i < g->nodes[n].nnext; i++) {
        char t[16];
        dump_node(g, g->nodes[n].next[i], out);
        snprintf(t, sizeof t, " %d", dump_id[g->nodes[n].next[i]]);
        strncat(kids, t, sizeof kids - strlen(kids) - 1);
    }
    snprintf(line, sizeof line, "  node %d (%d,%d) dir=%d ->%s", id, g->nodes[n].x, g->nodes[n].y, g->nodes[n].dir, kids);
    out(line);
}

void pg_dump(const PathGraph *g, void (*out)(const char *line)) {
    int i;
    for (i = 0; i < g->nnodes; i++) dump_id[i] = -1;
    dump_count = 0;
    for (i = 0; i < g->nheads; i++) { out(" head"); dump_node(g, g->heads[i], out); }
}
