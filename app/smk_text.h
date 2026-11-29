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

/* seeds (smk37-port.yaml): a code as four digits, a random player's codes as the page shows them */
static uint8_t smk_vol_show;                       /* the header's message is K1's volume bar (pages.c) */
static uint16_t smk_vol;                           /* its value, plat_master's 0..4096 */
static uint16_t smk_band_code = 0xFFFFu;           /* the band's seed (RANDOMIZE PRESETS, a new project): unknown */
static char *smk_code4(char *o, uint32_t c)        /* "0420" */
{
    o[0] = (char)('0' + c / 1000u % 10u), o[1] = (char)('0' + c / 100u % 10u);
    o[2] = (char)('0' + c / 10u % 10u), o[3] = (char)('0' + c % 10u), o[4] = 0;
    return o + 4;
}
static char *smk_seed_txt(char *o, int trk)        /* "4207", or "4207/0815" when pitch and rhythm went apart */
{
    const seq_trk_t *tr = &seq.t[trk < NTRK ? trk : 0];
    char *e = smk_code4(o, tr->st_code_pit);
    if (tr->st_code_rh != tr->st_code_pit) {
        *e++ = '/';
        e = smk_code4(e, tr->st_code_rh);
    }
    return e;
}
static uint32_t smk_band_seed(uint32_t code) { return code * 2654435761u + 0x9E3779B9u; }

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
