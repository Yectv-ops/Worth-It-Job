"""Video 002 – Is becoming an electrician worth it? (Worth It Job, 2026-12-03)
Style: "versus" hook (electrician vs all workers), new iso breaker panel + bolt props, pay-ladder histogram,
apprenticeship year blocks + hours counter, half-filled pay meter, industry bars, rising line chart for outlook,
warning tiles for risks, checklist + gauge verdict. Palette noir / noir_r / noir_o. Timing comes from segs/words.
Numbers: BLS Occupational Outlook Handbook, Electricians (May 2025 wages; 2025-35 projections):
median $63,190 ($30.38/h); bottom 10% < $42,640; top 10% > $108,510; all workers median $50,980;
government $79,820, manufacturing $74,550, electrical contractors $61,570, employment services $57,760;
821,000 jobs (2025) -> 896,900 (2035), +9%, ~72,700 openings/yr; 4-5 yr apprenticeship, ~2,000 paid h/yr.
IEC (2025): apprentices typically start at ~50% of the journeyman rate.
Arithmetic: 63,190 - 50,980 = 12,210; 0.5 x 30.38 = 15.19; 4-5 x 2,000 = 8,000-10,000 h.
Run (from repo root): PYTHONPATH=pipeline python3 videos/002-electrician/scenes.py preview | full [i,j]"""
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
GREY = (120, 120, 128)
S = lambda sid: T.seg(sid)[0]
def wt(needle, sid, nth=0):
    try: return T.word(needle, sid, nth)
    except KeyError: return S(sid) + 0.5

# ---------------- 0 hook ----------------
def scene_hook(t, k, st):
    if "s" not in st:
        st["s"] = pill("MEDIAN PAY PER YEAR", PXB(40), bg=(255, 255, 255, 40), fg=WHITE)
        st["nd"] = pill("NO DEGREE", ANTON(70), bg=A2 + (250,), fg=INK, padx=30, pady=8)
        st["pt"] = pill("PAID WHILE YOU TRAIN", ANTON(70), bg=A1 + (250,), fg=INK, padx=30, pady=8)
        st["bolt"] = F.bolt(170)
    im = F.bg_grid(t, "noir", glow_xy=(540, 1000))
    paste_c(im, F.iso_panel(t, scale=0.85), 540, 1090, scale=ease_out_back(t / 0.3, 1.4))
    paste_c(im, st["bolt"], 830, 880 + 8 * math.sin(t * 8), scale=ease_out_back((t - 0.3) / 0.3, 2), rot=8)
    paste_c(im, st["s"], 540, 300, alpha=clamp((t - 0.1) / 0.2))
    paste_c(im, F.counter_img(63190, (t - 0.1) / 1.6, size=210), 540, 450, scale=ease_out_back((t - 0.1) / 0.25))
    t1 = wt("No", "hook"); t2 = wt("paid", "hook")
    if t > t1: paste_c(im, st["nd"], 540, 610, scale=ease_out_back((t - t1) / 0.25, 2), rot=-4)
    if t > t2: paste_c(im, st["pt"], 540, 730, scale=ease_out_back((t - t2) / 0.25, 2), rot=3)
    im.alpha_composite(VIG)
    return im

# ---------------- 1 question ----------------
def scene_q(t, k, st):
    t0 = S("q")
    if "ti" not in st: st["ti"] = big_title(["IS ELECTRICIAN", "WORTH IT?"], 140, WHITE, 12)
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 600))
    paste_c(im, F.iso_panel(t, scale=0.85), -300 + 840 * ease_out((t - t0) / 1.0), 1010)
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 520, scale=ease_out_back((t - t0) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 2 pay ladder ----------------
LAD = [("BOTTOM 10%", 42640, "<$42.6K"), ("MEDIAN", 63190, "$63.2K"), ("TOP 10%", 108510, ">$108.5K")]
def scene_ladder(t, k, st):
    t0 = S("ladder")
    if "ti" not in st:
        st["ti"] = big_title(["THE PAY SPREAD"], 112, WHITE, 10); st["src"] = src_tag("Source: BLS, May 2025")
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 330, scale=ease_out_back((t - t0) / 0.3))
    tb, tt_ = wt("bottom", "ladder"), wt("top", "ladder")
    # bars: bottom at "bottom", median right after, top at "top"
    p = 0.0
    if t > tb: p = 0.5 * clamp((t - tb) / 0.9)
    if t > tt_: p = 0.5 + 0.5 * clamp((t - tt_) / 0.6)
    hist = F.histogram(LAD, p, hi=(2,), width=900, height=760, color=(110, 110, 120), hcolor=A1, vmax=125000,
                       hi_p=clamp((t - tt_) / 0.4))
    paste_c(im, hist, 540, 820)
    paste_c(im, st["src"], 540, 1240, alpha=clamp((t - tb) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 3 versus all workers ----------------
def scene_vs(t, k, st):
    t0 = S("vs")
    if "ti" not in st:
        st["ti"] = big_title(["VS. THE AVERAGE", "WORKER"], 104, WHITE, 10)
        st["src"] = src_tag("Medians, BLS May 2025")
        st["plus"] = pill("+ $12,210 A YEAR", ANTON(76), bg=A1 + (250,), fg=INK, padx=30, pady=8)
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 820))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 370, scale=ease_out_back((t - t0) / 0.3))
    te = wt("Electricians", "vs")
    p = 0.5 * clamp((t - t0 - 0.4) / 0.8) + 0.5 * clamp((t - te) / 0.6)
    vb = F.versus_bars([("All U.S. workers", 50980, "$50,980", GREY), ("Electricians", 63190, "$63,190", A1)], p, 70000)
    paste_c(im, vb, 540, 790)
    tm = wt("more", "vs")
    if t > tm - 0.3: paste_c(im, st["plus"], 540, 1060, scale=ease_out_back((t - tm + 0.3) / 0.25, 2))
    paste_c(im, st["src"], 540, 1180, alpha=clamp((t - t0 - 0.4) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 4 apprenticeship (train + appr) ----------------
def year_blocks(p, maybe_p):
    im = Image.new("RGBA", (940, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(5):
        q = ease_out_back(clamp(p * 4 - i)) if i < 4 else ease_out_back(clamp(maybe_p))
        if q <= 0: continue
        x0 = i * 190; s = q
        col = A1 if i < 4 else A2
        w = 170 * s; h = 150 * s; cx = x0 + 85; cy = 90
        if i < 4: d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, fill=col)
        else:
            d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, outline=col, width=8)
        d.text((cx, cy), f"Y{i + 1}", font=ANTON(int(76 * s) + 1), fill=INK if i < 4 else col, anchor="mm")
        d.text((cx, 200), "2,000 h", font=PXB(30), fill=(220, 220, 220, int(255 * clamp(q))), anchor="mm")
    return im

def pay_meter(p):
    im = Image.new("RGBA", (900, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 70, 899, 160], 45, fill=(255, 255, 255, 30))
    w = 899 * 0.5 * ease_out(p)
    if w > 50: d.rounded_rectangle([0, 70, w, 160], 45, fill=A2)
    d.line([(450, 50), (450, 180)], fill=(255, 255, 255, 120), width=4)
    d.text((0, 20), "APPRENTICE START", font=PXB(32), fill=A2, anchor="ls")
    d.text((899, 20), "FULL RATE $30.38/h", font=PXB(32), fill=(220, 220, 220), anchor="rs")
    d.text((900, 205), "median, BLS May 2025", font=PSB(26), fill=(170, 170, 170), anchor="rs")
    return im

def scene_train(t, k, st):
    t0 = S("train"); ta = S("appr")
    if "ti" not in st:
        st["ti"] = big_title(["THE CATCH"], 120, WHITE, 10)
        st["src"] = src_tag("BLS OOH · IEC (start ≈ 50% of full rate)")
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 320, scale=ease_out_back((t - t0) / 0.3))
    t4 = wt("4", "train"); t5 = wt("5", "train"); th = wt("2,000", "train")
    paste_c(im, year_blocks(clamp((t - t4) / 0.8), (t - t5) / 0.3), 540, 560)
    if t > th:
        q = (t - th) / 0.9
        lo, hi = 8000 * ease_out(q), 10000 * ease_out(q)
        paste_c(im, text_img(f"{lo:,.0f}–{hi:,.0f} PAID HOURS", ANTON(78), fill=WHITE, stroke=8), 540, 760,
                scale=ease_out_back((t - th) / 0.25))
    if t > ta:
        paste_c(im, pay_meter((t - ta - 0.3) / 0.9), 540, 960, alpha=clamp((t - ta) / 0.2))
        tr = wt("$15", "appr")
        if t > tr:
            paste_c(im, pill("≈ $15 / HOUR TO START", ANTON(72), bg=A2 + (250,), fg=INK, padx=30, pady=8), 540, 1140,
                    scale=ease_out_back((t - tr) / 0.25, 2))
    paste_c(im, st["src"], 540, 1520, alpha=clamp((t - t0 - 0.5) / 0.3), scale=0.92)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 5 where you work ----------------
IND = [("Government", 79820, 79820, "$79,820"), ("Manufacturing", 74550, 74550, "$74,550"),
       ("Electrical contractors", 61570, 61570, "$61,570")]
def scene_where(t, k, st):
    t0 = S("where")
    if "ti" not in st:
        st["ti"] = big_title(["WHERE YOU WORK", "MATTERS"], 104, WHITE, 10)
        st["src"] = src_tag("Median by industry · BLS, May 2025")
    im = F.bg_grid(t, "noir", glow_xy=(540, 860))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 370, scale=ease_out_back((t - t0) / 0.3))
    tg, tm = wt("Government", "where"), wt("Manufacturing", "where")
    ps = [(t - tg) / 0.5, (t - tm) / 0.5, (t - tm - 0.9) / 0.5]
    paste_c(im, F.range_bars(IND, 1, 90000, ps=ps, row_h=150), 540, 850)
    paste_c(im, st["src"], 540, 1180, alpha=clamp((t - tg) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 6 outlook ----------------
def line_chart(p):
    im = Image.new("RGBA", (900, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, yb = 60, 840, 400
    d.line([(x0, yb), (x1, yb)], fill=(255, 255, 255, 90), width=4)
    def Y(v): return yb - (v - 700000) / (950000 - 700000) * 320
    pts = [(x0 + (x1 - x0) * i / 10, Y(821000 + 75900 * i / 10)) for i in range(11)]
    n = max(1, int(round(p * 10)))
    if p > 0:
        d.line(pts[:n + 1], fill=A1, width=12, joint="curve")
        ex, ey = pts[n]; d.ellipse([ex - 16, ey - 16, ex + 16, ey + 16], fill=A1)
    d.text((x0, yb + 20), "2025", font=PXB(34), fill=(220, 220, 220), anchor="ma")
    d.text((x1, yb + 20), "2035", font=PXB(34), fill=(220, 220, 220), anchor="ma")
    d.text((x0, Y(821000) - 70), "821,000 jobs", font=PXB(34), fill=WHITE, anchor="ls")
    if p > 0.95: d.text((x1, Y(896900) - 34), "896,900", font=PXB(38), fill=A1, anchor="rs")
    return im

def scene_outlook(t, k, st):
    t0 = S("outlook")
    if "src" not in st: st["src"] = src_tag("BLS projections 2025–2035")
    im = F.bg_grid(t, "noir_o", glow_xy=(540, 820))
    badge(im, t, t0)
    tp = wt("9%", "outlook")
    pc = 9 * ease_out((t - t0 - 0.2) / max(0.3, tp - t0))
    paste_c(im, text_img(f"+{pc:.0f}% JOBS", ANTON(200), fill=A1, stroke=10), 540, 400, scale=ease_out_back((t - t0) / 0.3))
    paste_c(im, line_chart(clamp((t - t0 - 0.2) / 1.6)), 540, 750)
    to = wt("72,700", "outlook")
    if t > to:
        paste_c(im, pill("≈ 72,700 OPENINGS / YEAR", ANTON(72), bg=A1 + (250,), fg=INK, padx=30, pady=8), 540, 1080,
                scale=ease_out_back((t - to) / 0.25, 2))
    paste_c(im, st["src"], 540, 1200, alpha=clamp((t - t0 - 0.4) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 7 risks ----------------
def warn_tile(txt, col):
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(150, 18), (288, 262), (12, 262)], fill=col)
    d.polygon([(150, 58), (252, 238), (48, 238)], fill=INK)
    d.text((150, 175), "!", font=ANTON(120), fill=col, anchor="mm")
    out = Image.new("RGBA", (300, 380), (0, 0, 0, 0)); out.alpha_composite(im)
    ImageDraw.Draw(out).text((150, 330), txt, font=ANTON(64), fill=WHITE, anchor="mm")
    return out

def scene_risk(t, k, st):
    t0 = S("risk")
    if "ti" not in st:
        st["ti"] = big_title(["THE REAL COST"], 116, WHITE, 10)
        st["tiles"] = [warn_tile("SHOCKS", NEG), warn_tile("FALLS", A2), warn_tile("BURNS", NEG)]
        st["ot"] = pill("OVERTIME IS COMMON", ANTON(66), bg=(255, 255, 255, 235), fg=INK, padx=30, pady=8)
        st["lic"] = pill("LICENSE IN MOST STATES", ANTON(66), bg=A1 + (250,), fg=INK, padx=30, pady=8)
        st["src"] = src_tag("Source: BLS Occupational Outlook Handbook")
    im = F.bg_grid(t, "noir_r", glow_xy=(540, 700))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 330, scale=ease_out_back((t - t0) / 0.3))
    for i, w in enumerate(("Shocks", "falls", "burns")):
        tw = wt(w, "risk")
        if t > tw - 0.1:
            paste_c(im, st["tiles"][i], 210 + i * 330, 620 + 6 * math.sin(t * 10 + i),
                    scale=ease_out_back((t - tw + 0.1) / 0.25, 2))
    to, tl = wt("Overtime", "risk"), wt("license", "risk")
    if t > to: paste_c(im, st["ot"], 540, 900, scale=ease_out_back((t - to) / 0.25, 2))
    if t > tl - 0.4: paste_c(im, st["lic"], 540, 1030, scale=ease_out_back((t - tl + 0.4) / 0.25, 2))
    paste_c(im, st["src"], 540, 1180, alpha=clamp((t - t0 - 0.5) / 0.3))
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 8 verdict ----------------
CHK = ["Live on apprentice pay for 4–5 years", "OK with hard, risky physical work", "Get licensed, then specialize"]
def scene_verdict(t, k, st):
    t0 = S("verdict")
    if "ti" not in st: st["ti"] = big_title(["WORTH IT", "IF…"], 130, WHITE, 10)
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    badge(im, t, t0)
    paste_c(im, st["ti"], 540, 390, scale=ease_out_back((t - t0) / 0.3))
    t1, t2 = wt("apprentice", "verdict"), wt("physical", "verdict")
    paste_c(im, F.checklist(CHK, [(t - t1) / 0.3, (t - t2) / 0.3, (t - t2 - 0.45) / 0.3], width=900), 540, 770)
    g = F.gauge(clamp((t - t2 - 0.3) / 0.8), 0.78, labels=("NO", "MAYBE", "YES"), size=520)
    paste_c(im, g, 540, 1080, alpha=clamp((t - t2 - 0.3) / 0.2), scale=0.75)
    im.alpha_composite(VIG)
    return punch(im, t, t0)

# ---------------- 9 outro ----------------
def scene_out(t, k, st):
    t0 = S("out")
    if "card" not in st:
        st["card"] = F.end_card_wij(["BLS Occupational Outlook Handbook", "BLS wages, May 2025",
                                     "BLS projections 2025–2035", "Independent Electrical Contractors"])
    im = F.bg_grid(t, "noir", glow_xy=(540, 800))
    paste_c(im, F.iso_panel(t, scale=0.9).filter(ImageFilter.GaussianBlur(6)), 540, 1250, alpha=0.4)
    paste_c(im, st["card"], 540, 760, scale=0.85 + 0.15 * ease_out_back((t - t0) / 0.3), alpha=clamp((t - t0) / 0.15))
    return punch(im, t, t0)

FNS = [("hook", scene_hook), ("q", scene_q), ("ladder", scene_ladder), ("vs", scene_vs), ("train", scene_train),
       ("where", scene_where), ("outlook", scene_outlook), ("risk", scene_risk), ("verdict", scene_verdict),
       ("out", scene_out)]
for _, _f in FNS: _f.cheap_skip = True
_st = [0.0] + [S(sid) - 0.12 for sid, _ in FNS[1:]] + [TOTAL]
SCENES = [(round(_st[i], 2), round(_st[i + 1], 2), f) for i, (_, f) in enumerate(FNS)]

if __name__ == "__main__":
    cap = Captions(f"{VD}/words.json", TOTAL, size=80)
    cap.cy_override = {(0, SCENES[1][0]): 1460, (SCENES[-1][0], TOTAL): 1400, (SCENES[4][0], SCENES[5][0]): 1380}
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "preview":
        pv = {i: [round(b - 0.3, 2)] for i, (a, b, _) in enumerate(SCENES)}
        pv[0] = [1.2, round(SCENES[0][1] - 0.3, 2)]
        render(SCENES, cap, VD, preview=pv)
    else:
        render(SCENES, cap, VD, which=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
        from sk.audio import assemble
        pops = [0.15, wt("No", "hook"), wt("paid", "hook"), wt("bottom", "ladder"), wt("top", "ladder"),
                wt("more", "vs"), wt("4", "train"), wt("2,000", "train"), wt("$15", "appr"), wt("Government", "where"),
                wt("Manufacturing", "where"), wt("72,700", "outlook"), wt("Shocks", "risk"), wt("falls", "risk"),
                wt("burns", "risk"), wt("Overtime", "risk"), wt("apprentice", "verdict"), wt("physical", "verdict")]
        assemble(VD, len(SCENES), TOTAL, seed=21, pops=pops, whooshes=[a for a, _, _ in SCENES[1:]])
