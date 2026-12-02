"""Video 001 – Is a food truck worth it? (REFERENCE IMPLEMENTATION for Worth It Job, 2026-12-02)
Pattern: each scene is fn(t, k, st) -> RGBA frame. Motion graphics from sk.fin; one exact-match stock clip (cash +
calculator, Coverr). All numbers: Toast (startup costs, Aug 2026), U.S. Census Bureau 2022 Economic Census via Toast,
CNBC/IBISWorld 5% average margin 2020–2025.
Run (from repo root): PYTHONPATH=pipeline python3 videos/001-food-truck/scenes.py [preview]"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../pipeline"))
from sk.core import *
from sk import fin as F
from PIL import Image, ImageDraw, ImageFilter
VD = os.path.dirname(os.path.abspath(__file__))
TOTAL = 52.8
CASH = f"{VD}/stock/coverr_coverr-calculating-expenses-with-cash-and-calculator.mp4"

def badge(im, t, t0):
    if "_b" not in badge.__dict__: badge._b = F.est_badge()
    paste_c(im, badge._b, 540, 215, alpha=ease_out((t - t0) / 0.3))

def src_tag(txt):
    return pill(txt, PSB(28), bg=(0, 0, 0, 120), fg=(190, 200, 210), padx=22, pady=8)

# ---------------- 0  hook: sales vs profit ----------------
def scene_hook(t, k, st):
    if "tr" not in st:
        st["sales"] = pill("SALES PER YEAR", PXB(40), bg=(255, 255, 255, 40), fg=WHITE)
        st["prof"] = pill("PROFIT?", PXB(48), bg=GOLD + (245,), fg=INK)
        st["p15"] = text_img("$15,000", ANTON(190), fill=GOLD, stroke=10)
        st["coin"] = F.coin(110)
    im = F.bg_grid(t, "navy", glow_xy=(540, 1050))
    tr = F.iso_truck(t, scale=1.25)
    paste_c(im, tr, 540, 1080 + 6 * math.sin(t * 9), scale=ease_out_back(t / 0.35, 1.4))
    # coins pour in while sales count, then most vanish at the profit reveal
    for i in range(10):
        ts = 0.4 + i * 0.12; x = 230 + (i % 5) * 150; y_end = 760 + (i // 5) * 40
        if t < ts: continue
        y = min(y_end, 300 + (t - ts) * 1600)
        gone = clamp((t - 5.6 - i * 0.04) / 0.25)
        if gone < 1: paste_c(im, st["coin"], x, y, scale=1 - gone, alpha=1 - gone)
    if t > 0.15:
        num = F.counter_img(297000, (t - 0.15) / 1.6, size=200, color=YEL)
        dim = 1 - 0.55 * clamp((t - 4.85) / 0.3)
        paste_c(im, num, 540, 470, scale=ease_out_back((t - 0.15) / 0.3) * (1 - 0.25 * clamp((t - 4.85) / 0.3)), alpha=dim)
        paste_c(im, st["sales"], 540, 330, alpha=clamp((t - 0.2) / 0.3) * dim)
        if t > 4.85:  # strike through the sales number
            L = 620 * ease_out((t - 4.85) / 0.25)
            d = ImageDraw.Draw(im); d.line([(540 - 310, 485), (540 - 310 + L, 455)], fill=RED, width=16)
    if t > 4.85: paste_c(im, st["prof"], 540, 610, scale=ease_out_back((t - 4.85) / 0.3))
    if t > 6.1: paste_c(im, st["p15"], 540, 760, scale=ease_out_back((t - 6.1) / 0.35, 2.2))
    im.alpha_composite(VIG)
    return im

# ---------------- 1  question ----------------
def scene_q(t, k, st):
    t0 = 7.55
    if "ti" not in st:
        st["ti"] = big_title(["IS A FOOD TRUCK", "WORTH IT?"], 150, WHITE, 12)
        st["run"] = pill("LET'S RUN THE NUMBERS", PXB(44), bg=YEL + (245,), fg=INK)
    a = t - t0
    im = F.bg_grid(t, "navy", glow_xy=(540, 600))
    x = -400 + 940 * ease_out(a / 1.6)
    paste_c(im, F.iso_truck(t, scale=0.85), x, 1050 + 5 * math.sin(t * 11))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 520, scale=ease_out_back(a / 0.35))
    if t > 9.3: paste_c(im, st["run"], 540, 760, scale=ease_out_back((t - 9.3) / 0.3))
    im.alpha_composite(VIG)
    return im

# ---------------- 2  startup range bars ----------------
ROWS = [("Truck", 50000, 150000, "$50K – $150K"), ("Kitchen gear", 20000, 100000, "$20K – $100K"),
        ("Permits", 300, 3000, "$300 – $3K+")]
RT = [13.1, 16.16, 19.02]
def scene_start(t, k, st):
    t0 = 11.45
    if "ti" not in st:
        st["ti"] = big_title(["STARTUP", "COSTS"], 130, WHITE, 10)
        st["src"] = src_tag("Source: Toast, 2026")
    im = F.bg_grid(t, "teal", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 420, scale=ease_out_back((t - t0) / 0.35))
    ps = [(t - x) / 0.9 for x in RT]
    paste_c(im, F.range_bars(ROWS, 1, 150000, ps=ps), 540, 880)
    paste_c(im, st["src"], 540, 1180, alpha=clamp((t - 13.3) / 0.3))
    im.alpha_composite(VIG)
    return im

# ---------------- 3  total (cash clip) ----------------
def scene_total(t, k, st):
    t0 = 21.45
    if "c" not in st:
        st["c"] = Clip(CASH, 2.0, 4.8, cx=0.5, zoom0=1.15, zoom1=1.3, dark=0.45)
        card = Image.new("RGBA", (900, 430), (0, 0, 0, 0))
        card.alpha_composite(rrect((880, 410), 44, (0, 0, 0, 120)).filter(ImageFilter.GaussianBlur(12)), (12, 16))
        card.alpha_composite(rrect((880, 410), 44, (250, 252, 250, 248)))
        d = ImageDraw.Draw(card)
        d.text((440, 70), "REALISTIC TOTAL TO START", font=PXB(40), fill=(40, 150, 110), anchor="mm")
        d.line([(80, 120), (800, 120)], fill=(220, 225, 222), width=3)
        st["card"] = card
    im = st["c"].frame(); im.alpha_composite(VIG)
    badge(im, t, t0)
    a = t - t0
    c = st["card"].copy(); d = ImageDraw.Draw(c)
    lo = 75 * ease_out((t - 23.3) / 0.8); hi = 250 * ease_out((t - 24.4) / 0.9)
    ls = f"${lo:,.0f}K" if t > 23.3 else "$??"; hs = f"${hi:,.0f}K" if t > 24.4 else "$??"
    d.text((440, 245), f"{ls} – {hs}", font=ANTON(130), fill=INK, anchor="mm")
    d.text((440, 355), "truck + kitchen + permits + cash buffer", font=PSB(30), fill=(110, 120, 120), anchor="mm")
    paste_c(im, c, 540, 640, scale=0.85 + 0.15 * ease_out_back(a / 0.35), alpha=clamp(a / 0.2))
    return im

# ---------------- 4  revenue histogram ----------------
HROWS = [("under\n$100K", 17.7, "18%"), ("$100K–\n$250K", 32.6, "33%"), ("$250K–\n$500K", 25.5, "26%"),
         ("$500K–\n$1M", 15.0, "15%"), ("$1M+", 9.1, "9%")]
def scene_rev(t, k, st):
    t0 = 26.1
    if "ti" not in st:
        st["ti"] = big_title(["YEARLY SALES"], 120, WHITE, 10)
        st["avg"] = pill("AVERAGE ≈ $297K", ANTON(64), bg=YEL + (245,), fg=INK, padx=34, pady=10)
        st["half"] = pill("HALF MAKE UNDER $250K", PXB(46), bg=RED + (245,), fg=WHITE)
        st["src"] = src_tag("U.S. Census Bureau · 2022 Economic Census")
    im = F.bg_grid(t, "plum", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 360, scale=ease_out_back((t - t0) / 0.35))
    if t > 28.6: paste_c(im, st["avg"], 540, 500, scale=ease_out_back((t - 28.6) / 0.3))
    hp = clamp((t - 31.7) / 0.3)
    paste_c(im, F.histogram(HROWS, (t - 26.5) / 1.8, hi=(0, 1), height=640, color=(110, 120, 150), hcolor=RED, hi_p=hp), 540, 930)
    if t > 31.7: paste_c(im, st["half"], 540, 620, scale=ease_out_back((t - 31.7) / 0.3))
    paste_c(im, st["src"], 540, 1490, alpha=clamp((t - 27) / 0.3))
    im.alpha_composite(VIG)
    return im

# ---------------- 5  margin split bar ----------------
def scene_margin(t, k, st):
    t0 = 34.55
    if "ti" not in st:
        st["ti"] = big_title(["PROFIT MARGIN", "≈ 5%"], 120, WHITE, 10)
        st["src"] = src_tag("Avg. 2020–2025 · IBISWorld via CNBC")
        st["note"] = pill("Profit = after food, wages, fuel & fees", PSB(30), bg=(0, 0, 0, 120), fg=(220, 225, 230), padx=22, pady=8)
    im = F.bg_grid(t, "ember", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 400, scale=ease_out_back((t - t0) / 0.35))
    sb = F.split_bar([("COSTS", 0.95, RED, "≈ $282K"), ("PROFIT", 0.05, YEL, "≈ $15K")], (t - 36.4) / 1.6,
                     width=260, height=500, label_w=470)
    paste_c(im, sb, 540, 890)
    if t > 38.8:
        a = (t - 38.8)
        paste_c(im, text_img("$297K", ANTON(84), fill=WHITE, stroke=8), 540 - 235, 590, alpha=clamp(a / 0.3))
    paste_c(im, st["note"], 540, 1480, alpha=clamp((t - 37.5) / 0.3))
    paste_c(im, st["src"], 540, 1550, alpha=clamp((t - 35.5) / 0.3))
    im.alpha_composite(VIG)
    return im

# ---------------- 6  verdict ----------------
CHK = ["Buy a used truck", "Keep the menu short", "Chase busy event spots"]
CT = [44.95, 46.0, 46.95]
def scene_verdict(t, k, st):
    t0 = 42.5
    if "ti" not in st:
        st["ti"] = big_title(["WORTH IT?"], 140, WHITE, 12)
    im = F.bg_grid(t, "navy", glow_xy=(540, 700))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 340, scale=ease_out_back((t - t0) / 0.3))
    paste_c(im, F.gauge((t - 43.1) / 0.8, 0.5, ("NO", "ONLY IF LEAN", "YES"), size=620), 540, 680)
    paste_c(im, F.checklist(CHK, [(t - x) / 0.35 for x in CT], width=860), 540, 1070)
    im.alpha_composite(VIG)
    return im

# ---------------- 7  outro ----------------
def scene_out(t, k, st):
    t0 = 48.4
    if "card" not in st:
        st["card"] = F.end_card_wij(["U.S. Census Bureau, 2022 Economic Census", "Toast: food truck costs (2026)",
                                     "CNBC / IBISWorld: food truck margins"])
    a = t - t0
    im = F.bg_grid(t, "navy", glow_xy=(540, 800))
    tr = F.iso_truck(t, scale=1.1).filter(ImageFilter.GaussianBlur(6))
    paste_c(im, tr, 540, 1250, alpha=0.5)
    paste_c(im, st["card"], 540, 760, scale=0.85 + 0.15 * ease_out_back(a / 0.4), alpha=clamp(a / 0.2))
    return im

for _f in (scene_hook, scene_q, scene_start, scene_rev, scene_margin, scene_verdict, scene_out): _f.cheap_skip = True
SCENES = [(0.0, 7.55, scene_hook), (7.55, 11.45, scene_q), (11.45, 21.45, scene_start), (21.45, 26.1, scene_total),
          (26.1, 34.55, scene_rev), (34.55, 42.5, scene_margin), (42.5, 48.4, scene_verdict), (48.4, TOTAL, scene_out)]

if __name__ == "__main__":
    cap = Captions(f"{VD}/words.json", TOTAL, fix={"worth": "Worth", "job": "Job", "U.S.": "US"})
    cap.cy_override = {(0, 7.55): 1470, (48.4, TOTAL): 1400}
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        render(SCENES, cap, VD, preview={0: [2.2, 6.6], 1: [10.0], 2: [20.5], 3: [25.5], 4: [33.5], 5: [41.0], 6: [47.6], 7: [50.5]})
    else:
        render(SCENES, cap, VD, which=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
        from sk.audio import assemble
        assemble(VD, len(SCENES), TOTAL, pops=[0.2, 4.85, 6.1, 9.3, 13.1, 16.16, 19.02, 23.3, 28.6, 31.7, 36.4, 38.8, 44.95, 46.0, 46.95],
                 whooshes=[7.5, 11.4, 21.4, 26.05, 34.5, 42.45, 48.35], seed=11)
