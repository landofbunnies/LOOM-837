/* SPDX-License-Identifier: MPL-2.0
 * Copyright (C) 2026 landofbunnies (LOOM-837) */
/* The M-Vave SMK-37's names on LOOM-8's screen (BOARD_SMK37; part of pages.c). Every control a hint, a help card,
 * a message or the screen reader names is the one printed on the SMK-37's panel, never the FM-1's:
 *   SEL -> SCALE, HOME -> PATCH, GLO -> GLOBE, SAVE -> BT, EDIT -> PARA, ENV -> CHORD, LFO -> NOTE REPEAT,
 *   PLAY -> SEQ PLAY, REC -> SEQ REC, OCT / OCT- / OCT+ -> OCTAVE / OCTAVE- / OCTAVE+,
 *   SELECT -> K2, ALGORITHM / ALGO -> K3, PRESETS / PRESET -> K4, KNOB 1..4 -> K5..K8, KNOBS -> K5-K8,
 *   WHITE (the hints' white keys: steps and tiles) -> PADS, "white key(s)" -> "pad(s)" (the pads do their jobs).
 * Whole upper-case words only, so a page's own name (the LFO page, the Play page) and a list's action (SAVE TO,
 * PLAY SONG) stay as they are: smk_txt is called on hints, help cards' text and messages' second lines, not titles. */
#pragma once

static const char *const BTN_LABEL[NB] = {"FX", "SCALE", "CHORD", "NOTE REPEAT", "PARA", "GLOBE", "PATCH", "BT", "ARP",
                                          "SEQ", "SEQ PLAY", "SEQ REC", "OCTAVE-", "OCTAVE+", "KNOB BANK",
                                          "FADER BANK", "<", ">"};

static const struct { const char *fm1, *smk; } SMK_WORD[] = {
    {"SELECT", "K2"}, {"ALGORITHM", "K3"}, {"ALGO", "K3"}, {"PRESETS", "K4"}, {"PRESET", "K4"}, {"KNOBS", "K5-K8"},
    {"SEL", "SCALE"}, {"HOME", "PATCH"}, {"GLO", "GLOBE"}, {"SAVE", "BT"}, {"EDIT", "PARA"}, {"ENV", "CHORD"},
    {"LFO", "NOTE REPEAT"}, {"PLAY", "SEQ PLAY"}, {"REC", "SEQ REC"}, {"OCT-", "OCTAVE-"}, {"OCT+", "OCTAVE+"},
    {"OCT", "OCTAVE"}, {"WHITE", "PADS"},
};
static int smk_al(char c) { return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9'); }
static int smk_at(const char *s, const char *w)        /* w at s, as a whole word (its end not a letter / digit) */
{
    uint32_t i = 0;
    while (w[i] && s[i] == w[i])
        i++;
    return !w[i] && !smk_al(s[i]) && !(w[i - 1] != '-' && w[i - 1] != '+' && (s[i] == '-' || s[i] == '+') &&
                                       w[0] == 'O' && w[1] == 'C');   /* ("OCT" never eats "OCT-"'s sign) */
}
/* s with the SMK-37's names into o (n bytes, cut to fit), returned */
static const char *smk_txt(char *o, uint32_t n, const char *s)
{
    static const char *const KN[4] = {"K5", "K6", "K7", "K8"};
    uint32_t j = 0, knob = 0;                       /* knob: after "KNOB 1", "and 3" / "3" are knobs too */
    if (!s)
        return s;
    for (uint32_t i = 0; s[i] && j + 1u < n;) {
        const char *rep = 0;
        uint32_t len = 0;
        if (!i || !smk_al(s[i - 1])) {
            if (knob && s[i] >= '1' && s[i] <= '4' && !smk_al(s[i + 1])) {
                rep = KN[s[i] - '1'], len = 1;
            } else if (knob && smk_al(s[i]) && !smk_at(s + i, "and") && !smk_at(s + i, "or")) {
                knob = 0;
            }
            if (rep) {
            } else if (s[i] == 'K' && s[i + 1] == 'N' && s[i + 2] == 'O' && s[i + 3] == 'B' &&
                s[i + 4] == ' ' && s[i + 5] >= '1' && s[i + 5] <= '4' && !smk_al(s[i + 6])) {
                rep = KN[s[i + 5] - '1'], len = 6, knob = 1;
            } else if (s[i] == 'w' && (smk_at(s + i, "white keys") || smk_at(s + i, "white key"))) {
                int pl = s[i + 9] == 's';
                rep = pl ? "pads" : "pad", len = pl ? 10u : 9u;
            } else if (s[i] == 'P' && smk_at(s + i, "PLAY") && s[i + 4] == ' ' && smk_at(s + i + 5, "SONG")) {
                rep = "PLAY SONG", len = 9;                 /* (a list's action: its own name) */
            } else {
                for (uint32_t w = 0; w < sizeof SMK_WORD / sizeof SMK_WORD[0]; w++)
                    if (s[i] == SMK_WORD[w].fm1[0] && smk_at(s + i, SMK_WORD[w].fm1)) {
                        rep = SMK_WORD[w].smk;
                        for (len = 0; SMK_WORD[w].fm1[len]; len++)
                            ;
                        break;
                    }
            }
        }
        if (rep) {
            for (uint32_t k = 0; rep[k] && j + 1u < n; k++)
                o[j++] = rep[k];
            i += len;
        } else {
            o[j++] = s[i++];
        }
    }
    o[j] = 0;
    return o;
}
