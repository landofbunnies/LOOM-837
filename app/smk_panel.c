/* SPDX-License-Identifier: MPL-2.0
 * Copyright (C) 2026 landofbunnies (LOOM-837) */
/* The M-Vave SMK-37's panel in LOOM-8 (BOARD_SMK37; part of ui.c, at its end). smk37-port.yaml has the decisions.
 *  - The 16 pads are the FM-1's 16 white keys: every job a white key has (a step, a scene, a save slot, a throw's
 *    key, a note where the page plays one) is a pad's, pad 1-8 the top row, 9-16 the bottom (reading order).
 *  - The keybed always plays: where the FM-1's white key would be a tile, the SMK's plays the track's note instead
 *    (straight to the engine from the tick, with its velocity; recorded as any played note). Where it would play,
 *    or write a step (step record, chord mode, SEQ held), it goes the FM-1's way. The black keys keep their FM-1
 *    jobs (tracks on Mix, the kit's keys, bars, scene mutes).
 *  - The outer ten keys (C3-E3, G#5-C6): more notes; on a kit, its sounds in the kit's order (kick, snare, hat, open,
 *    clap on C3..E3; the next five on G#5..C6).
 *  - The faders: FADER BANK picks A T1-T4 levels, B T5-T8 levels, C the four tracks' sends to FX I, D to FX II (the
 *    four of the last level bank); a fader acts once it moves (soft takeover), also after a bank change.
 *  - The wheels: pitch bends the track on the screen by its own bend range (Play page); mod raises its LFO amount
 *    to the top, live (the saved amount comes back at rest).
 *  - < and >: K2's step through the pages and lists (never the tempo). KNOB BANK: the page's next page and back
 *    (lit while there). FADER BANK lit when not on A. */

#define SMK_WHITE 0x05AD5AD5u                     /* the white keys' bits (WHITE_K) */
static volatile uint32_t smk_tile;                /* (main loop -> tick) white keys whose job is a tile now: the pads' */
static volatile uint16_t smk_free[NKEYS];         /* (main loop -> tick) a keybed white key's note there, packed */
static volatile uint16_t smk_free_on[NKEYS];      /* (tick) what it played */
static volatile uint16_t smk_out[SMK_NOUTER], smk_out_on[SMK_NOUTER];   /* the outer keys: route, played */
static volatile uint32_t smk_kb_norm;             /* (tick) keybed white keys down that went the FM-1's way */
static int8_t smk_sel;                            /* < > presses, for K2 */
static uint8_t smk_fbank, smk_fhalf, smk_flive, smk_fseen[4], smk_fready;
static uint8_t smk_kbank, smk_kbank_from, smk_kbank_to, smk_mod_trk = 0xFF, smk_mod_was, smk_bend_trk = 0xFF;
static int16_t smk_bend_was;

static int smk_white_of(int k) { return ordinal(WHITE_K, 16, k); }
static int smk_vel(int k)                         /* a key's velocity: its pad's, else the keybed's */
{
    int w = smk_white_of(k);
    int v = w >= 0 && (plat_pads() >> w & 1u) ? plat_pad_vel(w) : plat_key_vel(k + 5);
    return v > 0 ? v : 100;
}

/* ---- the tick (app_tick): the keys as LOOM-8 sees them, and the keybed's own notes */
static uint32_t smk_tick_keys(void)
{
    static uint32_t kwas, owas;
    uint32_t kb = plat_keys(), o = plat_keys_outer(), pads = plat_pads(), ch = kb ^ kwas, oc = o ^ owas, now = 0;
    kwas = kb;
    owas = o;
    for (int k = 0; ch; k++, ch >>= 1) {
        uint16_t r;
        if (!(ch & 1u) || !(SMK_WHITE >> k & 1u))
            continue;
        if (kb >> k & 1u) {
            if (smk_tile >> k & 1u) {             /* the white key's job is the pads': the keybed plays */
                r = smk_free[k];
                smk_free_on[k] = r;
                if (r)
                    engine_key((r - 1u) >> 8, (r - 1u) & 0xFFu, 1, plat_key_vel(k + 5));
            } else
                smk_kb_norm |= 1u << k;
        } else {
            if ((r = smk_free_on[k]) != 0)
                engine_key((r - 1u) >> 8, (r - 1u) & 0xFFu, 0, 0);
            smk_free_on[k] = 0;
            smk_kb_norm &= ~(1u << k);
        }
    }
    for (int i = 0; oc; i++, oc >>= 1) {
        uint16_t r;
        if (!(oc & 1u))
            continue;
        if (o >> i & 1u) {
            r = smk_out[i];
            smk_out_on[i] = r;
            if (r)
                engine_key((r - 1u) >> 8, (r - 1u) & 0xFFu, 1, plat_key_vel(i < 5 ? i : i + 27));
        } else if ((r = smk_out_on[i]) != 0) {
            engine_key((r - 1u) >> 8, (r - 1u) & 0xFFu, 0, 0);
            smk_out_on[i] = 0;
        }
    }
    for (int p = 0; p < 16; p++)
        if (pads >> p & 1u)
            now |= 1u << WHITE_K[p];
    return now | (kb & ~SMK_WHITE) | (kb & smk_kb_norm);
}

/* ---- the main loop's prediction (tk_predict): which white keys are tiles, what the keybed plays there */
static int smk_white_tile(int k)                  /* the FM-1's white key k is a tile here (key_down's order) */
{
    int trk = sel_trk(), w = smk_white_of(k), p = ui.page;
    const int writes = (ui.btn >> B_SEQ & 1u) || ui.rec_armed || seq.rec || seq.rec_wait || ui.chordmode;
    if (w < 0 || lst.open)
        return 0;
    if (ui.ask || (ui.btn >> B_SAVE & 1u))
        return 1;                                 /* (a question's keys, a save slot: the pads') */
    if (p == P_GLFO && w < NDRUM + 1)
        return 1;
    if (p == P_ARRANGE || p == P_SONG || p == P_MOD || p == P_WEAVE || trk == AUX_WEAVE)
        return 1;
    if (steps_page(p) && is_seqt(trk) && !writes)
        return 1;
    if (p == P_MIX && mix_kit_hold() >= 0)
        return 1;
    if (p < P_MASTER && kit_edit_steps())
        return 1;
    if (trk == AUX_BRAIN && (p == P_PLAY || p == P_SUB))
        return 1;
    return 0;
}
static int smk_plays(int note_k, int drum_sound, int *tr, int *nt)   /* the track on the screen's note, if it plays */
{
    int trk = sel_trk();
    if (ui.ask || (ui.btn >> B_SAVE & 1u) || home_held())
        return 0;
    if (trk == AUX_BRAIN || trk == AUX_WEAVE || trk == AUX_PUNCH)
        return 0;
    if (is_aux(trk))
        trk = inst_trk();
    if (trk < 0 || trk >= NTRK)
        return 0;
    if (is_drum(trk)) {
        if (drum_sound <= 0)
            return 0;
        *nt = drum_sound;
    } else {
        int n = KEY_BASE + note_k + ui.oct * 12;
        if (n < 0 || n > 127)
            return 0;
        *nt = n;
    }
    *tr = trk;
    return 1;
}
static void smk_predict(void)
{
    uint32_t tile = 0;
    int t, n;
    for (int k = 0; k < NKEYS; k++) {
        if (!(SMK_WHITE >> k & 1u))
            continue;
        if (smk_white_tile(k))
            tile |= 1u << k;
        smk_free[k] = smk_plays(k, key_sound(k), &t, &n) ? TK_PACK(t, n) : 0;
    }
    smk_tile = tile;
    for (int i = 0; i < SMK_NOUTER; i++)          /* C3..E3 below F3, G#5..C6 above G5; a kit's sounds in order */
        smk_out[i] = smk_plays(i < 5 ? i - 5 : i + 22, i < DL_NSOUND ? i + 1 : 0, &t, &n) ? TK_PACK(t, n) : 0;
}

/* ---- the holds. On ARP's first three pages (a track with the random player) a tap of KNOB BANK steps the seeds' hold:
 * both, notes, rhythm, off (lit while one is held). On SEQ's Steps and Bar, it holds the dice (the track's chance,
 * random tricks, jumps, ratchets and jitter: each loop rolls the same) or frees them. KNOB BANK held, < and > step back
 * and on through the seeds (or dice) played (the last SMK_NH, newest first), each held as it comes */
#define SMK_NH 16
static uint8_t smk_fb_dn, smk_fb_used;
static void smk_kbank_turn(void);
static void smk_fbank_turn(void);
static uint16_t smk_hp[NTRK][SMK_NH], smk_hr[NTRK][SMK_NH], smk_hd[NTRK][SMK_NH];
static uint8_t smk_hn[NTRK], smk_hpos[NTRK], smk_dn[NTRK], smk_dpos[NTRK], smk_kb_dn, smk_kb_walk;
static void smk_hist_reset(void)
{
    for (int t = 0; t < NTRK; t++)
        smk_hn[t] = smk_hpos[t] = smk_dn[t] = smk_dpos[t] = 0;
}
static int smk_seed_here(void)
{
    int t = sel_trk();
    return t < NTRK && !is_drum(t) && pl_type(t) == PL_RAND && ui.page >= P_PLAYERS && ui.page <= P_PLAYERS3;
}
static int smk_dice_here(void)
{
    int t = sel_trk();
    return t < NTRK && (ui.page == P_STEPS || ui.page == P_BAR);
}
static int smk_seed_mask(int t) { return (int)((seq.seed_lock >> t & 1u) | (seq.seed_lock >> (t + 8) & 1u) << 1); }
static void smk_hist_poll(void)                   /* each frame: a new seed pair, a new dice code to the front */
{
    for (int t = 0; t < NTRK; t++) {
        uint16_t p = seq.t[t].st_code_pit, r = seq.t[t].st_code_rh, d = seq.dice_code[t];
        if (!smk_hpos[t] && !is_drum(t) && pl_type(t) == PL_RAND &&
            !(smk_hn[t] && smk_hp[t][0] == p && smk_hr[t][0] == r)) {
            for (int i = SMK_NH - 1; i > 0; i--)
                smk_hp[t][i] = smk_hp[t][i - 1], smk_hr[t][i] = smk_hr[t][i - 1];
            smk_hp[t][0] = p, smk_hr[t][0] = r;
            if (smk_hn[t] < SMK_NH)
                smk_hn[t]++;
        }
        if (!smk_dpos[t] && seq.playing && !(smk_dn[t] && smk_hd[t][0] == d)) {
            for (int i = SMK_NH - 1; i > 0; i--)
                smk_hd[t][i] = smk_hd[t][i - 1];
            smk_hd[t][0] = d;
            if (smk_dn[t] < SMK_NH)
                smk_dn[t]++;
        }
    }
}
static char *smk_pair_txt(char *o, uint16_t p, uint16_t r)
{
    char *e = smk_code4(o, p);
    if (r != p) {
        *e++ = '/';
        e = smk_code4(e, r);
    }
    return e;
}
static void smk_seed_walk(int d)                  /* d 1: an older seed (or dice), -1 a newer */
{
    int t = sel_trk(), dice = smk_dice_here(), i = (dice ? smk_dpos[t] : smk_hpos[t]) + d;
    char m[24], *e;
    smk_kb_walk = 1;
    if (i < 0 || i >= (dice ? smk_dn[t] : smk_hn[t])) {
        say(dice ? "DICE" : "SEED", i < 0 ? "the newest" : "the oldest kept");
        return;
    }
    if (dice) {
        smk_dpos[t] = (uint8_t)i;
        engine_seed_op(t, DICE_SET, smk_hd[t][i]);
        engine_seed_op(t, DICE_LOCK, 1);
        e = smk_code4(m, smk_hd[t][i]);
    } else {
        smk_hpos[t] = (uint8_t)i;
        engine_seed_op(t, SEED_PIT, smk_hp[t][i]);
        engine_seed_op(t, SEED_RH, smk_hr[t][i]);
        engine_seed_op(t, SEED_LOCK, 3);
        e = smk_pair_txt(m, smk_hp[t][i], smk_hr[t][i]);
    }
    mark_dirty();
    if (i)
        s_cat(num_s((uint32_t)i, s_cat(e, ", ")), " back");
    else
        s_cat(e, ", newest");
    say(dice ? "DICE HELD" : "SEEDS HELD", m);
}
static void smk_seed_hold(void)                   /* KNOB BANK tapped: the next hold */
{
    static const uint8_t NEXT[4] = {3, 2, 0, 1};  /* (off -> both -> notes -> rhythm -> off) */
    static const char *const SAY[4] = {"off: they move on", "notes held", "rhythm held", "both held"};
    int t = sel_trk(), k;
    char m[24];
    if (smk_dice_here()) {
        k = !(seq.dice_lock >> t & 1u);
        engine_seed_op(t, DICE_LOCK, k);
        if (!k)
            smk_dpos[t] = 0;
        if (k) {
            s_cat(smk_code4(m, seq.dice_code[t]), ": every loop");
            say("DICE HELD", m);
        } else
            say("DICE FREE", "a new roll each loop");
    } else {
        k = NEXT[smk_seed_mask(t)];
        engine_seed_op(t, SEED_LOCK, k);
        if (!k)
            smk_hpos[t] = 0;
        say("SEED HOLD", SAY[k]);
    }
    mark_dirty();
}
/* BT held, let go: Setup's list at its MIDI (Bluetooth MIDI first, then USB and MIDI) */
static void smk_midi_open(void)
{
    ui.ask = 0;
    ui.page = P_SETUP;
    ui.touched = -1;
    list_open();
    if (!lst.open)
        return;
    for (int r = 0; r < lst.n; r++)
        if (lst.row[r].id == A_BT_MIDI && lst.row[r].kind == LK_PICK) {
            lst.sel = (uint8_t)r;
            list_scroll(1);
            break;
        }
}
static void smk_button_up(int b)
{
    if (b == B_KNOBBANK && smk_kb_dn) {
        smk_kb_dn = 0;
        if (!smk_kb_walk) {
            if (smk_seed_here() || smk_dice_here())
                smk_seed_hold();
            else
                smk_kbank_turn();
        }
    }
    if (b == B_FADERBANK && smk_fb_dn) {
        smk_fb_dn = 0;
        if (!smk_fb_used)
            smk_fbank_turn();
    }
}

/* ---- the buttons only the SMK-37 has (ui.c's input: never LOOM-8's own button code). KNOB BANK and FADER BANK act
 * when let go: KNOB BANK held and FADER BANK pressed is undo, FADER BANK held and KNOB BANK pressed redo (ui.c do_undo,
 * PATCH + SEQ REC / SEQ PLAY's) */
static void smk_kbank_turn(void)
{
    if (smk_kbank && ui.page == smk_kbank_to) {
        ui.page = smk_kbank_from;
        ui.touched = -1;
        smk_kbank = 0;
    } else {
        smk_kbank_from = ui.page;
        page_turn(1);
        smk_kbank_to = ui.page;
        smk_kbank = ui.page != smk_kbank_from;
        if (!smk_kbank)
            say("KNOB BANK", "one page here");
    }
}
static void smk_fbank_turn(void)
{
    static const char *const FB[4] = {"T1-T4 levels", "T5-T8 levels", "sends to FX I", "sends to FX II"};
    smk_fbank = (uint8_t)((smk_fbank + 1u) & 3u);
    if (smk_fbank < 2)
        smk_fhalf = smk_fbank;
    smk_flive = 0;                                /* (soft takeover again) */
    for (int f = 0; f < 4; f++)
        smk_fseen[f] = (uint8_t)plat_fader(f);
    say("FADERS", FB[smk_fbank]);
}
static void smk_button(int b)
{
    if ((b == B_FADERBANK && smk_kb_dn) || (b == B_KNOBBANK && smk_fb_dn)) {   /* the two together: undo, redo */
        if (!ui.ask)
            do_undo(b == B_KNOBBANK);
        smk_kb_dn = smk_fb_dn = 1;
        smk_kb_walk = smk_fb_used = 1;            /* (neither acts when let go) */
    } else if ((b == B_PREV || b == B_NEXT) && smk_kb_dn && (smk_seed_here() || smk_dice_here())) {
        smk_seed_walk(b == B_PREV ? 1 : -1);
    } else if (b == B_KNOBBANK) {
        smk_kb_dn = 1;                            /* (its tap, on release: smk_button_up) */
        smk_kb_walk = 0;
    } else if (b == B_FADERBANK) {
        smk_fb_dn = 1;
        smk_fb_used = 0;
    } else if (b == B_PREV || b == B_NEXT) {
        smk_sel = (int8_t)(smk_sel + (b == B_NEXT ? 1 : -1));
    }
}
/* after the encoders: < and > as K2's steps (but never the tempo) */
static void smk_after_enc(int32_t *ev)
{
    if (!smk_sel)
        return;
    if (home_held())
        page_turn(smk_sel > 0 ? 1 : -1);
    else
        ev[EN_SELECT] += smk_sel;
    smk_sel = 0;
}

/* ---- faders and wheels, once a pass of the input */
static void smk_frame(void)
{
    static uint32_t vlast = 0xFFFFFFFFu;
    uint32_t vm = plat_master();
    int pw, mw, t = sel_trk();
    if (vlast != 0xFFFFFFFFu && (vm > vlast + 8u || vm + 8u < vlast)) {   /* K1 turned: the volume bar */
        char b[8];
        num_s(vm * 100u / 4096u, b);
        say("VOLUME", b);
        smk_vol = (uint16_t)vm;
        smk_vol_show = 1;
        vlast = vm;
    } else if (vlast == 0xFFFFFFFFu)
        vlast = vm;
    if (smk_kbank && ui.page != smk_kbank_to)
        smk_kbank = 0;                            /* (moved on: KNOB BANK's page left) */
    smk_hist_poll();
    if (!smk_fready) {
        smk_fready = 1;
        for (int f = 0; f < 4; f++)
            smk_fseen[f] = (uint8_t)plat_fader(f);
    }
    for (int f = 0; f < 4; f++) {
        int v = plat_fader(f), trk = (smk_fbank == 1 || (smk_fbank >= 2 && smk_fhalf)) ? 4 + f : f;
        int p = smk_fbank < 2 ? TP_LEVEL : smk_fbank == 2 ? TP_SEND1 : TP_SEND2;
        char a[24], b[8];
        if (!(smk_flive >> f & 1u)) {
            if (v - smk_fseen[f] < 3 && smk_fseen[f] - v < 3)
                continue;
            smk_flive |= (uint8_t)(1u << f);
        }
        if (v == smk_fseen[f])
            continue;
        smk_fseen[f] = (uint8_t)v;
        {
            const tp_info_t *in = tp_info_par(p, proj.trk[trk].par);
            int val = in->lo + v * (in->hi - in->lo) / 127;
            set_tp(trk, p, val);
            num_s((uint32_t)val, b);
        }
        s_cat(s_cat(a, TRACK_NAME[trk]), p == TP_LEVEL ? " level" : p == TP_SEND1 ? " to FX I" : " to FX II");
        say(a, b);
    }
    if (t < 0 || t >= NTRK)
        t = is_aux(t) ? inst_trk() : -1;
    pw = plat_wheel_pitch();
    mw = plat_wheel_mod();
    if (smk_bend_trk != 0xFF && (int)smk_bend_trk != t) {   /* another track on the screen: the last one let go */
        engine_wheel_bend(smk_bend_trk, 0);
        smk_bend_trk = 0xFF;
        smk_bend_was = 0;
    }
    if (t >= 0 && t < NTRK && !is_drum(t)) {
        int semi = tp_bend_semi(proj.trk[t].par[TP_BEND]), c = pw * (semi ? semi : 2) * 100 / 8192;
        if (mw)                                   /* the mod wheel: vibrato, up to +-50 cents, 5.5 Hz */
            c += (int)((float)mw * (50.0f / 127.0f) * fm_sinf((float)(plat_ms() % 182u) * (6.2831853f / 182.0f)));
        if (c != smk_bend_was) {
            engine_wheel_bend(t, c);
            smk_bend_was = (int16_t)c;
            smk_bend_trk = (uint8_t)(c ? t : 0xFF);
        }
    }
    if (smk_mod_trk != 0xFF && ((int)smk_mod_trk != t || !mw)) {   /* at rest, or another track: the saved amount */
        engine_set(smk_mod_trk, TP_LAMT, proj.trk[smk_mod_trk].par[TP_LAMT]);
        smk_mod_trk = 0xFF;
        smk_mod_was = 0;
    }
    if (mw && t >= 0 && t < NTRK && mw != smk_mod_was && proj.trk[t].par[TP_LTYPE] % NLT != LT_OFF) {
        const tp_info_t *in = tp_info_par(TP_LAMT, proj.trk[t].par);
        int base = proj.trk[t].par[TP_LAMT];
        engine_set(t, TP_LAMT, base + mw * (in->hi - base) / 127);
        smk_mod_trk = (uint8_t)t;
        smk_mod_was = (uint8_t)mw;
    }
}

/* ---- typing a seed (Players' SCALE list SEED; PATCH's BAND FROM SEED): K5..K8 its four digits, SCALE sets it, PATCH
 * leaves; mode 1 the random player's phrase (the track on the screen), 2 the band (T2-T8 new sounds, undo keeps the old) */
static uint8_t smk_seed_d[4], smk_seed_trk;
static void smk_seed_show(void)
{
    char a[24];
    s_cat(a, smk_seed_mode == 2 ? "BAND SEED " : smk_seed_mode == 1 ? "NOTES " : smk_seed_mode == 3 ? "RHYTHM " : "BOTH ");
    for (int i = 0; i < 4; i++) {
        char *e = a;
        while (*e)
            e++;
        e[0] = (char)('0' + smk_seed_d[i]), e[1] = i < 3 ? ' ' : 0, e[2] = 0;
    }
    say(a, "KNOBS digits, SEL sets, HOME back");
    ui.msg_until = plat_ms() + 60000u;
}
static void smk_seed_open(int mode)
{
    int t = sel_trk();
    uint32_t c = 0;
    if (mode != 2) {
        if (t >= NTRK || is_drum(t) || pl_type(t) != PL_RAND)
            return;
        smk_seed_trk = (uint8_t)t;
        c = mode == 3 ? seq.t[t].st_code_rh : seq.t[t].st_code_pit;
    } else
        c = smk_band_code < 10000u ? smk_band_code : 0u;
    for (int i = 3; i >= 0; i--, c /= 10u)
        smk_seed_d[i] = (uint8_t)(c % 10u);
    smk_seed_mode = (uint8_t)mode;
    for (int e = 0; e < NE; e++)
        (void)plat_enc(e);                       /* (turns before it: not digits) */
    smk_seed_show();
}
static void smk_seed_input(uint32_t pressed)
{
    int changed = 0;
    uint32_t code;
    char m[24];
    for (int e = 0; e < NE; e++) {
        int32_t d = plat_enc(e);
        if (!d || e < EN_K1)
            continue;
        smk_seed_d[e - EN_K1] = (uint8_t)((smk_seed_d[e - EN_K1] + (d % 10) + 10) % 10);
        changed = 1;
    }
    code = smk_seed_d[0] * 1000u + smk_seed_d[1] * 100u + smk_seed_d[2] * 10u + smk_seed_d[3];
    if (pressed & 1u << B_HOME) {
        smk_seed_mode = 0;
        say("SEED", "left as it was");
        return;
    }
    if (pressed & 1u << B_SEL) {
        if (smk_seed_mode != 2) {
            if (smk_seed_mode == 1) {
                engine_seed_op(smk_seed_trk, SEED_PIT, (int)code);
                engine_seed_op(smk_seed_trk, SEED_RESTART, 0);
            } else if (smk_seed_mode == 3)
                engine_seed_op(smk_seed_trk, SEED_RH, (int)code);
            else
                engine_seed(smk_seed_trk, (int)code);
            smk_hpos[smk_seed_trk] = 0;
            mark_dirty();                         /* (the project keeps it) */
            smk_code4(s_cat(m, smk_seed_mode == 1 ? "notes " : smk_seed_mode == 3 ? "rhythm " : "both "), code);
            say(TRACK_NAME[smk_seed_trk], m);
        } else {
            undo_sounds(1, NTRK - 1);
            smk_band_code = (uint16_t)code;
            project_random_sounds(smk_band_seed(code));
            for (int t = 1; t < NTRK; t++)
                engine_set_all(t);
            mark_dirty();
            smk_code4(s_cat(m, "band seed "), code);
            say("RANDOMIZED", m);
        }
        smk_seed_mode = 0;
        return;
    }
    if (changed)
        smk_seed_show();
}

/* ---- the lights: the pads in the track's colour (the white keys' lights), KNOB BANK and FADER BANK */
static uint32_t smk_rgb(uint16_t c, int num, int den)    /* RGB565 -> 0xRRGGBB, scaled */
{
    uint32_t r = ((c >> 11) & 31u) * 255u / 31u, g = ((c >> 5) & 63u) * 255u / 63u, b = (c & 31u) * 255u / 31u;
    return (r * (uint32_t)num / (uint32_t)den) << 16 | (g * (uint32_t)num / (uint32_t)den) << 8 |
           (b * (uint32_t)num / (uint32_t)den);
}
static uint32_t smk_lights(uint32_t keys, uint32_t dim_keys)    /* the pads set; the SMK's own buttons lit */
{
    uint16_t ink = trk_ink(sel_trk());
    for (int p = 0; p < 16; p++) {
        uint32_t bit = 1u << WHITE_K[p];
        plat_pad_rgb(p, keys & bit ? smk_rgb(ink, 2, 5) : dim_keys & bit ? smk_rgb(ink, 1, 16) : 0u);
    }
    return (smk_kbank || (smk_seed_here() && smk_seed_mask(sel_trk())) ||
            (smk_dice_here() && (seq.dice_lock >> sel_trk() & 1u)) ? 1u << B_KNOBBANK : 0u) |
           (smk_fbank ? 1u << B_FADERBANK : 0u);
}
