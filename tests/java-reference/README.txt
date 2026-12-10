Ground truth for the path graph. Dump.java reads the ORIGINAL Java GameFrame.parseMap through reflection and prints
the PathNode graph; expected-graphs.txt is its output for the three shipped maps. native/pathgraph.c must print the
identical text (tests/pgtest.c, or `jdefense.mipsel --map NAME --graph` for the summary line).

  cp Installer/jDefense-0.3-Beta-Source/*.java tests/java-reference/Dump.java <workdir>; cd <workdir>
  java -m jdk.compiler/com.sun.tools.javac.Main -nowarn -d out *.java
  java -cp out Dump default LargeMap SplitsAndManyEnds > java-graph.txt
  (cd Installer/jDefense-0.3-Beta-Source && gcc -std=c99 -o /tmp/pgtest ../../tests/pgtest.c ../../native/pathgraph.c && /tmp/pgtest default LargeMap SplitsAndManyEnds) | diff - expected-graphs.txt
