#!/bin/sh
# SPDX-License-Identifier: MPL-2.0
# LOOM-837's tests on the computer: the SMK-37 build of the simulator, running LOOM-8's own scenarios
# (tests/scenarios/*.xy) and then the SMK-37's (smk37/tests/*.xy).
#
# In the SMK-37 simulator, a script's white key goes to the pad in the same place (w0 is pad 1, w1 is pad 2, and so
# on), because the pads do every job of the FM-1's white keys. That lets LOOM-8's scenarios drive the SMK-37's code
# unchanged. The SMK-37's own commands are pad, padpress and padrelease (counting the pads from 1), kb and tapkb (the
# keybed's own keys), outer, fader, pitchwheel and modwheel, and "expect rgbN" reads pad N's colour
# (base/host/plat_host.c).
#
# A few of LOOM-8's scenarios check things that the SMK-37 does differently on purpose; KNOWN lists them with the
# reason, and they are skipped. Any other failure fails the run.
#   smk37/run_tests.sh
set -u
cd "$(dirname "$0")/.."
OUT=app/build-smk37-elite/scenarios
H=app/build-smk37-elite/host/loom-smk37-elite_host
FAIL=0
PASS=0
mkdir -p "$OUT"

# LOOM-8's scenarios that the SMK-37 fails on purpose, and why
KNOWN="
bluetooth  the SMK-37 says SCALE where the FM-1 says SEL
modtrack   the SMK-37 says K5 where the FM-1 says KNOB 1
projects   a new project's band comes from a seed on the SMK-37, so its random sounds differ
copypaste  the same: the new band's T3 has another cutoff
mixmute    the same: the new band's T2 is a decaying sound, so a held note fades
upload     the sample bank's layout is the FM-1's (200 KB); the SMK-37's is 132 KB and refuses it
wavetable  the same: its bank image is laid out for the FM-1
"
known() { printf '%s\n' "$KNOWN" | grep -q "^$1 "; }

echo "building the SMK-37 simulator"
if ! BOARD=smk37 MODEL=elite sh build.sh --host > "$OUT/build.log" 2>&1; then
    grep -E ' error|undefined' "$OUT/build.log" | head -20
    echo "TESTS FAILED (the SMK-37 simulator did not build)"
    exit 1
fi

run() {   # run NAME SCRIPT
    rm -rf "${OUT:?}/$1" && mkdir -p "$OUT/$1"
    if "$H" "$2" "$OUT/$1" > "$OUT/$1.log" 2>&1 < /dev/null; then
        PASS=$((PASS + 1))
    else
        echo "  FAIL $1 (see $OUT/$1.log)"
        grep -E '^ *FAIL|^line [0-9]+:' "$OUT/$1.log" | head -6 | sed 's/^/       /'
        FAIL=1
    fi
}

for s in tests/scenarios/*.xy; do
    n=$(basename "$s" .xy)
    if known "$n"; then
        continue
    fi
    run "loom8-$n" "$s"
done
for s in smk37/tests/*.xy; do
    run "smk37-$(basename "$s" .xy)" "$s"
done
# every page, engine and type through the layout audit, in normal and in large type (as tests/run_tests.sh does), so
# that text which the SMK-37's longer button names push over the edge is caught
PY="${PYTHON:-python3}"
mkdir -p build/gen
"$PY" tools/layout_sweep.py build/gen/smk_layout_sweep.xy
"$PY" -c "import sys; s = open(sys.argv[1]).read(); open(sys.argv[2], 'w').write(s.replace('wait 300\\n', 'wait 300\\nlarge 1\\n', 1))" \
    build/gen/smk_layout_sweep.xy build/gen/smk_layout_sweep_large.xy
run layout-sweep build/gen/smk_layout_sweep.xy
run layout-sweep-large build/gen/smk_layout_sweep_large.xy

echo "  $PASS scenarios passed; $(printf '%s\n' "$KNOWN" | grep -c .) of LOOM-8's skipped as known differences"
[ $FAIL -eq 0 ] && echo "all SMK-37 tests passed" || echo "TESTS FAILED"
exit $FAIL
