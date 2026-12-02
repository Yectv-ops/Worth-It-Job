"""Video 001 v2 – Is a food truck worth it? (REFERENCE IMPLEMENTATION for Worth It Job, 2026-12-02)
Owner feedback on v1 -> v2: deeper (monthly bills, where every $100 goes, payback years, real hourly pay), faster
(scene every 3-6 s, punch-zoom + flash cuts), new colours (theme "noir": black, electric yellow, orange), more natural
voice (Chatterbox via sk.tts_cb).
Pattern: each scene is fn(t, k, st) -> RGBA frame; motion graphics from sk.fin; stock only for exact matches.
Numbers: Toast (startup, Aug 2026), DoorDash (monthly bills, ingredients 28-35%, Sep 2026), U.S. Census Bureau 2022
Economic Census (avg sales via Toast), CNBC/IBISWorld 5% margin 2020-2025, Escoffier ($50K owner pay example, 30%
labor example), Homebase (solo 60-80 h/wk), BLS OOH restaurant cooks median $17.98/h (May 2025).
Arithmetic: 297,000 x 5% = 14,850; 75,000 / 14,850 = 5.1 y; 250,000 / 14,850 = 16.8 y; 50,000 / (70 x 52) = $13.74/h.
Run (from repo root): PYTHONPATH=pipeline python3 videos/001-food-truck/scenes.py preview | full [scene,scene]"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../pipeline"))
from sk import core
core.set_theme("noir")
from sk.core import *
from sk import fin as F
from PIL import Image, ImageDraw, ImageFilter
VD = os.path.dirname(os.path.abspath(__file__))
TOTAL = 48.8
CASH = f"{VD}/stock/coverr_coverr-calculating-expenses-with-cash-and-calculator.mp4"
A1, A2, NEG = core.YEL, core.GOLD, core.RED   # yellow, orange, red
GREY = (120, 120, 128)

def badge(im, t, t0):
    if not hasattr(badge, "b"): badge.b = F.est_badge()
    paste_c(im, badge.b, 540, 215, alpha=ease_out((t - t0) / 0.2))

def src_tag(txt):
    return pill(txt, PSB(28), bg=(0, 0, 0, 150), fg=(200, 200, 200), padx=22, pady=8)

def punch(im, t, t0):
    """Fast-cut feel: 0.25 s zoom-in settle + a 2-frame white flash at every scene start."""
    a = t - t0
    if a < 0.25:
        z = 1 + 0.07 * (1 - ease_out(a / 0.25))
        w, h = int(W / z), int(H / z)
        im = im.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.BILINEAR)
    if a < 0.07:
        im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, int(110 * (1 - a / 0.07)))))
    return im

# ---------------- 0 hook ----------------
def scene_hook(t, k, st):
    if "s" not in st:
        st["s"] = pill("SALES PER YEAR", PXB(40), bg=(255, 255, 255, 40), fg=WHITE)
        st["o"] = big_title(["OWNER EARNS", "LESS THAN A COOK?"], 104, WHITE, 10)
        st["coin"] = F.coin(110)
    im = F.bg_grid(t, "noir", glow_xy=(540, 1050))
    paste_c(im, F.iso_truck(t, scale=1.1), 540, 1110 + 6 * math.sin(t * 9), scale=ease_out_back(t / 0.3, 1.4))
    for i in range(10):
        ts = 0.3 + i * 0.1; x = 230 + (i % 5) * 150; y_end = 740 + (i // 5) * 40
        if t < ts: continue
        gone = clamp((t - 2.85 - i * 0.03) / 0.2)
        if gone < 1: paste_c(im, st["coin"], x, min(y_end, 300 + (t - ts) * 1800), scale=1 - gone, alpha=1 - gone)
    dim = 1 - 0.6 * clamp((t - 2.85) / 0.2)
    paste_c(im, st["s"], 540, 320, alpha=clamp((t - 0.1) / 0.2) * dim)
    paste_c(im, F.counter_img(297000, (t - 0.1) / 1.9, size=210), 540, 460 - 60 * clamp((t - 2.85) / 0.2),
            scale=ease_out_back((t - 0.1) / 0.25) * (1 - 0.3 * clamp((t - 2.85) / 0.2)), alpha=dim)
    if t > 2.85: paste_c(im, st["o"], 540, 660, scale=ease_out_back((t - 2.85) / 0.25, 2))
    im.alpha_composite(VIG)
    return im

# ---------------- 1 question ----------------
def scene_q(t, k, st):
    t0 = 4.68
    if "ti" not in st: st["ti"] = big_title(["IS A FOOD TRUCK", "WORTH IT?"], 150, WHITE, 12)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 600))
    paste_c(im, F.iso_truck(t, scale=0.9), -400 + 940 * ease_out((t - t0) / 1.2), 1030 + 5 * math.sin(t * 11))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 540, scale=ease_out_back((t - t0) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 2 startup ----------------
ROWS = [("Truck", 50000, 150000, "$50K – $150K"), ("Kitchen gear", 20000, 100000, "$20K – $100K"),
        ("Permits", 300, 3000, "$300 – $3K+")]
def scene_start(t, k, st):
    t0 = 7.82
    if "ti" not in st:
        st["ti"] = big_title(["TO START"], 120, WHITE, 10); st["src"] = src_tag("Source: Toast, 2026")
    im = F.bg_grid(t, "noir", glow_xy=(540, 700))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 330, scale=ease_out_back((t - t0) / 0.3))
    lo = 75 * ease_out((t - 8.55) / 0.6); hi = 250 * ease_out((t - 9.3) / 0.7)
    if t > 8.55:
        s = f"${lo:,.0f}K – " + (f"${hi:,.0f}K" if t > 9.3 else "?")
        paste_c(im, text_img(s, ANTON(130), fill=A1, stroke=10), 540, 500, scale=ease_out_back((t - 8.55) / 0.25))
    paste_c(im, F.range_bars(ROWS, 1, 150000, ps=[(t - x) / 0.5 for x in (10.6, 10.95, 11.35)], row_h=140), 540, 860)
    paste_c(im, st["src"], 540, 1130, alpha=clamp((t - 10.6) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 3 monthly bills (receipt) ----------------
BILLS = [("Fuel & propane", "$500–1.5K"), ("Insurance", "$200–400"), ("Commissary & parking", "$400–1.2K")]
def scene_bills(t, k, st):
    t0 = 11.96
    if "src" not in st: st["src"] = src_tag("Source: DoorDash for Merchants, 2026")
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 800))
    badge(im, t, t0)
    r = F.receipt(BILLS, [(t - x) / 0.3 for x in (13.2, 13.7, 14.4)], ("PER MONTH", "$1.1K – $3.1K"), (t - 15.4) / 0.3)
    paste_c(im, r, 540, 760, rot=-2 + 1.0 * math.sin(t * 1.3), scale=ease_out_back((t - t0) / 0.3, 1.3))
    if t > 16.7:
        paste_c(im, pill("+ FOOD & STAFF", ANTON(64), bg=NEG + (245,), fg=WHITE, padx=30, pady=8), 540, 1180,
                scale=ease_out_back((t - 16.7) / 0.25))
    paste_c(im, st["src"], 540, 1490, alpha=clamp((t - 13.2) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 4 every $100 (split + profit) ----------------
GROUPS = [(30, A2), (30, NEG), (35, GREY), (5, A1)]
LEG = [("FOOD", "≈ $30", A2, 20.9), ("LABOR", "≈ $30", NEG, 22.3), ("EVERYTHING ELSE", "≈ $35", GREY, 23.1),
       ("YOU KEEP", "≈ $5", A1, 25.1)]
def scene_split(t, k, st):
    t0 = 18.39
    if "ti" not in st:
        st["ti"] = big_title(["EVERY $100", "YOU SELL"], 110, WHITE, 10)
        st["src"] = src_tag("Food: DoorDash · labor: Escoffier · margin: IBISWorld/CNBC")
    im = F.bg_grid(t, "noir", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 360, scale=ease_out_back((t - t0) / 0.3))
    # cells fill in step with the narration: 30 food by 21.4, labor by 22.8, rest by 23.8, profit at 25.1
    marks = [(20.9, 0), (21.4, 30), (22.3, 30), (22.8, 60), (23.1, 60), (23.8, 95), (25.1, 95), (25.5, 100)]
    filled = 0
    for (ta, na), (tb, nb) in zip(marks, marks[1:]):
        if t >= ta: filled = na + (nb - na) * clamp((t - ta) / max(0.01, tb - ta))
    wf = F.waffle(GROUPS, filled / 100, cell=50, gap=7)
    paste_c(im, wf, 335, 840)
    for i, (lab, val, col, ta) in enumerate(LEG):
        if t < ta: continue
        y = 640 + i * 105; q = ease_out_back((t - ta) / 0.25)
        d = Image.new("RGBA", (420, 96), (0, 0, 0, 0)); dd = ImageDraw.Draw(d)
        dd.rounded_rectangle([0, 12, 30, 42], 8, fill=col)
        dd.text((44, 27), lab, font=PXB(30), fill=(220, 220, 220), anchor="lm")
        dd.text((44, 74), val, font=ANTON(52), fill=col, anchor="lm")
        paste_c(im, d, 850, y + 30, scale=q)
    if t > 26.2:
        paste_c(im, pill("≈ $15K / YEAR ON $297K", ANTON(66), bg=A1 + (250,), fg=INK, padx=30, pady=8), 540, 1185,
                scale=ease_out_back((t - 26.2) / 0.25))
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - 21) / 0.3), scale=0.92)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 5 payback ----------------
def scene_payback(t, k, st):
    t0 = 28.59
    if "ti" not in st:
        st["ti"] = big_title(["PAYBACK", "TIME"], 130, WHITE, 10)
        st["n"] = pill("at ≈ $15K profit a year", PSB(36), bg=(255, 255, 255, 30), fg=(230, 230, 230))
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 380, scale=ease_out_back((t - t0) / 0.3))
    paste_c(im, st["n"], 540, 560, alpha=clamp((t - t0 - 0.3) / 0.3))
    p = (t - t0) / 4.0  # 0..1 across the scene; markers land when spoken (5 y at 30.0, 17 y at 32.5)
    tl = F.year_timeline([(5, "$75K → 5 YRS", A1, (30.0 - t0) / 4.0), (17, "$250K → 17", NEG, (32.5 - t0) / 4.0)], p)
    paste_c(im, tl, 540, 900)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 6 hours / real hourly ----------------
def scene_hours(t, k, st):
    t0 = 33.33
    if "c" not in st:
        st["c"] = Clip(CASH, 1.0, 7.2, cx=0.5, zoom0=1.15, zoom1=1.3, dark=0.68, blur=3)
        st["src"] = src_tag("Homebase · Escoffier example · BLS, May 2025")
        st["as"] = pill("$50K ÷ (70 h × 52 wks)", PSB(34), bg=(0, 0, 0, 150), fg=(230, 230, 230))
    im = st["c"].frame(); im.alpha_composite(VIG)
    badge(im, t, t0)
    if t > 34.2:
        paste_c(im, text_img("60–80 HRS / WEEK", ANTON(124), fill=A2, stroke=10), 540, 400,
                scale=ease_out_back((t - 34.2) / 0.25))
    vb = F.versus_bars([("You, solo (example)", 13.74, "≈ $14/hr", A2), ("Restaurant cook (median)", 17.98, "$17.98/hr", A1)],
                       clamp((t - 37.1) / 0.6) * 0.5 + clamp((t - 39.5) / 0.6) * 0.5, 20)
    paste_c(im, vb, 540, 790)
    if t > 37.1: paste_c(im, st["as"], 540, 1000, alpha=clamp((t - 37.1) / 0.3))
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - 34.2) / 0.3), scale=0.92)
    return punch(im, t, t0)

# ---------------- 7 verdict ----------------
CHK = ["Buy a used truck", "Keep the menu tight", "Book events, not just corners"]
def scene_verdict(t, k, st):
    t0 = 40.27
    if "ti" not in st:
        st["ti"] = big_title(["WORTH IT", "ONLY IF…"], 130, WHITE, 10)
        st["job"] = pill("OR YOU JUST BOUGHT A JOB", ANTON(70), bg=NEG + (250,), fg=WHITE, padx=30, pady=10)
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 400, scale=ease_out_back((t - t0) / 0.3))
    paste_c(im, F.checklist(CHK, [(t - x) / 0.3 for x in (41.3, 42.2, 43.0)], width=880), 540, 800)
    if t > 43.95: paste_c(im, st["job"], 540, 1100, scale=ease_out_back((t - 43.95) / 0.25, 2.2), rot=-3)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 8 outro ----------------
def scene_out(t, k, st):
    t0 = 45.36
    if "card" not in st:
        st["card"] = F.end_card_wij(["U.S. Census Bureau 2022 · BLS May 2025", "Toast · DoorDash for Merchants (2026)",
                                     "IBISWorld via CNBC · Escoffier · Homebase"])
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    paste_c(im, F.iso_truck(t, scale=1.0).filter(ImageFilter.GaussianBlur(6)), 540, 1250, alpha=0.45)
    paste_c(im, st["card"], 540, 760, scale=0.85 + 0.15 * ease_out_back((t - t0) / 0.3), alpha=clamp((t - t0) / 0.15))
    return punch(im, t, t0)

for _f in (scene_hook, scene_q, scene_start, scene_bills, scene_split, scene_payback, scene_verdict, scene_out):
    _f.cheap_skip = True
SCENES = [(0.0, 4.68, scene_hook), (4.68, 7.82, scene_q), (7.82, 11.96, scene_start), (11.96, 18.39, scene_bills),
          (18.39, 28.59, scene_split), (28.59, 33.33, scene_payback), (33.33, 40.27, scene_hours),
          (40.27, 45.36, scene_verdict), (45.36, TOTAL, scene_out)]

if __name__ == "__main__":
    cap = Captions(f"{VD}/words.json", TOTAL, size=80)
    cap.cy_override = {(0, 4.68): 1460, (45.36, TOTAL): 1400}
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "preview":
        render(SCENES, cap, VD, preview={0: [1.2, 3.6], 1: [6.5], 2: [11.6], 3: [17.5], 4: [24.5, 27.5], 5: [33.0],
                                         6: [39.9], 7: [44.8], 8: [47.5]})
    else:
        render(SCENES, cap, VD, which=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
        from sk.audio import assemble
        assemble(VD, len(SCENES), TOTAL, seed=14,
                 pops=[0.15, 2.85, 8.55, 9.3, 10.6, 10.95, 11.35, 13.2, 13.7, 14.4, 15.4, 16.7, 20.9, 22.3, 23.1, 25.1,
                       26.2, 30.0, 32.5, 34.2, 37.1, 39.5, 41.3, 42.2, 43.0, 43.95],
                 whooshes=[4.68, 7.82, 11.96, 18.39, 28.59, 33.33, 40.27, 45.36])
