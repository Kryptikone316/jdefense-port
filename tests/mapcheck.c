/* Map validator: loads each .map through the Java-faithful path graph, then checks
 * what the original never did - no cycles (enemies must not circle forever), every
 * dead end is a castle, nothing hides under the portal/castle sprites - and prints
 * route lengths in tiles.  Usage: mapcheck file.map ... ; exit 1 if any problem. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../native/pathgraph.h"

static PathGraph g;
static int state[PG_MAXNODES], cyc, badleaf;
static int minlen[PG_MAXNODES], maxlen[PG_MAXNODES];

static void walk(int n) {
    int i;
    PGNode *p = &g.nodes[n];
    if (state[n] == 2) return;
    if (state[n] == 1) { cyc = 1; return; }
    state[n] = 1;
    if (p->nnext == 0) {
        if (p->dir != PG_END) badleaf = 1;
        minlen[n] = maxlen[n] = 0;
    } else {
        minlen[n] = 1 << 30; maxlen[n] = 0;
        for (i = 0; i < p->nnext; i++) {
            PGNode *c = &g.nodes[p->next[i]];
            int d = abs(c->x - p->x) + abs(c->y - p->y);
            walk(p->next[i]);
            if (cyc) return;
            if (minlen[p->next[i]] + d < minlen[n]) minlen[n] = minlen[p->next[i]] + d;
            if (maxlen[p->next[i]] + d > maxlen[n]) maxlen[n] = maxlen[p->next[i]] + d;
        }
    }
    state[n] = 2;
}

int main(int argc, char **argv) {
    int a, bad = 0;
    for (a = 1; a < argc; a++) {
        int code = pg_load(&g, argv[a]), i, x, y, warn = 0;
        printf("%-34s ", argv[a]);
        if (code != PG_GOOD) { printf("INVALID: %s\n", pg_error(code)); bad = 1; continue; }
        memset(state, 0, sizeof state); cyc = badleaf = 0;
        for (i = 0; i < g.nheads; i++) walk(g.heads[i]);
        printf("%dx%d portals=%d ends=%d", g.w, g.h, g.nheads, g.ends);
        for (i = 0; i < g.nheads; i++) printf("  route%d=%d..%d", i, minlen[g.heads[i]], maxlen[g.heads[i]]);
        for (y = 0; y < g.h; y++) for (x = 0; x < g.w; x++) {
            char c = g.tile[y][x];
            if ((c == 'S' || c == 'E') && y > 0 && g.tile[y - 1][x] != '~') { printf("  WARN sprite of %c at %d,%d covers path above", c, x, y); warn = 1; }
        }
        if (cyc) { printf("  PROBLEM: cycle"); bad = 1; }
        if (badleaf) { printf("  PROBLEM: dead end that is not a castle"); bad = 1; }
        if (!cyc && !badleaf && !warn) printf("  ok");
        printf("\n");
    }
    return bad;
}
