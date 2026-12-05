"""Video 006 – Is DoorDash worth it? (Worth It Job, 2026-12-05, slot B 18:00 ET; one video/day usage rule)
Style: STATED contrast hook (A/B control): "You think DoorDash pays $12.43 an hour. Count your car and the waiting,
and you keep about $5.40." New iso compact car with a plain red delivery bag (no logo); gross-vs-real versus bars;
active-hour definition + odometer; per-mile cost donut (24¢ a mile = a quarter of pay); 10x10 dot grid of online time
(59 on an order / 41 waiting); 3-step waterfall bars to the real $5.40; reusable VERDICT STAMP (ONLY IF) with Penny.
Palette noir -> noir_r -> noir_o. ElevenLabs voice (Sarah), tempo 1.04. Music bed 1 (005 used bed 2 / synth).
Numbers:
- Gridwise (2026 blog, 2025 data): average DoorDash driver $12.43 gross per active hour (time on an order); ~$0.92
  gross per mile driven during deliveries -> 12.43 / 0.92 = 13.5 miles per active hour.
- AAA Your Driving Costs 2025: fuel 13.00¢/mile + maintenance, repair & tires 11.04¢/mile = 24.04¢/mile (operating
  cost only; full ownership 77¢, IRS 2026 business rate 72.5¢).
- Gridwise 2026 Annual Gig Mobility Report via Food On Demand (Q4 2025, delivery): 58.69% of online time on active
  deliveries -> 41% waiting.
Arithmetic: 13.51 mi x $0.2404 = $3.25 per active hour (26% = "a quarter"); 12.43 - 3.25 = $9.18;
9.18 x 0.5869 = $5.39 per hour logged in ("about $5.40"), before taxes. Full-cost view (IRS 72.5¢): $1.55.
Spoken key numbers (max 3): $12.43, 24 cents a mile, $5.40.
Run (from repo root): PYTHONPATH=pipeline python3 videos/006-food-delivery/scenes.py preview | full [i,j]"""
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
GREY = (120, 120, 128)
S = lambda sid: T.seg(sid)[0]
def wt(needle, sid, nth=0):
    try: return T.word(needle, sid, nth)
    except KeyError: return S(sid) + 0.5
T_COUNT = wt("Count", "hook")

def price_tag(txt, sub, col, w=440, h=250, rot=0, fg=None):
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, w + 19, h + 19], 34, fill=col)
    d.ellipse([44, h // 2 + 6, 74, h // 2 + 36], fill=(20, 20, 20))
    d.text((w / 2 + 40, h / 2 - 10), txt, font=ANTON(130), fill=fg or INK, anchor="mm")
    d.text((w / 2 + 40, h - 10), sub, font=PXB(34), fill=fg or INK, anchor="mm")
    return im.rotate(rot, Image.BICUBIC, expand=True)

# ---------------- 0 hook: finished visual on frame 0 ----------------
def scene_hook(t, k, st):
    if "a" not in st:
        st["a"] = price_tag("$12.43", "PER HOUR, ON PAPER", A1, rot=6)
        st["x"] = Image.new("RGBA", st["a"].size, (0, 0, 0, 0))
        ImageDraw.Draw(st["x"]).line([(40, st["a"].height * 0.62), (st["a"].width - 40, st["a"].height * 0.38)],
                                     fill=NEG, width=16)
        st["b"] = price_tag("$5.40", "WHAT YOU KEEP", NEG, rot=-6, fg=WHITE)
        st["lab"] = pill("FOOD DELIVERY APP PAY · USA", PXB(36), bg=(255, 255, 255, 40), fg=WHITE)
        st["arr"] = text_img("→", ANTON(120), fill=WHITE, stroke=8)
    im = F.bg_grid(t, "noir", glow_xy=(540, 1000))
    paste_c(im, F.iso_car(t, scale=1.0), 540, 1080)
    paste_c(im, st["lab"], 540, 270)
    paste_c(im, st["a"], 290, 560, scale=0.9 + 0.03 * math.sin(t * 3))
    paste_c(im, st["x"], 290, 560, scale=0.9)
    paste_c(im, st["arr"], 545, 650, scale=0.8)
    paste_c(im, st["b"], 790, 700, scale=0.9)
    im.alpha_composite(VIG)
    return im

# ---------------- 1 gross vs real (versus bars) ----------------
def scene_vs(t, k, st):
    t0 = T_COUNT - 0.1
    if "src" not in st:
        st["src"] = src_tag("Gridwise 2025 data · AAA 2025 · our math")
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 760))
    badge(im, t, t0)
    p = 0.5 + 0.5 * clamp((t - t0) / 0.3)
    rows = [("PER ACTIVE HOUR (GROSS)", 12.43, "$12.43", A1), ("PER HOUR LOGGED IN, AFTER CAR + WAITING", 5.39, "$5.40", NEG)]
    paste_c(im, F.versus_bars(rows, p, 13.5, width=920, row_h=230), 540, 600)
    paste_c(im, F.iso_car(t, scale=0.55), 760, 1080)
    paste_c(im, st["src"], 540, 1560, alpha=clamp((t - t0 - 0.3) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 2 question ----------------
def scene_q(t, k, st):
    t0 = S("q") - 0.12
    if "ti" not in st:
        st["ti"] = big_title(["LET'S DO", "THE MATH"], 150, WHITE, 12)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 450, scale=0.95 + 0.05 * ease_out_back((t - t0) / 0.25))
    paste_c(im, F.iso_car(t, scale=0.9), 540, 930)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 3 active hour + driving ----------------
def scene_active(t, k, st):
    t0 = S("active") - 0.12
    if "h" not in st:
        st["h"] = pill("1 ACTIVE HOUR = TIME ON AN ORDER", ANTON(60), bg=(255, 255, 255, 235), fg=INK, padx=28, pady=8)
        st["tips"] = pill("TIPS INCLUDED", ANTON(64), bg=A1 + (250,), fg=INK, padx=26, pady=8)
        st["mi"] = text_img("≈13.5 MILES", ANTON(130), fill=A2, stroke=10)
        st["mi2"] = pill("DRIVEN PER ACTIVE HOUR", PXB(36), bg=(0, 0, 0, 170), fg=WHITE)
        st["src"] = src_tag("Gridwise: $12.43 and ~$0.92 per mile (2025) = 13.5 mi")
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["h"], 540, 340, scale=0.95 + 0.05 * ease_out_back((t - t0) / 0.25))
    tt = wt("tips", "active")
    if t > tt - 0.15: paste_c(im, st["tips"], 540, 470, scale=ease_out_back((t - tt + 0.15) / 0.25, 2), rot=-3)
    paste_c(im, F.iso_car(t, scale=0.8), 540, 820)
    td = wt("driving", "active")
    if t > td - 0.3:
        q = ease_out_back((t - td + 0.3) / 0.25, 2)
        paste_c(im, st["mi"], 540, 1110, scale=q); paste_c(im, st["mi2"], 540, 1220, alpha=clamp((t - td) / 0.2))
    paste_c(im, st["src"], 540, 1560, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 4 car costs: 24¢ a mile = a quarter of pay ----------------
def scene_car(t, k, st):
    t0 = S("car") - 0.12
    if "c" not in st:
        st["c"] = text_img("24¢", ANTON(170), fill=A1, stroke=10)
        st["up"] = text_img("A MILE", ANTON(56), fill=WHITE, stroke=6)
        st["q"] = pill("≈ ¼ OF YOUR PAY  (−$3.25/HR)", ANTON(60), bg=NEG + (250,), fg=WHITE, padx=26, pady=8)
        st["pills"] = [(w, pill(lbl, ANTON(56), bg=c + (250,), fg=INK, padx=24, pady=6))
                       for w, lbl, c in (("Gas", "GAS 13¢", A2), ("repairs", "REPAIRS", A1), ("tires", "+ TIRES 11¢", (230, 230, 235)))]
        st["src"] = src_tag("AAA Your Driving Costs 2025 (operating cost per mile)")
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 640))
    badge(im, t, t0)
    tq = wt("quarter", "car")
    share = 0.26 if t > tq - 0.3 else 0.0
    p = 0.6 + 0.4 * clamp((t - t0) / 0.3)
    paste_c(im, F.donut([(share, NEG), (1 - share, A1 + (90,))], p, size=520), 540, 600)
    paste_c(im, st["c"], 540, 620); paste_c(im, st["up"], 540, 500)
    for i, (w, p_) in enumerate(st["pills"]):
        tw = wt(w, "car")
        if t > tw - 0.1:
            paste_c(im, p_, [220, 520, 830][i], 950, scale=ease_out_back((t - tw + 0.1) / 0.25, 2), rot=[-4, 3, -3][i])
    if t > tq - 0.3: paste_c(im, st["q"], 540, 1090, scale=ease_out_back((t - tq + 0.3) / 0.25, 2))
    paste_c(im, st["src"], 540, 1560, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 5 waiting: 10x10 grid of online time ----------------
def scene_wait(t, k, st):
    t0 = S("wait") - 0.12
    if "a" not in st:
        st["a"] = pill("59  ON AN ORDER", ANTON(58), bg=A1 + (250,), fg=INK, padx=24, pady=6)
        st["b"] = pill("41  WAITING = $0", ANTON(58), bg=NEG + (250,), fg=WHITE, padx=24, pady=6)
        st["ti"] = pill("EVERY 100 MINUTES ONLINE", PXB(40), bg=(0, 0, 0, 170), fg=WHITE)
        st["src"] = src_tag("Gridwise 2026 Gig Mobility Report, Q4 2025 (delivery)")
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 700))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 320)
    p = 0.6 + 0.4 * clamp((t - t0) / 0.3)
    grid = F.dot_field(59, 100, p, cols=10, cell=62, on=A1, off=NEG + (200,))
    paste_c(im, grid, 540, 720)
    paste_c(im, st["a"], 300, 1100); paste_c(im, st["b"], 760, 1100)
    paste_c(im, st["src"], 540, 1560, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 6 the real number: waterfall ----------------
def scene_real(t, k, st):
    t0 = S("real") - 0.12
    if "n" not in st:
        st["n"] = text_img("$5.40", ANTON(230), fill=NEG, stroke=12)
        st["sub"] = pill("PER HOUR LOGGED IN", ANTON(60), bg=(255, 255, 255, 235), fg=INK, padx=28, pady=8)
        st["tax"] = pill("BEFORE TAXES", ANTON(64), bg=NEG + (250,), fg=WHITE, padx=26, pady=8)
    im = F.bg_grid(t, "noir", glow_xy=(540, 600))
    badge(im, t, t0)
    paste_c(im, st["n"], 540, 420, scale=0.92 + 0.08 * ease_out_back((t - t0) / 0.25))
    paste_c(im, st["sub"], 540, 590)
    rows = [("ACTIVE HOUR, GROSS", 12.43, "$12.43", A1), ("− CAR COSTS", 9.18, "$9.18", A2),
            ("− UNPAID WAITING", 5.39, "$5.40", NEG)]
    p = 0.34 + 0.66 * clamp((t - t0) / 1.2)
    paste_c(im, F.versus_bars(rows, p, 13.5, width=880, row_h=170), 540, 900, scale=0.9)
    tt = wt("taxes", "real")
    if t > tt - 0.4: paste_c(im, st["tax"], 760, 1200, scale=ease_out_back((t - tt + 0.4) / 0.25, 2), rot=-4)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 7 verdict ----------------
V = Verdict("only_if", "it's just extra cash")
def scene_verdict(t, k, st):
    t0 = S("verdict") - 0.12
    if "ti" not in st:
        st["ti"] = big_title(["WORTH IT?"], 150, WHITE, 12)
        st["car"] = pill("…IN A CAR THAT'S CHEAP TO RUN", ANTON(60), bg=(255, 255, 255, 235), fg=INK, padx=26, pady=8)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 760))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 380)
    paste_c(im, F.iso_car(t, scale=0.45, moving=False).filter(ImageFilter.GaussianBlur(3)), 860, 1470, alpha=0.5)
    tc = wt("car", "verdict")
    if t > tc - 0.5: paste_c(im, st["car"], 540, 1085, scale=ease_out_back((t - tc + 0.5) / 0.25, 2))
    im = V.draw(im, t, T_LAND, t_pop=S("verdict") + 0.05)
    im.alpha_composite(VIG)
    return punch(im, t, t0)
T_LAND = wt("Only", "verdict")

# ---------------- 8 outro ----------------
def scene_out(t, k, st):
    t0 = S("out") - 0.12
    if "card" not in st:
        st["card"] = F.end_card_wij(["Gridwise DoorDash pay data (2025)", "Gridwise Gig Mobility Report 2026",
                                     "AAA Your Driving Costs 2025"])
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 800))
    paste_c(im, F.iso_car(t, scale=0.6).filter(ImageFilter.GaussianBlur(6)), 540, 1330, alpha=0.4)
    paste_c(im, st["card"], 540, 760, scale=0.9 + 0.1 * ease_out_back((t - t0) / 0.25))
    return punch(im, t, t0)

FNS = [(0.0, scene_hook), (T_COUNT - 0.1, scene_vs), (S("q") - 0.12, scene_q), (S("active") - 0.12, scene_active),
       (S("car") - 0.12, scene_car), (S("wait") - 0.12, scene_wait), (S("real") - 0.12, scene_real),
       (S("verdict") - 0.12, scene_verdict), (S("out") - 0.12, scene_out)]
for _, _f in FNS: _f.cheap_skip = True
SCENES = [(round(FNS[i][0], 2), round(FNS[i + 1][0] if i + 1 < len(FNS) else TOTAL, 2), FNS[i][1]) for i in range(len(FNS))]

def captions():
    cap = Captions(f"{VD}/words.json", TOTAL, size=80, max_cps=19, one_line=True)
    cap.chunks[0]["s"] = min(cap.chunks[0]["s"], 0.08)   # first chunk was 21 cps; start it a hair earlier (after frame 0)
    cap.cy_override = {(0, SCENES[1][0]): 1500, (SCENES[1][0], SCENES[2][0]): 1400, (SCENES[2][0], SCENES[3][0]): 1330,
                       (SCENES[3][0], SCENES[4][0]): 1400, (SCENES[4][0], SCENES[5][0]): 1300,
                       (SCENES[5][0], SCENES[6][0]): 1300, (SCENES[6][0], SCENES[7][0]): 1400,
                       (SCENES[7][0], SCENES[8][0]): 1190, (SCENES[8][0], TOTAL): 1400}
    return cap

def sfx():
    ev = [(a, "whoosh_soft") for a, _, _ in SCENES[1:]]
    ev += [(SCENES[1][0] + 0.45, "error_buzz"), (wt("driving", "active") - 0.3, "tick_number"),
           (wt("quarter", "car") - 0.3, "cash_register"), (wt("nothing", "wait") + 0.4, "error_buzz"),
           (wt("taxes", "real") + 0.4, "tick_number")]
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
        assemble(VD, len(SCENES), TOTAL, seed=36, sfx=sfx(), bed=1)
