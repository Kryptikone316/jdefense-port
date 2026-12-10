/* Host test: dumps path graphs in the Java reference format. */
#include <stdio.h>
#include "../native/pathgraph.h"
static void out(const char *l){ puts(l); }
static PathGraph g;
int main(int argc,char **argv){
    int i;
    for(i=1;i<argc;i++){
        char path[256]; int code;
        snprintf(path,sizeof path,"maps/%s.map",argv[i]);
        code=pg_load(&g,path);
        printf("MAP %s code=%d ends=%d heads=%d\n",argv[i],code,g.ends,g.nheads);
        pg_dump(&g,out);
    }
    return 0;
}
