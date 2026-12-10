/* jDefense path graph: a line-for-line C port of GameFrame.parseMap/findPath and
 * PathNode from the GPLv2 Java original (Aaron Fan), including its quirks, so
 * the same maps give the same routes and the same citizen count.
 *
 * Nodes sit on corners, junctions, portals and castles. An enemy walks from
 * node to node; a node with several children is a fork and the enemy picks one
 * at random (see PathNode.next() in the original). */
#ifndef JDEFENSE_PATHGRAPH_H
#define JDEFENSE_PATHGRAPH_H

#define PG_MAXDIM   64
#define PG_MAXNODES 4096
#define PG_MAXHEADS 32

enum { PG_NORTH = 0, PG_EAST = 1, PG_SOUTH = 2, PG_WEST = 3, PG_END = 4 };
enum { PG_GOOD = 0, PG_NOFILE = 1, PG_NOEND = 2, PG_BADDIM = 3, PG_FUNKY = 4 };

typedef struct {
    short x, y;              /* tile coordinates */
    signed char dir;         /* PG_* direction to leave this node in */
    unsigned char nnext;
    short next[4];           /* child node indices */
} PGNode;

typedef struct {
    int w, h;
    char tile[PG_MAXDIM][PG_MAXDIM];   /* tile[y][x] */
    PGNode nodes[PG_MAXNODES];
    int nnodes;
    int heads[PG_MAXHEADS];            /* root node per portal, in scan order */
    int nheads;
    int ends;                          /* Java's tEnds: drives the citizen count */
} PathGraph;

/* Parses the map text (Java .map format). Returns PG_GOOD or an error code. */
int pg_load(PathGraph *g, const char *path);
/* Same, from rows of tokens already read (used by tests). */
const char *pg_error(int code);
/* Debug dump in the same format as the Java reference harness. */
void pg_dump(const PathGraph *g, void (*out)(const char *line));

#endif
