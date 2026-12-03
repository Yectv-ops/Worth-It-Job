"""Video 003 – Are vending machines worth it? (Worth It Job, 2026-12-03)
Style: myth-buster hook (avg $583/month sales -> "one machine can lose money"), new iso vending machine prop with a
dropping snack, receipt for the used setup, tall split column for every $100, +/- cards for one machine,
10-machine grid + month payback bar, 14-day calendar for time, checklist + red stamp verdict. Palette noir/noir_o/r.
Numbers: NerdWallet (Nov 2026) citing NAMA Foundation census 2024-25: ~$7,000 sales/machine/yr (~$583/mo); used
machine $1,200-3,000, card reader $300-600, first stock $300-600, delivery $200-500; commission 5-25%.
The Hustle (Jun 2024): ~50% of revenue = product; card fees ~5-6%; survey of 23 operators avg $309/machine/mo;
insurance ~$500/yr; gas $50-100/mo; repairs $50-250/yr; Dallas operator: 35 machines serviced in 2 days every 2 weeks.
Assumptions (stated on screen as estimates): commission 15% (mid of 5-25%), card fees 5%, repairs $150/yr,
gas $50/mo for one machine, $100/mo for a 10-machine route; before taxes.
Arithmetic: keep = 100-50-15-5 = 30%; one machine 583x0.30 = 174.9 - 41.7 - 50 - 12.5 = 70.7/mo;
at $309: 92.7 - 104.2 = -11.5/mo; ten: 10x174.9 - 41.7 - 100 - 125 = 1,482/mo (148/machine); 3,000/148 = 20 months.
Run (from repo root): PYTHONPATH=pipeline python3 videos/003-vending-machines/scenes.py preview | full [i,j]"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../pipeline"))
from sk import core
core.set_theme("noir")
from sk.core import *
from sk import fin as F
from sk.vid import Timing, badge, src_tag, punch
from PIL import Image, ImageDraw, ImageFilter
VD = os.path.dirname(os.path.abspath(__file__))
T = Timing(VD); TOTAL = T.total
A1, A2, NEG = core.YEL, core.GOLD, core.RED
GREY = (120, 120, 128); GRN = (61, 220, 151)
S = lambda sid: T.seg(sid)[0]
def wt(needle, sid, nth=0):
    try: return T.word(needle, sid, nth)
    except KeyError: return S(sid) + 0.5

# ---------------- 0 hook ----------------
def scene_hook(t, k, st):
    if "s" not in st:
        st["s"] = pill("AVERAGE SALES PER MONTH", PXB(40), bg=(255, 255, 255, 40), fg=WHITE)
        st["l"] = pill("ONE MACHINE CAN LOSE MONEY", ANTON(70), bg=NEG + (250,), fg=WHITE, padx=30, pady=10)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 1000))
    dr = ((t - 0.4) % 1.3) / 0.8
    paste_c(im, F.iso_vending(t, scale=0.95, drop=dr if dr <= 1 else -1), 540, 1030,
            scale=ease_out_back(t / 0.3, 1.4))
    paste_c(im, st["s"], 540, 300, alpha=clamp((t - 0.1) / 0.2))
    paste_c(im, F.counter_img(583, (t - 0.1) / 1.5, size=230), 540, 460, scale=ease_out_back((t - 0.1) / 0.25))
    tl = wt("One", "hook")
    if t > tl: paste_c(im, st["l"], 540, 650, scale=ease_out_back((t - tl) / 0.25, 2.2), rot=-3)
    im.alpha_composite(VIG)
    return im

# ---------------- 1 question ----------------
def scene_q(t, k, st):
    t0 = S("q")
    if "ti" not in st: st["ti"] = big_title(["ARE VENDING MACHINES", "WORTH IT?"], 118, WHITE, 12)
    im = F.bg_grid(t, "noir", glow_xy=(540, 600))
    paste_c(im, F.iso_vending(t, scale=0.8), 1400 - 860 * ease_out((t - t0) / 1.0), 1040)
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 500, scale=ease_out_back((t - t0) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 2 start (receipt) ----------------
ROWS = [("Used machine", "$1.2K–3K"), ("Card reader", "$300–600"), ("First stock", "$300–600"),
        ("Delivery", "$200–500")]
def scene_start(t, k, st):
    t0 = S("start")
    if "src" not in st: st["src"] = src_tag("Source: NerdWallet, Nov 2026")
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    tm, tc, tf, td = wt("machine", "start"), wt("card", "start"), wt("stock", "start"), wt("delivery", "start")
    tc0 = wt("$2,000", "start")
    if t > tc0 - 0.2:
        paste_c(im, text_img("$2K – $4.7K", ANTON(150), fill=A1, stroke=10), 540, 380,
                scale=ease_out_back((t - tc0 + 0.2) / 0.25))
    r = F.receipt(ROWS, [(t - x) / 0.3 for x in (tm - 0.2, tc - 0.2, tf - 0.2, td - 0.2)], title="USED SETUP")
    paste_c(im, r, 540, 820, rot=-2 + math.sin(t * 1.3), scale=ease_out_back((t - t0) / 0.3, 1.3))
    paste_c(im, st["src"], 540, 1490, alpha=clamp((t - t0 - 0.4) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 3 every $100 (split + keep) ----------------
def scene_split(t, k, st):
    t0 = S("split")
    if "ti" not in st:
        st["ti"] = big_title(["EVERY $100", "IN SALES"], 104, WHITE, 10)
        st["src"] = src_tag("The Hustle · NerdWallet (location 5–25%, we use 15%)")
        st["note"] = pill("BEFORE GAS, INSURANCE, REPAIRS", ANTON(54), bg=NEG + (245,), fg=WHITE, padx=26, pady=8)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 900))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 350, scale=ease_out_back((t - t0) / 0.3))
    parts = [("SNACKS", 0.50, A2, "$50"), ("LOCATION", 0.15, NEG, "$15", -35), ("CARD FEES", 0.05, GREY, "$5", 25),
             ("YOU KEEP", 0.30, A1, "$30", 45)]
    marks = [wt("$50", "split"), wt("$15", "split"), wt("$5", "split", 1),
             wt("$30", "keep")]
    p = 0.0
    for i, m in enumerate(marks):
        if t > m - 0.15: p = (i + clamp((t - m + 0.15) / 0.5)) / 4
    paste_c(im, F.split_bar(parts, p, width=260, height=760, label_w=520), 520, 920)
    tb = wt("before", "keep")
    if t > tb: paste_c(im, st["note"], 540, 1300, scale=ease_out_back((t - tb) / 0.25, 2))
    paste_c(im, st["src"], 540, 1530, alpha=clamp((t - t0 - 0.5) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 4 one machine (+ / -) ----------------
def pm_card(top, val, sub, col):
    im = Image.new("RGBA", (440, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 439, 399], 40, fill=(255, 255, 255, 24), outline=col, width=6)
    d.text((220, 60), top, font=PXB(38), fill=(220, 220, 220), anchor="mm")
    d.text((220, 190), val, font=ANTON(130), fill=col, anchor="mm")
    d.text((220, 300), "PER MONTH", font=PXB(34), fill=(220, 220, 220), anchor="mm")
    d.text((220, 350), sub, font=PSB(26), fill=(170, 170, 170), anchor="mm")
    return im

def scene_one(t, k, st):
    t0 = S("one")
    if "a" not in st:
        st["a"] = pm_card("SELLS $583", "+$70", "NAMA average", A1)
        st["b"] = pm_card("SELLS $309", "−$11", "small operators (The Hustle)", NEG)
        st["ti"] = big_title(["ONE MACHINE"], 120, WHITE, 10)
        st["m"] = pill("30% kept − gas $50 − insurance $42 − repairs $13", PSB(30), bg=(0, 0, 0, 150),
                       fg=(230, 230, 230), padx=22, pady=8)
        st["red"] = pill("IN THE RED", ANTON(84), bg=NEG + (250,), fg=WHITE, padx=30, pady=8)
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 330, scale=ease_out_back((t - t0) / 0.3))
    ta, tb, tr = wt("$70", "one"), wt("$309", "one"), wt("red", "one")
    if t > ta - 0.6: paste_c(im, st["a"], 290, 870, scale=ease_out_back((t - ta + 0.6) / 0.3))
    if t > tb: paste_c(im, st["b"], 790, 870, scale=ease_out_back((t - tb) / 0.3))
    if t > ta: paste_c(im, st["m"], 540, 1110, alpha=clamp((t - ta) / 0.3))
    if t > tr - 0.3: paste_c(im, st["red"], 790, 600, scale=ease_out_back((t - tr + 0.3) / 0.25, 2.2), rot=-6)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 5 ten machines + payback ----------------
def month_bar(p, mark=20, months=24):
    im = Image.new("RGBA", (940, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, L, y = 60, 800, 120
    d.rounded_rectangle([x0, y - 22, x0 + L, y + 22], 22, fill=(255, 255, 255, 30))
    w = L * mark / months * ease_out(p)
    if w > 44: d.rounded_rectangle([x0, y - 22, x0 + w, y + 22], 22, fill=A1)
    for m in range(0, months + 1, 6):
        x = x0 + L * m / months
        d.text((x, y + 40), f"{m} mo", font=PXB(30), fill=(210, 210, 210), anchor="ma")
    if p >= 0.99:
        x = x0 + L * mark / months
        d.text((x + 40, y - 40), "PAID BACK ≈ 20 MO", font=ANTON(54), fill=A1, anchor="rb")
    return im

def scene_ten(t, k, st):
    t0 = S("ten")
    if "src" not in st:
        st["src"] = src_tag("Estimate: $583 avg sales, route gas $100/mo, before taxes")
        st["mini"] = F.iso_vending(0, scale=0.2)
    im = F.bg_grid(t, "noir", glow_xy=(540, 760))
    badge(im, t, t0)
    for i in range(10):
        ts = t0 + 0.1 + i * 0.08
        if t < ts: continue
        x = 140 + (i % 5) * 200; y = 400 + (i // 5) * 230
        paste_c(im, st["mini"], x, y, scale=ease_out_back((t - ts) / 0.25, 1.6))
    tm = wt("$1,480", "ten")
    if t > tm - 0.5:
        paste_c(im, F.counter_img(1480, (t - tm + 0.5) / 0.8, size=150, suffix=" / MO"), 540, 800,
                scale=ease_out_back((t - tm + 0.5) / 0.25))
    tp = wt("$3,000", "ten")
    if t > tp:
        paste_c(im, pill("$3,000 MACHINE", PXB(40), bg=(255, 255, 255, 40), fg=WHITE), 540, 950, alpha=clamp((t - tp) / 0.2))
        paste_c(im, month_bar(clamp((t - tp - 0.2) / 1.6)), 540, 1110)
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.5) / 0.3), scale=0.9)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 6 time (calendar) ----------------
def calendar(p, hi_p):
    im = Image.new("RGBA", (940, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(14):
        q = ease_out_back(clamp(p * 14 - i))
        if q <= 0: continue
        r, c = divmod(i, 7); x = c * 134 + 67; y = r * 160 + 75; s = 120 * q
        on = i in (0, 1)
        col = A1 if on and hi_p > 0 else (255, 255, 255, 30)
        d.rounded_rectangle([x - s / 2, y - s / 2, x + s / 2, y + s / 2], 22, fill=col)
        d.text((x, y), str(i + 1), font=ANTON(int(56 * q) + 1), fill=INK if on and hi_p > 0 else (200, 200, 200),
               anchor="mm")
    return im

def scene_time(t, k, st):
    t0 = S("time")
    if "ti" not in st:
        st["ti"] = big_title(["35 MACHINES"], 140, WHITE, 10)
        st["src"] = src_tag("One Dallas operator, via The Hustle (2024)")
        st["p"] = pill("2 DAYS OF WORK · EVERY 2 WEEKS", ANTON(64), bg=A1 + (250,), fg=INK, padx=30, pady=8)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 360, scale=ease_out_back((t - t0) / 0.3))
    td, tw = wt("two", "time"), wt("weeks", "time")
    paste_c(im, calendar(clamp((t - t0 - 0.2) / 0.8), t - td), 540, 720)
    if t > tw - 0.3: paste_c(im, st["p"], 540, 1000, scale=ease_out_back((t - tw + 0.3) / 0.25, 2))
    paste_c(im, st["src"], 540, 1180, alpha=clamp((t - t0 - 0.4) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 7 verdict ----------------
CHK = ["Land busy, high-traffic spots", "Buy used, not new", "Grow it into a route"]
def scene_verdict(t, k, st):
    t0 = S("verdict")
    if "ti" not in st:
        st["ti"] = big_title(["WORTH IT", "ONLY IF…"], 130, WHITE, 10)
        st["h"] = pill("ONE MACHINE = A HOBBY", ANTON(74), bg=NEG + (250,), fg=WHITE, padx=30, pady=10)
        st["tx"] = pill("…and all of it before taxes", PSB(36), bg=(0, 0, 0, 150), fg=(230, 230, 230))
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 400, scale=ease_out_back((t - t0) / 0.3))
    t1, t2, t3 = wt("busy", "verdict"), wt("used", "verdict"), wt("route", "verdict")
    paste_c(im, F.checklist(CHK, [(t - x) / 0.3 for x in (t1, t2, t3)], width=880), 540, 780)
    th, tt_ = wt("hobby", "verdict"), wt("taxes", "verdict")
    if t > th - 0.3: paste_c(im, st["h"], 540, 1080, scale=ease_out_back((t - th + 0.3) / 0.25, 2.2), rot=-3)
    if t > tt_ - 0.3: paste_c(im, st["tx"], 540, 1210, alpha=clamp((t - tt_ + 0.3) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 8 outro ----------------
def scene_out(t, k, st):
    t0 = S("out")
    if "card" not in st:
        st["card"] = F.end_card_wij(["NAMA Foundation census, via NerdWallet", "NerdWallet (Nov 2026)",
                                     "The Hustle operator survey (2024)", "Vending.com machine prices"])
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    paste_c(im, F.iso_vending(t, scale=0.7).filter(ImageFilter.GaussianBlur(6)), 540, 1300, alpha=0.4)
    paste_c(im, st["card"], 540, 760, scale=0.85 + 0.15 * ease_out_back((t - t0) / 0.3), alpha=clamp((t - t0) / 0.15))
    return punch(im, t, t0)

FNS = [("hook", scene_hook), ("q", scene_q), ("start", scene_start), ("split", scene_split), ("one", scene_one),
       ("ten", scene_ten), ("time", scene_time), ("verdict", scene_verdict), ("out", scene_out)]
for _, _f in FNS: _f.cheap_skip = True
_st = [0.0] + [S(sid) - 0.12 for sid, _ in FNS[1:]] + [TOTAL]
SCENES = [(round(_st[i], 2), round(_st[i + 1], 2), f) for i, (_, f) in enumerate(FNS)]

if __name__ == "__main__":
    cap = Captions(f"{VD}/words.json", TOTAL, size=80)
    cap.cy_override = {(0, SCENES[1][0]): 1460, (SCENES[-1][0], TOTAL): 1400, (SCENES[3][0], SCENES[4][0]): 1420}
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "preview":
        pv = {i: [round(b - 0.3, 2)] for i, (a, b, _) in enumerate(SCENES)}
        pv[0] = [1.2, round(SCENES[0][1] - 0.3, 2)]
        render(SCENES, cap, VD, preview=pv)
    else:
        render(SCENES, cap, VD, which=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
        from sk.audio import assemble
        pops = [0.15, wt("One", "hook"), wt("machine", "start"), wt("card", "start"), wt("stock", "start"),
                wt("delivery", "start"), wt("$50", "split"), wt("$15", "split"), wt("$5", "split", 1), wt("$30", "keep"),
                wt("$70", "one"), wt("$309", "one"), wt("red", "one"), wt("$1,480", "ten"), wt("$3,000", "ten"),
                wt("weeks", "time"), wt("busy", "verdict"), wt("used", "verdict"), wt("route", "verdict"),
                wt("hobby", "verdict")]
        assemble(VD, len(SCENES), TOTAL, seed=27, pops=pops, whooshes=[a for a, _, _ in SCENES[1:]])
