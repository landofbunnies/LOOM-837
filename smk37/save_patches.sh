#!/bin/sh
# Write the SMK-37 port's changes to the submodules (base/ = fm1-base, base/bsp/ = felucca-bsp) into patch files:
# the submodules stay at upstream's commits, and these patches carry the port (smk37-port.yaml, delivery).
#   smk37/save_patches.sh        after changing base/ or base/bsp/; then commit smk37/patches/
set -eu
cd "$(dirname "$0")/.."
mkdir -p smk37/patches
git -C base/bsp add -N . && git -C base/bsp diff --binary > smk37/patches/felucca-bsp.patch
git -C base add -N . && git -C base diff --binary --ignore-submodules=all > smk37/patches/fm1-base.patch
wc -l smk37/patches/*.patch
