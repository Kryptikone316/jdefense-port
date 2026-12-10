#!/bin/bash
# Regression checks, run under QEMU (needs build/jdefense from build_mips.sh).
cd "$(dirname "$0")"
fail=0
check() {  # name, expected-substring, args...
    local name=$1 want=$2; shift 2
    local out; out=$(./q.sh --headless --seed 5 "$@")
    if grep -q -- "$want" <<<"$out"; then echo "PASS  $name"; else echo "FAIL  $name (wanted: $want)"; echo "$out" | tail -5; fail=1; fi
}
# build tower 4 (L1 wraps 1->4, cost 50), buy speed/range/power (10 each), sell (50% of 80 = 40): 200-50-30+40=160
check "build/upgrade/sell" "RESULT screen=1 wave=1 money=160 citizens=20 towers=0" \
    --start --frames 80 --script "2:L1 6:A 10:A 14:A 18:DOWN 22:A 26:DOWN 30:A 34:DOWN 38:A 42:A"
check "no money, no build" "RESULT screen=1 wave=1 money=0 citizens=20 towers=4" \
    --start --frames 120 --script "2:L1 6:A 10:RIGHT 14:A 18:RIGHT 22:A 26:RIGHT 30:A 34:RIGHT 38:A 42:RIGHT 46:A"
check "build on path refused" "towers=0" --start --frames 40 --script "2:UP 6:A"
check "exit chord" "normal exit screen=1" --start --frames 200 --script "10:SELECT+START"
check "title: map choice starts Crossroads (2 portals, 3 castles)" "map=Crossroads portals=2 money=200 citizens=30" \
    --frames 60 --script "4:DOWN 8:RIGHT 12:RIGHT 16:A"
check "pause send wave" "wave=1 enemies=16" --start --frames 80 --script "4:START 8:DOWN 12:A"
check "X sends wave, citizens 10*ends (Splits=2 ends)" "map=SplitsAndManyEnds portals=2 money=200 citizens=20" \
    --start --map SplitsAndManyEnds --frames 5
check "graph default" "ends=2 heads=2" --graph
check "graph LargeMap" "ends=1 heads=1" --map LargeMap --graph
# high scores: 11 maps x best 5 = 55. One press arms, two presses reset; reset-all needs two presses of Y
check "scores: single X press changes nothing" "best_sum=55" --set-best 5 --frames 60 --script "4:DOWN 8:DOWN 12:DOWN 16:DOWN 20:A 24:X"
check "scores: X twice resets one map" "best_sum=50" --set-best 5 --frames 60 --script "4:DOWN 8:DOWN 12:DOWN 16:DOWN 20:A 24:X 28:X"
check "scores: moving away cancels the reset" "best_sum=55" --set-best 5 --frames 60 --script "4:DOWN 8:DOWN 12:DOWN 16:DOWN 20:A 24:X 28:DOWN 32:X"
check "scores: Y twice resets everything" "best_sum=0" --set-best 5 --frames 60 --script "4:DOWN 8:DOWN 12:DOWN 16:DOWN 20:A 24:Y 28:Y"
check "scores: B returns to title" "RESULT screen=0" --set-best 5 --frames 60 --script "4:DOWN 8:DOWN 12:DOWN 16:DOWN 20:A 24:B"
# every shipped map: valid under the Java algorithm, acyclic, dead ends are castles
gcc -std=c99 -Wall -o /tmp/mapcheck mapcheck.c ../native/pathgraph.c && /tmp/mapcheck ${JD_DIR:-../build/jdefense}/maps/*/*.map | tee /tmp/mapcheck.out | sed 's/^/      /'
if grep -q -E "PROBLEM|INVALID" /tmp/mapcheck.out; then echo "FAIL  maps"; fail=1; else echo "PASS  maps"; fi
[ $fail = 0 ] && echo "ALL PASS"
exit $fail
