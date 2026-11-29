#!/bin/sh
# Apply the SMK-37 port's patches to fresh submodules (git submodule update --init --recursive first). Safe to run
# again: a patch already applied is left alone.
#   smk37/apply_patches.sh
set -eu
cd "$(dirname "$0")/.."
for p in fm1-base:base felucca-bsp:base/bsp; do
    name=${p%%:*} dir=${p#*:}
    f=smk37/patches/$name.patch
    [ -s "$f" ] || continue
    if git -C "$dir" apply --reverse --check "$PWD/$f" 2>/dev/null; then
        echo "$name: already applied"
    else
        git -C "$dir" apply "$PWD/$f" && echo "$name: applied"
    fi
done
