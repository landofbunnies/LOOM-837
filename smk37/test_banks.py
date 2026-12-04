#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
# Copyright (C) 2026 landofbunnies (LOOM-837)
"""The sample banks that LOOM-8's slice scenarios load (tests/run_tests.sh makes them in build/gen/), made again in the
SMK-37's layout (132 KB, sampleio.use_smk37) in build/gen/smk37/. smk37/run_tests.sh points those scenarios here, so
the Slices page is tested on the SMK-37 build too. The samples are the same as tests/run_tests.sh's."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import sampleio as s  # noqa: E402

s.use_smk37()
out = sys.argv[1] if len(sys.argv) > 1 else "build/gen/smk37"
os.makedirs(out, exist_ok=True)

# "cut" (five uneven slices) and "plain" (none): customslice.xy, export_slices.xy, slicespage.xy, slicesedge.xy
x = [int(12000 * math.sin(i * (0.05 + 0.02 * (i // 2048)))) for i in range(16384)]
open(os.path.join(out, "cuts_bank.bin"), "wb").write(s.user_bank([
    ("cut", x, 53, None, 1, 22050, 0, [0, 8192, 24576, 32768, 49152]), ("plain", x, 53, None, 1, 22050)]))

# 32 samples (every user slot), the last with three slices of its own: trackcuts.xy
x = [int(9000 * math.sin(i * 0.2)) for i in range(1024)]
open(os.path.join(out, "cuts_full.bin"), "wb").write(s.user_bank(
    [("n%d" % k, x, 53, None, 1, 22050) for k in range(31)] + [("last", x, 53, None, 1, 22050, 0, [0, 20000, 40000])]))


# samples too short to slice, and a long one, eleven slices with a long name: slicesedge.xy and the layout sweep. It is 30 s
# here, not 60: a sample is in one of the bank's windows, and the SMK-37's largest holds about 35 s at 4000 Hz
def w(n):
    return [int(12000 * math.sin(i * 0.11) * (1 + (i >> 14 & 3)) / 4) for i in range(n)]


open(os.path.join(out, "cuts_sizes.bin"), "wb").write(s.user_bank([
    ("n100", w(100), 53, None, 1, 22050), ("n200", w(200), 53, None, 1, 22050), ("n300", w(300), 60, None, 1, 22050),
    ("sea sunrises", w(120000), 60, None, 4, 4000, 0, [k * 5900 + (k & 1) * 700 for k in range(11)])]))
print("SMK-37 test banks in", out)
