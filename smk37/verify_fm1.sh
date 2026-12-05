#!/bin/sh
# The SMK-37 port's FM-1 check: this tree's FM-1 build is byte-identical to upstream LOOM-8's at the commits the port
# started from. Both are built with the same fixed build ID (FM1B_BUILD_ID: fm1-base's build ID hashes every source
# file, so it differs by design), on the same day (the build embeds __DATE__). Run from Linux / WSL:
#   smk37/verify_fm1.sh [REFDIR]      (REFDIR: where the reference tree is kept, default ~/loom8-ref)
set -eu
HERE=$(cd "$(dirname "$0")/.." && pwd)
REF=${1:-$HOME/loom8-ref}
BASE_COMMIT=83245cf                       # fm1-loom main merged in (v0.24.1 and after; base 0a31f39, base/bsp 7a9d4da)
export FM1B_BUILD_ID=5A4B3737
if [ ! -d "$REF/.git" ]; then
    git clone -q -c core.autocrlf=false "$HERE" "$REF"
fi
git -C "$REF" fetch -q --no-recurse-submodules "$HERE" '+refs/*:refs/port/*'   # (this tree's commits, upstream's merged
                                          # ones among them; not its submodules: upstream's side branches name base
                                          # commits that only their authors have)
git -C "$REF/base" checkout -q -- . 2>/dev/null || true   # (the last run's build.py line, before the checkout)
git -C "$REF" -c advice.detachedHead=false checkout -q "$BASE_COMMIT"
git -C "$REF" submodule update -q --init --recursive
# the one line the reference needs to take FM1B_BUILD_ID (the same as this tree's base/tools/build.py)
if ! grep -q FM1B_BUILD_ID "$REF/base/tools/build.py"; then
    sed -i 's|^    h = hashlib.sha1((VERSION or "").encode())$|    if os.environ.get("FM1B_BUILD_ID"):\n        return int(os.environ["FM1B_BUILD_ID"], 16) \& 0xFFFFFFFF\n&|' \
        "$REF/base/tools/build.py"
fi
(cd "$REF" && sh build.sh > /tmp/verify-ref.log 2>&1) || { tail -5 /tmp/verify-ref.log; exit 1; }
(cd "$HERE" && sh build.sh > /tmp/verify-port.log 2>&1) || { tail -5 /tmp/verify-port.log; exit 1; }
rc=0
for f in loom.bin loom.fwsc loader/ota.bin loom-res.bin; do
    if cmp -s "$REF/app/build/$f" "$HERE/app/build/$f"; then
        echo "identical  $f"
    else
        echo "DIFFERENT  $f"; rc=1
    fi
done
exit $rc
