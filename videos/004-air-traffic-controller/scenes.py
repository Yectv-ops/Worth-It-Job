"""Video 004 – Is being an air traffic controller worth it? (Worth It Job, 2026-12-04, slot A 12:00 ET)
Style: OPEN-LOOP hook (A/B test): "$148K median, often a 2-year degree. So why can't most people get this job?" ->
answer revealed in the next beat. New iso control tower prop (blinking beacon, radar bar), hourglass "catch" card,
4-step gate list ticked on the words, scarcity number with dot field, 24-hour dial for shifts, red "56" retirement
sign, reusable VERDICT STAMP (sk.verdict, ONLY IF). Palette noir -> noir_r -> noir_o. ElevenLabs voice (Sarah).
Numbers (BLS OOH, Air Traffic Controllers, page dated 27 Aug 2026, May 2025 wages; 2025-35 projections):
  median $148,080/yr ($71.19/h); typical entry education associate's degree; FAA Academy (Oklahoma City); on-the-job
  training "more than 12 months"; must apply before the FAA's age cutoff; ~2,100 openings/yr; 24,000 jobs; +2%;
  FAA requires retirement at 56; 24-hour towers, nights/weekends/holidays.
Spoken key numbers (max 3): $148K, 2,100 openings, 56.
Run (from repo root): PYTHONPATH=pipeline python3 videos/004-air-traffic-controller/scenes.py preview | full [i,j]"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../pipeline"))
from sk import core
core.set_theme("noir")
from sk.core import *
from sk import fin as F
from sk.vid import Timing, badge, src_tag, punch
from sk.verdict import Verdict
from PIL import Image, ImageDraw, ImageFilter
VD = os.path.dirname(os.path.abspath(__file__))
T = Timing(VD); TOTAL = T.total
A1, A2, NEG = core.YEL, core.GOLD, core.RED
S = lambda sid: T.seg(sid)[0]
def wt(needle, sid, nth=0):
    try: return T.word(needle, sid, nth)
    except KeyError: return S(sid) + 0.5
T_SO = wt("So", "hook")

# ---------------- 0 hook: finished number on frame 0 ----------------
def scene_hook(t, k, st):
    if "n" not in st:
        st["lab"] = pill("MEDIAN PAY · USA", PXB(40), bg=(255, 255, 255, 40), fg=WHITE)
        st["n"] = text_img("$148,080", ANTON(210), fill=A1, stroke=12)
        st["yr"] = text_img("A YEAR", ANTON(80), fill=WHITE, stroke=8)
        st["deg"] = pill("OFTEN JUST A 2-YEAR DEGREE", ANTON(64), bg=A2 + (250,), fg=INK, padx=30, pady=10)
    im = F.bg_grid(t, "noir", glow_xy=(540, 1000))
    paste_c(im, F.iso_tower(t, scale=0.62), 540, 1130)
    paste_c(im, st["lab"], 540, 300)
    paste_c(im, st["n"], 540, 450, scale=1 + 0.03 * math.sin(t * 3))
    paste_c(im, st["yr"], 540, 590)
    paste_c(im, st["deg"], 540, 710, rot=-2)
    im.alpha_composite(VIG)
    return im

# ---------------- 1 why? (open loop) ----------------
def scene_why(t, k, st):
    t0 = T_SO
    if "q" not in st:
        st["q"] = text_img("?", ANTON(520), fill=A1, stroke=14)
        st["s"] = pill("$148K · 2-YEAR DEGREE", PXB(40), bg=(255, 255, 255, 40), fg=WHITE)
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, F.iso_tower(t, scale=0.5), 360, 980)
    paste_c(im, st["q"], 760, 760, scale=1 + 0.05 * math.sin((t - t0) * 6), rot=-8)
    paste_c(im, st["s"], 540, 330)
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.1)

# ---------------- 2 who + catch 1 (age cutoff) ----------------
def hourglass(p, size=300):
    S2 = 2; im = Image.new("RGBA", (size * S2, int(size * 1.4) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w, h = size * S2, int(size * 1.4) * S2
    d.rounded_rectangle([0, 0, w, 40 * S2], 14 * S2, fill=A2); d.rounded_rectangle([0, h - 40 * S2, w, h], 14 * S2, fill=A2)
    top = [(30 * S2, 40 * S2), (w - 30 * S2, 40 * S2), (w / 2 + 14 * S2, h / 2), (w / 2 - 14 * S2, h / 2)]
    bot = [(w / 2 - 14 * S2, h / 2), (w / 2 + 14 * S2, h / 2), (w - 30 * S2, h - 40 * S2), (30 * S2, h - 40 * S2)]
    d.polygon(top, fill=(255, 255, 255, 40), outline=WHITE, width=5 * S2)
    d.polygon(bot, fill=(255, 255, 255, 40), outline=WHITE, width=5 * S2)
    q = clamp(p)
    yt = 40 * S2 + (h / 2 - 40 * S2) * (0.25 + 0.7 * q)   # sand level falls in the top bulb
    hw = lambda y: (w / 2 - 30 * S2) * (h / 2 - y) / (h / 2 - 40 * S2) + 14 * S2
    d.polygon([(w / 2 - hw(yt), yt), (w / 2 + hw(yt), yt), (w / 2 + 14 * S2, h / 2), (w / 2 - 14 * S2, h / 2)], fill=A1)
    yb = h - 40 * S2 - (h / 2 - 40 * S2) * (0.2 + 0.6 * q)          # sand pile grows in the bottom bulb
    inset = (h - 40 * S2 - yb) * (w / 2 - 44 * S2) / (h / 2 - 40 * S2)
    d.polygon([(30 * S2, h - 40 * S2), (w - 30 * S2, h - 40 * S2), (w - 30 * S2 - inset, yb), (30 * S2 + inset, yb)], fill=A1)
    d.line([(w / 2, h / 2), (w / 2, h - 40 * S2)], fill=A1, width=4 * S2)
    return im.resize((size, int(size * 1.4)), Image.LANCZOS)

def scene_who(t, k, st):
    t0 = S("who")
    if "ti" not in st:
        st["ti"] = big_title(["AIR TRAFFIC", "CONTROLLER"], 120, WHITE, 10)
        st["c1"] = pill("CATCH #1", ANTON(70), bg=NEG + (250,), fg=WHITE, padx=30, pady=8)
        st["c2"] = pill("APPLY BEFORE THE FAA AGE CUTOFF", PXB(42), bg=(0, 0, 0, 170), fg=WHITE, padx=26, pady=12)
        st["src"] = src_tag("Source: BLS Occupational Outlook Handbook (2025)")
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 400)
    tc = wt("Catch", "who")
    paste_c(im, hourglass((t - t0) / 5.0), 540, 860, scale=0.9 + 0.1 * ease_out_back((t - t0) / 0.25))
    if t > tc - 0.1: paste_c(im, st["c1"], 300, 680, scale=ease_out_back((t - tc + 0.1) / 0.25, 2.2), rot=-6)
    ta = wt("apply", "who")
    if t > ta - 0.1: paste_c(im, st["c2"], 540, 1120, scale=ease_out_back((t - ta + 0.1) / 0.25))
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.12)

# ---------------- 3 the gate (4 steps) ----------------
STEPS = [("Medical exam", "medical"), ("Background check", "background"), ("FAA Academy, Oklahoma City", "Academy"),
         ("12+ months training on the job", "training")]
def steps_card(ticks):
    Wc, rh = 920, 128; im = Image.new("RGBA", (Wc, rh * len(STEPS)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (txt, _) in enumerate(STEPS):
        q = ticks[i]; y = i * rh
        on = q > 0
        d.rounded_rectangle([0, y, Wc - 1, y + rh - 20], 30, fill=(255, 255, 255, 235 if on else 70))
        d.rounded_rectangle([22, y + 16, 98, y + 92], 18, fill=A1 if on else (0, 0, 0, 0), outline=INK if on else WHITE, width=6)
        if on:
            s = ease_out_back(clamp(q), 2)
            pts = [(40, y + 56), (56, y + 72), (82, y + 36)]
            pts = [(60 + (x - 60) * s, y + 54 + (yy - y - 54) * s) for x, yy in pts]
            d.line(pts, fill=INK, width=10, joint="curve")
        f = PXB(46)
        while f.getlength(txt) > Wc - 150 and f.size > 28: f = PXB(f.size - 2)
        d.text((124, y + 54), txt, font=f, fill=INK if on else WHITE, anchor="lm")
    return im

def scene_gate(t, k, st):
    t0 = S("gate")
    if "ti" not in st:
        st["ti"] = big_title(["THEN PASS ALL 4"], 104, WHITE, 10)
    im = F.bg_grid(t, "noir", glow_xy=(540, 860))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 340)
    ticks = [(t - wt(w, "gate")) / 0.25 for _, w in STEPS]
    paste_c(im, steps_card(ticks), 540, 760)
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.12)

# ---------------- 4 scarcity: 2,100 openings a year ----------------
def scene_spots(t, k, st):
    t0 = S("spots")
    if "lab" not in st:
        st["lab"] = pill("OPENINGS A YEAR · WHOLE USA", PXB(42), bg=(255, 255, 255, 40), fg=WHITE)
        st["src"] = src_tag("BLS projection, avg per year 2025–35")
        st["mini"] = F.iso_tower(0, scale=0.17, beacon=False)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 700))
    badge(im, t, t0)
    if "num" not in st: st["num"] = text_img("≈2,100", ANTON(260), fill=A1, stroke=12)
    paste_c(im, st["num"], 540, 470, scale=0.9 + 0.1 * ease_out_back((t - t0 + 0.12) / 0.25, 2))
    paste_c(im, st["lab"], 540, 650)
    for i in range(12):   # a thin line of towers = scarce
        x = 120 + (i % 6) * 168; y = 900 + (i // 6) * 230
        paste_c(im, st["mini"], x, y, alpha=0.25)
    paste_c(im, st["mini"], 120, 900, scale=1.0 + 0.08 * math.sin(t * 6))
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.12)

# ---------------- 5 life: 24/7 shifts ----------------
def scene_life(t, k, st):
    t0 = S("life")
    if "n" not in st:
        st["ti"] = big_title(["24/7 TOWERS"], 120, WHITE, 10)
        st["pills"] = [(w, pill(lbl, ANTON(66), bg=c + (250,), fg=fg, padx=28, pady=8))
                       for w, lbl, c, fg in (("Nights", "NIGHTS", (40, 50, 120), WHITE), ("weekends", "WEEKENDS", A2, INK),
                                             ("holidays", "HOLIDAYS", NEG, WHITE))]
        st["n"] = 1
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 340)
    paste_c(im, F.clock_24(t - t0, size=520, hl=(18, 24) if t > wt("Nights", "life") else None), 540, 760)
    for i, (w, p_) in enumerate(st["pills"]):
        tw = wt(w, "life")
        if t > tw - 0.1:
            paste_c(im, p_, [270, 810, 540][i], [1080, 1080, 1190][i], scale=ease_out_back((t - tw + 0.1) / 0.25, 2), rot=[-4, 4, -2][i])
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.12)

# ---------------- 6 retire at 56 ----------------
def age_sign(size=520):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=WHITE); d.ellipse([34, 34, size - 35, size - 35], fill=NEG)
    d.ellipse([58, 58, size - 59, size - 59], fill=WHITE)
    d.text((size / 2, size / 2 + 6), "56", font=ANTON(300), fill=INK, anchor="mm")
    return im

def scene_retire(t, k, st):
    t0 = S("retire")
    if "s" not in st:
        st["s"] = age_sign()
        st["l"] = pill("MANDATORY RETIREMENT AGE", ANTON(66), bg=NEG + (250,), fg=WHITE, padx=30, pady=10)
        st["src"] = src_tag("FAA rule, via BLS")
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 760))
    badge(im, t, t0)
    paste_c(im, st["s"], 540, 650, scale=0.92 + 0.08 * ease_out_back((t - t0) / 0.25, 2), rot=-4)
    paste_c(im, st["l"], 540, 1020)
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.3) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.12)

# ---------------- 7 verdict (reusable stamp) ----------------
V = Verdict("only_if", "you start young + stay calm")
def scene_verdict(t, k, st):
    t0 = S("verdict")
    if "ti" not in st:
        st["ti"] = big_title(["WORTH IT?"], 150, WHITE, 12)
    im = F.bg_grid(t, "noir", glow_xy=(540, 760))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 380)
    paste_c(im, F.iso_tower(t, scale=0.35).filter(ImageFilter.GaussianBlur(3)), 900, 1480, alpha=0.5)
    im = V.draw(im, t, T_LAND, t_pop=t0 + 0.05)
    im.alpha_composite(VIG)
    return punch(im, t, t0 - 0.12)
T_LAND = wt("Only", "verdict")

# ---------------- 8 outro ----------------
def scene_out(t, k, st):
    t0 = S("out")
    if "card" not in st:
        st["card"] = F.end_card_wij(["BLS Occupational Outlook Handbook", "BLS wage data, May 2025",
                                     "FAA retirement rule (via BLS)"])
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    paste_c(im, F.iso_tower(t, scale=0.5).filter(ImageFilter.GaussianBlur(6)), 540, 1320, alpha=0.4)
    paste_c(im, st["card"], 540, 760, scale=0.9 + 0.1 * ease_out_back((t - t0) / 0.25))
    return punch(im, t, t0 - 0.12)

FNS = [(0.0, scene_hook), (T_SO - 0.1, scene_why), (S("who") - 0.12, scene_who), (S("gate") - 0.12, scene_gate),
       (S("spots") - 0.12, scene_spots), (S("life") - 0.12, scene_life), (S("retire") - 0.12, scene_retire),
       (S("verdict") - 0.12, scene_verdict), (S("out") - 0.12, scene_out)]
for _, _f in FNS: _f.cheap_skip = True
SCENES = [(round(FNS[i][0], 2), round(FNS[i + 1][0] if i + 1 < len(FNS) else TOTAL, 2), FNS[i][1]) for i in range(len(FNS))]

def captions():
    cap = Captions(f"{VD}/words.json", TOTAL, size=80, max_cps=19, one_line=True)
    cap.cy_override = {(0, SCENES[1][0]): 1500, (SCENES[7][0], SCENES[8][0]): 1180, (SCENES[8][0], TOTAL): 1400,
                       (SCENES[2][0], SCENES[3][0]): 1330, (SCENES[3][0], SCENES[4][0]): 1400}
    return cap

def sfx():
    ev = [(a, "whoosh_soft") for a, _, _ in SCENES[1:]]
    ev += [(wt("Catch", "who") - 0.1, "error_buzz"), (wt("2,100", "spots") - 0.35, "tick_number"),
           (wt("medical", "gate") - 0.05, "tick_number"), (wt("Academy", "gate") - 0.05, "tick_number"),
           (wt("56", "retire") - 0.4, "error_buzz")]
    return ev + V.sfx(T_LAND, S("verdict") + 0.05)

if __name__ == "__main__":
    cap = captions()
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "preview":
        pv = {i: [round(a + 0.01, 2), round(a + 0.2, 2), round(b - 0.3, 2)] for i, (a, b, _) in enumerate(SCENES)}
        pv[0] = [0.0, round(SCENES[0][1] - 0.3, 2)]
        pv[7] = [round(SCENES[7][0] + 0.01, 2), round(T_LAND + 0.05, 2), round(SCENES[7][1] - 0.3, 2)]
        render(SCENES, cap, VD, preview=pv)
    else:
        render(SCENES, cap, VD, which=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
        from sk.audio import assemble
        assemble(VD, len(SCENES), TOTAL, seed=31, sfx=sfx(), bed=1)
