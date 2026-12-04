"""Video 005 – Is buying a laundromat worth it? (Worth It Job, 2026-12-04, slot B 18:00 ET)
Style: STATED contrast hook (A/B test control): "Sold as passive income. But you'd pay $287K to buy yourself a $77K
job." New iso front-load washer prop (tumbling load), price tag vs paycheck versus bars, utilities donut (up to 25¢ of
every $1), coin stack "your pay, not profit", 0-5 year payback bar, OUT OF ORDER washer, reusable VERDICT STAMP
(ONLY IF). Palette noir_o -> noir -> noir_r. ElevenLabs voice (Sarah).
Numbers: BizBuySell laundromat valuation benchmarks (sold businesses 2021-2025, 2025 row): median sale price
$287,000, median owner earnings (SDE: before debt payments, includes the owner's own pay) $77,104, median revenue
$215,500. Clarify Capital (Oct 2026): utilities ~20-25% of revenue; "not truly passive"; new build $700K-$1M.
NerdWallet/Fit Small Business: new build $200K-$500K+; "semi-passive" (Fit).
Arithmetic: 287,000 / 77,104 = 3.72 years ("almost four years"); 77,104 / 215,500 = 36% of sales.
Spoken key numbers (max 3): $287K, $77K, almost 4 years.
Run (from repo root): PYTHONPATH=pipeline python3 videos/005-laundromat/scenes.py preview | full [i,j]"""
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
T_BUT = wt("But", "hook")

def price_tag(txt, sub, col, w=420, h=250, rot=0):
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, w + 19, h + 19], 34, fill=col)
    d.ellipse([44, h // 2 + 6, 74, h // 2 + 36], fill=(20, 20, 20))
    d.text((w / 2 + 40, h / 2 - 10), txt, font=ANTON(130), fill=INK, anchor="mm")
    d.text((w / 2 + 40, h - 10), sub, font=PXB(34), fill=INK, anchor="mm")
    return im.rotate(rot, Image.BICUBIC, expand=True)

# ---------------- 0 hook: finished visual on frame 0 ----------------
def scene_hook(t, k, st):
    if "a" not in st:
        st["a"] = price_tag("$287K", "TO BUY", A1, rot=6)
        st["b"] = price_tag("$77K", "A YEAR, FOR YOU", A2, rot=-6)
        st["h"] = text_img("PASSIVE INCOME?", ANTON(118), fill=WHITE, stroke=10)
        st["x"] = Image.new("RGBA", (st["h"].width, st["h"].height), (0, 0, 0, 0))
        ImageDraw.Draw(st["x"]).line([(10, st["h"].height * 0.62), (st["h"].width - 10, st["h"].height * 0.42)],
                                     fill=NEG, width=18)
        st["lab"] = pill("MEDIAN LAUNDROMAT SALE · USA", PXB(36), bg=(255, 255, 255, 40), fg=WHITE)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 1000))
    paste_c(im, F.iso_washer(t, scale=0.82), 540, 1080)
    paste_c(im, st["lab"], 540, 270)
    paste_c(im, st["h"], 540, 400)
    paste_c(im, st["x"], 540, 400)
    paste_c(im, st["a"], 285, 670, scale=1 + 0.03 * math.sin(t * 3))
    paste_c(im, st["b"], 795, 690)
    im.alpha_composite(VIG)
    return im

# ---------------- 1 price vs pay (versus bars) ----------------
def scene_vs(t, k, st):
    t0 = T_BUT - 0.1
    if "src" not in st:
        st["src"] = src_tag("BizBuySell, laundromats sold in 2025 (medians)")
    im = F.bg_grid(t, "noir", glow_xy=(540, 760))
    badge(im, t, t0)
    p = 0.5 + 0.5 * clamp((t - t0) / 0.3)
    rows = [("YOU PAY (MEDIAN PRICE)", 287000, "$287K", A1), ("IT PAYS YOU (PER YEAR)", 77104, "$77K", A2)]
    paste_c(im, F.versus_bars(rows, p, 300000, width=920, row_h=230), 540, 620)
    paste_c(im, F.iso_washer(t, scale=0.45), 800, 1100)
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.3) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 2 question: a row of washers ----------------
def scene_q(t, k, st):
    t0 = S("q") - 0.12
    if "ti" not in st:
        st["ti"] = big_title(["WHERE DOES", "THE MONEY GO?"], 112, WHITE, 10)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 420, scale=0.95 + 0.05 * ease_out_back((t - t0) / 0.25))
    for i in range(3):
        paste_c(im, F.iso_washer(t + i * 0.3, scale=0.42), 220 + i * 320, 860 + (i % 2) * 40)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 3 utilities donut ----------------
def scene_bills(t, k, st):
    t0 = S("bills") - 0.12
    if "c" not in st:
        st["c"] = text_img("25¢", ANTON(150), fill=NEG, stroke=10)
        st["c2"] = pill("OF EVERY $1 · WATER · GAS · POWER", PXB(36), bg=NEG + (240,), fg=WHITE)
        st["pills"] = [(w, pill(lbl, ANTON(60), bg=c + (250,), fg=INK, padx=26, pady=6))
                       for w, lbl, c in (("rent", "RENT", A2), ("repairs", "REPAIRS", A1), ("supplies", "SUPPLIES", (230, 230, 235)))]
        st["src"] = src_tag("Utilities ≈ 20–25% of revenue · Clarify Capital, 2026")
        st["up"] = text_img("UP TO", ANTON(60), fill=WHITE, stroke=6)
    im = F.bg_grid(t, "noir", glow_xy=(540, 700))
    badge(im, t, t0)
    tq = wt("quarter", "bills")
    p = 0.35 + 0.65 * clamp((t - t0) / 0.3)
    paste_c(im, F.donut([(0.25, NEG), (0.75, (70, 70, 76))], p, size=560), 540, 640)
    paste_c(im, st["up"], 540, 575); paste_c(im, st["c"], 540, 680)
    paste_c(im, st["c2"], 540, 980, alpha=clamp((t - tq + 0.2) / 0.2))
    for i, (w, p_) in enumerate(st["pills"]):
        tw = wt(w, "bills")
        if t > tw - 0.1:
            paste_c(im, p_, [250, 540, 830][i], 1110, scale=ease_out_back((t - tw + 0.1) / 0.25, 2), rot=[-4, 3, -3][i])
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 4 your pay, not profit ----------------
def scene_pay(t, k, st):
    t0 = S("pay") - 0.12
    if "n" not in st:
        st["n"] = text_img("$77K", ANTON(220), fill=A2, stroke=12)
        st["eq"] = pill("= YOUR PAY, NOT PROFIT", ANTON(70), bg=(255, 255, 255, 235), fg=INK, padx=30, pady=8)
        st["loan"] = pill("BEFORE LOAN PAYMENTS", ANTON(66), bg=NEG + (250,), fg=WHITE, padx=30, pady=8)
        st["cs"] = F.coin_stack(7, d=200, col=A2)
        st["src"] = src_tag("Median owner earnings (SDE), BizBuySell 2025")
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 760))
    badge(im, t, t0)
    paste_c(im, st["cs"], 250, 640, scale=0.9 + 0.1 * ease_out_back((t - t0) / 0.25))
    paste_c(im, st["n"], 680, 560)
    tp = wt("pay", "pay")
    if t > tp - 0.15: paste_c(im, st["eq"], 540, 880, scale=ease_out_back((t - tp + 0.15) / 0.25, 2))
    tl = wt("loan", "pay")
    if t > tl - 0.2: paste_c(im, st["loan"], 540, 1010, scale=ease_out_back((t - tl + 0.2) / 0.25, 2), rot=-3)
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.4) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 5 payback ----------------
def year_bar(p, mark=3.72, years=5):
    im = Image.new("RGBA", (960, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, L, y = 50, 860, 150
    d.rounded_rectangle([x0, y - 34, x0 + L, y + 34], 34, fill=(255, 255, 255, 30))
    w = L * mark / years * ease_out(clamp(p))
    if w > 68: d.rounded_rectangle([x0, y - 34, x0 + w, y + 34], 34, fill=A1)
    for yr in range(years + 1):
        x = x0 + L * yr / years
        d.text((x, y + 52), f"{yr} YR", font=PXB(32), fill=(210, 210, 210), anchor="ma")
    return im

def scene_payback(t, k, st):
    t0 = S("payback") - 0.12
    if "ti" not in st:
        st["ti"] = big_title(["ALMOST", "4 YEARS"], 170, WHITE, 12)
        st["m"] = pill("$287K PRICE ÷ $77K A YEAR ≈ 3.7 YEARS", PXB(38), bg=(0, 0, 0, 170), fg=(235, 235, 235))
        st["n"] = pill("…JUST TO EARN BACK THE PRICE", ANTON(60), bg=A1 + (250,), fg=INK, padx=26, pady=8)
    im = F.bg_grid(t, "noir", glow_xy=(540, 700))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 450, scale=0.95 + 0.05 * ease_out_back((t - t0) / 0.25))
    paste_c(im, year_bar(0.4 + 0.6 * clamp((t - t0) / 1.6)), 540, 820)
    paste_c(im, st["m"], 540, 1000)
    tc = wt("cover", "payback")
    if t > tc - 0.3: paste_c(im, st["n"], 540, 1110, scale=ease_out_back((t - tc + 0.3) / 0.25, 2))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 6 not passive ----------------
def scene_work(t, k, st):
    t0 = S("work") - 0.12
    if "oo" not in st:
        st["oo"] = pill("OUT OF ORDER", ANTON(64), bg=NEG + (250,), fg=WHITE, padx=24, pady=6)
        st["cash"] = pill("CASH PICKUPS", ANTON(64), bg=A1 + (250,), fg=INK, padx=24, pady=6)
        st["semi"] = pill("SEMI-PASSIVE AT BEST", ANTON(76), bg=(255, 255, 255, 240), fg=INK, padx=30, pady=8)
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 800))
    badge(im, t, t0)
    wob = 4 * math.sin(t * 40) if (t * 2) % 1 < 0.4 else 0
    paste_c(im, F.iso_washer(t, scale=0.75, spin=False), 540 + wob, 760)
    blink = 1.0 if (t * 2.5) % 1 < 0.7 else 0.35
    paste_c(im, st["oo"], 540, 430, rot=-5, alpha=blink)
    tc = wt("cash", "work")
    if t > tc - 0.15: paste_c(im, st["cash"], 760, 1090, scale=ease_out_back((t - tc + 0.15) / 0.25, 2), rot=4)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 7 verdict ----------------
V = Verdict("only_if", "the bills back up the books")
def scene_verdict(t, k, st):
    t0 = S("verdict") - 0.12
    if "ti" not in st:
        st["ti"] = big_title(["WORTH IT?"], 150, WHITE, 12)
        st["job"] = pill("…AND YOU RUN IT LIKE A JOB", ANTON(62), bg=(255, 255, 255, 235), fg=INK, padx=26, pady=8)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 760))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 380)
    paste_c(im, F.iso_washer(t, scale=0.4).filter(ImageFilter.GaussianBlur(3)), 880, 1470, alpha=0.5)
    tj = wt("job", "verdict")
    if t > tj - 0.5: paste_c(im, st["job"], 540, 1085, scale=ease_out_back((t - tj + 0.5) / 0.25, 2))
    im = V.draw(im, t, T_LAND, t_pop=S("verdict") + 0.05)
    im.alpha_composite(VIG)
    return punch(im, t, t0)
T_LAND = wt("Only", "verdict")

# ---------------- 8 outro ----------------
def scene_out(t, k, st):
    t0 = S("out") - 0.12
    if "card" not in st:
        st["card"] = F.end_card_wij(["BizBuySell valuation data (2021–2025)", "Clarify Capital (Oct 2026)",
                                     "NerdWallet · Fit Small Business"])
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 800))
    paste_c(im, F.iso_washer(t, scale=0.55).filter(ImageFilter.GaussianBlur(6)), 540, 1330, alpha=0.4)
    paste_c(im, st["card"], 540, 760, scale=0.9 + 0.1 * ease_out_back((t - t0) / 0.25))
    return punch(im, t, t0)

FNS = [(0.0, scene_hook), (T_BUT - 0.1, scene_vs), (S("q") - 0.12, scene_q), (S("bills") - 0.12, scene_bills),
       (S("pay") - 0.12, scene_pay), (S("payback") - 0.12, scene_payback), (S("work") - 0.12, scene_work),
       (S("verdict") - 0.12, scene_verdict), (S("out") - 0.12, scene_out)]
for _, _f in FNS: _f.cheap_skip = True
SCENES = [(round(FNS[i][0], 2), round(FNS[i + 1][0] if i + 1 < len(FNS) else TOTAL, 2), FNS[i][1]) for i in range(len(FNS))]

def captions():
    cap = Captions(f"{VD}/words.json", TOTAL, size=80, max_cps=19, one_line=True)
    cap.cy_override = {(0, SCENES[1][0]): 1520, (SCENES[1][0], SCENES[2][0]): 1400, (SCENES[3][0], SCENES[4][0]): 1300,
                       (SCENES[4][0], SCENES[5][0]): 1250, (SCENES[5][0], SCENES[6][0]): 1300,
                       (SCENES[6][0], SCENES[7][0]): 1380, (SCENES[7][0], SCENES[8][0]): 1230,
                       (SCENES[8][0], TOTAL): 1400}
    return cap

def sfx():
    ev = [(a, "whoosh_soft") for a, _, _ in SCENES[1:]]
    ev += [(SCENES[1][0] + 0.45, "cash_register"), (wt("quarter", "bills") - 0.4, "tick_number"),
           (wt("profit", "pay") + 0.35, "error_buzz"), (wt("almost", "payback") + 0.9, "counter_ticks"),
           (wt("Broken", "work") + 0.6, "error_buzz")]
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
        assemble(VD, len(SCENES), TOTAL, seed=34, sfx=sfx(), bed=2)
