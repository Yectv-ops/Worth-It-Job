"""Worth It Job motion-graphics kit: money/finance visuals drawn procedurally (no AI imagery).
All functions return RGBA PIL images; animated ones take a progress value p in 0..1 (use ease_* from core).

Backgrounds : bg_grid(t, variant)                -> animated navy gradient with finance grid + glow
Numbers     : money(v), counter_img(v, p, ...)    -> "$297,000" style text, rolling count-up
Badges      : est_badge(country, cur)             -> "USA · USD · ESTIMATES" pill (show on every data scene)
Charts      : range_bars(rows, p, ...)            -> horizontal min-max bars (startup costs)
              histogram(rows, p, hi=..., ...)     -> vertical bars with % labels (distributions)
              split_bar(total, parts, p, ...)     -> one tall bar split into stacked parts (revenue -> costs/profit)
              gauge(p_needle, labels, ...)        -> verdict meter
              checklist(items, p_list)            -> ticked list card
3D-ish props: iso_truck(t), coin(d), coin_stack(n, d), iso_box3(...)  (isometric, shaded)
End card    : end_card_wij(sources, note)
Every data scene must show est_badge() and every number must come from the sources listed in meta.json."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import core as C
from .core import (W, H, ANTON, PBLK, PXB, PSB, WHITE, NAVY, NAVY2, INK, rrect, text_img,
                   paste_c, ease_out, ease_out_back, clamp, pill)
def _a(c, k='YEL'): return getattr(C, k) if c is None else c

# ---------------- backgrounds ----------------
_BG = {}
PALETTES = {  # top colour, bottom colour, glow colour
    "navy": ((24, 38, 66), (7, 11, 22), (61, 220, 151)),
    "plum": ((52, 26, 66), (12, 8, 22), (255, 120, 170)),
    "teal": ((10, 60, 66), (4, 16, 22), (90, 230, 220)),
    "ember": ((70, 34, 20), (16, 8, 6), (255, 170, 60)),
    "noir": ((26, 26, 28), (5, 5, 6), (255, 214, 0)),
    "noir_o": ((30, 22, 16), (6, 5, 4), (255, 122, 0)),
    "noir_r": ((30, 16, 18), (6, 4, 5), (255, 72, 72)),
}
def bg_grid(t, variant="navy", grid=True, glow_xy=(540, 760)):
    key = (variant, grid)
    if key not in _BG:
        top, bot, _ = PALETTES[variant]
        y = np.linspace(0, 1, H)[:, None, None]
        a = np.array(top) * (1 - y) + np.array(bot) * y
        im = Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8)).convert("RGBA")
        if grid:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
            for x in range(0, W + 1, 90): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 14), width=2)
            for yy in range(0, H + 1, 90): d.line([(0, yy), (W, yy)], fill=(255, 255, 255, 14), width=2)
            im.alpha_composite(g)
        _BG[key] = im
    im = _BG[key].copy()
    gc = PALETTES[variant][2]
    gl = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    gx = glow_xy[0] / 4 + 18 * math.sin(t * 0.7); gy = glow_xy[1] / 4 + 14 * math.cos(t * 0.5)
    ImageDraw.Draw(gl).ellipse([gx - 110, gy - 110, gx + 110, gy + 110], fill=gc + (60,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BILINEAR))
    return im

# ---------------- numbers ----------------
def money(v, short=False):
    if short:
        if v >= 1e6: return f"${v / 1e6:.1f}M"
        if v >= 1e3: return f"${v / 1e3:.0f}K"
    return f"${v:,.0f}"
def counter_img(v, p, size=170, color=None, short=False, prefix="", suffix=""):
    color = _a(color)
    """Count-up from 0 to v at progress p (eased). Width is fixed to the final string to avoid jitter."""
    cur = v * ease_out(p)
    s = prefix + money(cur, short) + suffix
    return text_img(s, ANTON(size), fill=color, stroke=10)

def est_badge(country="USA", cur="USD", extra="ESTIMATES"):
    return pill(f"{country}  ·  {cur}  ·  {extra}", PXB(32), bg=(255, 255, 255, 34), fg=(220, 235, 230), padx=26, pady=10)

# ---------------- charts ----------------
def _label(d, xy, txt, f, fill=WHITE, anchor="la"):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)

def range_bars(rows, p, vmax, width=920, row_h=150, color=None, title=None, ps=None):
    color = _a(color)
    """rows: [(label, lo, hi, text)] ; each row animates in sequence over p. Draws a faint full track,
    a solid bar to lo and a striped extension lo->hi."""
    n = len(rows); top = 90 if title else 0
    im = Image.new("RGBA", (width, top + n * row_h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if title: _label(d, (0, 10), title, PXB(44), (200, 215, 225))
    bw = width - 20
    for i, (lab, lo, hi, txt) in enumerate(rows):
        q = clamp(ps[i]) if ps is not None else clamp(p * n - i)
        if q <= 0: continue
        y = top + i * row_h
        _label(d, (0, y), lab, PXB(46), WHITE)
        tb = PXB(44); tw = tb.getlength(txt)
        d.text((width - tw, y + 2), txt, font=tb, fill=color)
        by = y + 70; bh = 46
        d.rounded_rectangle([0, by, bw, by + bh], 23, fill=(255, 255, 255, 30))
        e = ease_out(q)
        xl = bw * lo / vmax * e; xh = bw * hi / vmax * e
        if xh > 10:
            st = Image.new("RGBA", (int(xh) + 1, bh), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([0, 0, int(xh), bh - 1], 23, fill=color + (110,))
            for k in range(-bh, int(xh), 22): sd.line([(k, bh), (k + bh, 0)], fill=color + (200,), width=7)
            m = Image.new("L", st.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, int(xh), bh - 1], 23, fill=255)
            st.putalpha(Image.fromarray(np.minimum(np.array(st.split()[3]), np.array(m))))
            im.alpha_composite(st, (0, by))
        if xl > 10: d.rounded_rectangle([0, by, xl, by + bh], 23, fill=color + (255,))
    return im

def histogram(rows, p, hi=(), width=940, height=760, color=(120, 140, 170), hcolor=None, vmax=None, hi_p=1.0):
    hcolor = _a(hcolor)
    """rows: [(label, value, value_text)]; hi: indices to highlight. Bars rise left->right."""
    n = len(rows); vmax = vmax or max(v for _, v, _ in rows) * 1.15
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    base = height - 110; gap = 26; bw = (width - gap * (n - 1)) / n
    d.line([(0, base + 4), (width, base + 4)], fill=(255, 255, 255, 90), width=4)
    for i, (lab, v, vt) in enumerate(rows):
        q = ease_out_back(clamp(p * (n + 1) - i * 1.0), 1.2)
        x0 = i * (bw + gap); h = (base - 70) * v / vmax * q
        c = tuple(int(a + (b - a) * clamp(hi_p)) for a, b in zip(color, hcolor)) if i in hi else color
        if h > 2:
            d.rounded_rectangle([x0, base - h, x0 + bw, base], 18, fill=c + (255,))
            d.rectangle([x0, base - min(h, 18), x0 + bw, base], fill=c + (255,))
            if h > 20: d.rounded_rectangle([x0 + 8, base - h + 8, x0 + 22, base - 8], 7, fill=(255, 255, 255, 60))
            f = PXB(40); d.text((x0 + bw / 2, base - h - 12), vt, font=f, fill=WHITE, anchor="mb")
        lf = PSB(28)
        for li, ln in enumerate(lab.split("\n")):
            d.text((x0 + bw / 2, base + 22 + li * 34), ln, font=lf, fill=(200, 210, 225), anchor="ma")
    return im

def split_bar(parts, p, width=360, height=1000, label_w=520):
    """parts: [(label, share 0..1, color, text[, label_dy])] from top to bottom. The column fills downwards from the
    top, each part revealing in turn; labels slide in on the right. label_dy nudges a label (small adjacent parts)."""
    im = Image.new("RGBA", (width + label_w, height + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, width, height], 30, fill=(255, 255, 255, 22))
    y = 0; n = len(parts)
    for i, pt in enumerate(parts):
        lab, sh, col, txt = pt[:4]; ldy = pt[4] if len(pt) > 4 else 0
        q = ease_out(clamp(p * n - i))
        h = height * sh
        if q > 0:
            hh = max(6, h * q)
            d.rounded_rectangle([0, y, width, y + hh], 30 if sh > 0.1 else 8, fill=col + (255,))
            a = int(255 * q)
            cy = (y + h / 2 if sh > 0.1 else y + h / 2 + 10) + ldy
            d.line([(width + 10, cy), (width + 50, cy)], fill=col + (a,), width=5)
            d.text((width + 64, cy - 8), txt, font=ANTON(76 if sh < 0.5 else 70), fill=col + (a,), anchor="ls")
            d.text((width + 66, cy + 6), lab, font=PXB(36), fill=(230, 235, 240, a), anchor="lt")
        y += h
    return im

def gauge(p, needle_to, labels=("NO", "MAYBE", "YES"), cols=None, size=760):
    cols = cols or (C.RED, C.GOLD, C.YEL)
    """Half-circle meter; needle_to in 0..1 (0 = far left)."""
    S = size; im = Image.new("RGBA", (S + 200, S // 2 + 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, r = S / 2 + 100, S / 2 + 140, S / 2 - 30
    n = len(cols)
    for i, c in enumerate(cols):
        a0 = 180 + 180 * i / n; a1 = 180 + 180 * (i + 1) / n
        d.arc([cx - r, cy - r, cx + r, cy + r], a0 + 1.5, a1 - 1.5, fill=c, width=70)
        am = math.radians((a0 + a1) / 2)
        lx, ly = cx + math.cos(am) * (r + 20), cy + math.sin(am) * (r + 20) - 40
        d.text((lx, ly), labels[i], font=PXB(40), fill=c, anchor="mb")
    ang = math.radians(180 + 180 * needle_to * ease_out_back(p, 2.2))
    L = r - 50
    tip = (cx + math.cos(ang) * L, cy + math.sin(ang) * L)
    pr = (math.cos(ang + math.pi / 2) * 18, math.sin(ang + math.pi / 2) * 18)
    d.polygon([(cx + pr[0], cy + pr[1]), tip, (cx - pr[0], cy - pr[1])], fill=WHITE)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=WHITE); d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=INK)
    return im

def checklist(items, ps, width=900, color=None):
    color = _a(color)
    """items: list of strings; ps: list of progress values per item."""
    rh = 118; im = Image.new("RGBA", (width, rh * len(items)), (0, 0, 0, 0))
    for i, (txt, q) in enumerate(zip(items, ps)):
        if q <= 0: continue
        row = Image.new("RGBA", (width, rh - 18), (0, 0, 0, 0)); d = ImageDraw.Draw(row)
        d.rounded_rectangle([0, 0, width - 1, rh - 19], 30, fill=(255, 255, 255, 235))
        d.ellipse([20, 14, 92, 86], fill=color)
        d.line([(38, 52), (52, 66), (76, 34)], fill=INK, width=10, joint="curve")
        f = PXB(46)
        while f.getlength(txt) > width - 140 and f.size > 28: f = PXB(f.size - 2)
        d.text((118, 50), txt, font=f, fill=INK, anchor="lm")
        s = 0.7 + 0.3 * ease_out_back(q)
        r2 = row.resize((int(width * s), int((rh - 18) * s)))
        a = r2.split()[3].point(lambda v: int(v * clamp(q * 3))); r2.putalpha(a)
        im.alpha_composite(r2, ((width - r2.width) // 2, i * rh + ((rh - 18) - r2.height) // 2))
    return im

# ---------------- isometric 3D props ----------------
def _shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c[:3])
def iso_box3(d, ox, oy, w, dpt, h, col, k=0.5):
    """Isometric box: base origin (ox,oy) is the FRONT-bottom corner. w along +x (right-down), dpt along -x (left-down)."""
    cx, sx = math.cos(math.radians(30)), math.sin(math.radians(30))
    def P(x, y, z): return (ox + (x - y) * cx, oy + (x + y) * sx - z)
    top = [P(0, 0, h), P(w, 0, h), P(w, dpt, h), P(0, dpt, h)]
    d.polygon([P(0, dpt, 0), P(w, dpt, 0), P(w, dpt, h), P(0, dpt, h)], fill=_shade(col, 0.78))  # front-left
    d.polygon([P(w, 0, 0), P(w, dpt, 0), P(w, dpt, h), P(w, 0, h)], fill=_shade(col, 0.6))       # front-right
    d.polygon(top, fill=_shade(col, 1.05))
    return P

_TC = {}
def iso_truck(t=0.0, body=(245, 245, 240), accent=None, scale=1.0, open_window=1.0):
    accent = _a(accent)
    """Cached wrapper: animation loops every 50 frames (steam period), so frames are reused across scenes."""
    key = (int(round(t * 30)) % 50, round(scale, 3), body, accent, round(open_window, 2))
    if key not in _TC:
        if len(_TC) > 400: _TC.clear()
        _TC[key] = _iso_truck((key[0]) / 30.0, body, accent, scale, open_window)
    return _TC[key]

def _iso_truck(t=0.0, body=(245, 245, 240), accent=None, scale=1.0, open_window=1.0):
    accent = _a(accent)
    """Shaded isometric food truck (own design, no brand). Returns ~900x760 RGBA. open_window 0..1 lifts the awning."""
    S = 3; Wd, Ht = 1500 * S, 1400 * S
    im = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, sx = math.cos(math.radians(30)), math.sin(math.radians(30))
    ox, oy = 700 * S, 700 * S
    L, D, Hb = 560 * S / 1.0, 260 * S, 300 * S
    def P(x, y, z): return (ox + (x - y) * cx * 0.92 - 120 * S, oy + (x + y) * sx * 0.92 - z - 60 * S)
    # ground shadow
    sh = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([P(-40 * S, -40 * S, -60 * S), P(L + 210 * S, -40 * S, -60 * S), P(L + 210 * S, D + 40 * S, -60 * S), P(-40 * S, D + 40 * S, -60 * S)], fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14 * S))); d = ImageDraw.Draw(im)
    z0 = 0
    # body box (side facing viewer is y = D plane, front of truck at x = L)
    def face(pts, c): d.polygon(pts, fill=c)
    side = [P(0, D, z0), P(L, D, z0), P(L, D, z0 + Hb), P(0, D, z0 + Hb)]
    face(side, _shade(body, 0.92))
    face([P(L, 0, z0), P(L, D, z0), P(L, D, z0 + Hb), P(L, 0, z0 + Hb)], _shade(body, 0.7))
    face([P(0, 0, z0 + Hb), P(L, 0, z0 + Hb), P(L, D, z0 + Hb), P(0, D, z0 + Hb)], _shade(body, 1.0))
    # accent stripe along the bottom of the side
    face([P(0, D, z0), P(L, D, z0), P(L, D, z0 + 46 * S), P(0, D, z0 + 46 * S)], accent)
    # cab
    CL = 190 * S; Hc = 220 * S
    face([P(L, D, z0), P(L + CL, D, z0), P(L + CL, D, z0 + Hc * 0.62), P(L + CL * 0.55, D, z0 + Hc), P(L, D, z0 + Hc)], _shade(body, 0.86))
    face([P(L + CL, 0, z0), P(L + CL, D, z0), P(L + CL, D, z0 + Hc * 0.62), P(L + CL, 0, z0 + Hc * 0.62)], _shade(body, 0.66))
    face([P(L + CL * 0.55, 0, z0 + Hc), P(L + CL, 0, z0 + Hc * 0.62), P(L + CL, D, z0 + Hc * 0.62), P(L + CL * 0.55, D, z0 + Hc)], (120, 170, 210))
    face([P(L, 0, z0 + Hc), P(L + CL * 0.55, 0, z0 + Hc), P(L + CL * 0.55, D, z0 + Hc), P(L, D, z0 + Hc)], _shade(body, 0.98))
    # cab side window
    face([P(L + 30 * S, D, z0 + 120 * S), P(L + CL * 0.5, D, z0 + 120 * S), P(L + CL * 0.52, D, z0 + 200 * S), P(L + 30 * S, D, z0 + 200 * S)], (90, 140, 190))
    face([P(L + CL, 20 * S, z0 + 40 * S), P(L + CL, 70 * S, z0 + 40 * S), P(L + CL, 70 * S, z0 + 80 * S), P(L + CL, 20 * S, z0 + 80 * S)], (255, 240, 180))
    # serving window (dark interior with warm light)
    wx0, wx1, wz0, wz1 = 70 * S, 420 * S, 120 * S, 250 * S
    face([P(wx0, D, wz0), P(wx1, D, wz0), P(wx1, D, wz1), P(wx0, D, wz1)], (40, 30, 30))
    face([P(wx0 + 10 * S, D, wz0 + 10 * S), P(wx1 - 10 * S, D, wz0 + 10 * S), P(wx1 - 10 * S, D, wz1 - 40 * S), P(wx0 + 10 * S, D, wz1 - 40 * S)], (255, 196, 110))
    # little hanging lights
    for k in range(7):
        x = wx0 + (wx1 - wx0) * (k + 0.5) / 7; pp = P(x, D, wz1 - 18 * S)
        b = 0.75 + 0.25 * math.sin(t * 6 + k)
        d.ellipse([pp[0] - 7 * S, pp[1] - 7 * S, pp[0] + 7 * S, pp[1] + 7 * S], fill=(255, int(230 * b), int(140 * b)))
    # counter shelf
    face([P(wx0 - 10 * S, D, wz0), P(wx1 + 10 * S, D, wz0), P(wx1 + 10 * S, D + 50 * S, wz0), P(wx0 - 10 * S, D + 50 * S, wz0)], _shade(accent, 0.85))
    # awning (lifts with open_window), striped
    lift = 70 * S * open_window
    a0, a1 = P(wx0 - 20 * S, D, wz1 + 10 * S), P(wx1 + 20 * S, D, wz1 + 10 * S)
    b1, b0 = P(wx1 + 20 * S, D + 30 * S + lift, wz1 + 10 * S - 20 * S + lift * 0.3), P(wx0 - 20 * S, D + 30 * S + lift, wz1 + 10 * S - 20 * S + lift * 0.3)
    n = 8
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        lerp = lambda A, B, f: (A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f)
        face([lerp(a0, a1, f0), lerp(a0, a1, f1), lerp(b0, b1, f1), lerp(b0, b1, f0)], accent if k % 2 == 0 else (255, 255, 255))
    # menu board + logo circle on the side
    face([P(450 * S, D, 120 * S), P(530 * S, D, 120 * S), P(530 * S, D, 250 * S), P(450 * S, D, 250 * S)], (30, 34, 40))
    for k in range(4):
        y = 225 * S - k * 28 * S
        d.line([P(462 * S, D, y), P(518 * S, D, y)], fill=(240, 240, 240), width=4 * S)
    # wheels
    for wxp in (110 * S, L + CL * 0.55):
        c = P(wxp, D, z0 + 0)
        r = 62 * S
        d.ellipse([c[0] - r * 0.86, c[1] - r, c[0] + r * 0.86, c[1] + r], fill=(26, 26, 30))
        d.ellipse([c[0] - r * 0.45, c[1] - r * 0.52, c[0] + r * 0.45, c[1] + r * 0.52], fill=(150, 155, 165))
        ang = t * 3
        d.line([(c[0] + math.cos(ang) * r * 0.4, c[1] + math.sin(ang) * r * 0.46), (c[0] - math.cos(ang) * r * 0.4, c[1] - math.sin(ang) * r * 0.46)], fill=(90, 95, 105), width=5 * S)
    # roof vent + steam puffs
    v = P(140 * S, D * 0.5, z0 + Hb)
    d.rectangle([v[0] - 30 * S, v[1] - 50 * S, v[0] + 30 * S, v[1]], fill=(180, 184, 190))
    for k in range(4):
        ph = (t * 0.6 + k / 4) % 1
        yy = v[1] - 60 * S - ph * 200 * S; rr = (20 + 40 * ph) * S
        d.ellipse([v[0] - rr + math.sin(ph * 6 + k) * 20 * S, yy - rr, v[0] + rr + math.sin(ph * 6 + k) * 20 * S, yy + rr], fill=(255, 255, 255, int(120 * (1 - ph))))
    if "bb" not in _TRUCK_BB:
        b = im.getbbox(); _TRUCK_BB["bb"] = (max(0, b[0] - 40 * S), max(0, b[1] - 260 * S), min(Wd, b[2] + 40 * S), min(Ht, b[3] + 20 * S))
    bb = _TRUCK_BB["bb"]
    im = im.crop(bb)
    return im.resize((int(im.width / S * 0.62 * scale), int(im.height / S * 0.62 * scale)), Image.LANCZOS)
_TRUCK_BB = {}

def coin(d=140, col=(255, 200, 70)):
    S = d * 3; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.ellipse([S * 0.06, S * 0.16, S * 0.94, S * 0.94], fill=_shade(col, 0.62))
    dr.ellipse([S * 0.06, S * 0.06, S * 0.94, S * 0.84], fill=col)
    dr.ellipse([S * 0.16, S * 0.14, S * 0.84, S * 0.76], outline=_shade(col, 0.75), width=int(S * 0.03))
    f = ANTON(int(S * 0.5)); dr.text((S * 0.5, S * 0.45), "$", font=f, fill=_shade(col, 0.7), anchor="mm")
    dr.ellipse([S * 0.24, S * 0.16, S * 0.42, S * 0.28], fill=(255, 255, 255, 120))
    return im.resize((d, d), Image.LANCZOS)

def coin_stack(n, d=160, col=(255, 200, 70)):
    S = d; hh = int(S * 0.16); im = Image.new("RGBA", (S, S + hh * n), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for k in range(n):
        y = S * 0.0 + hh * (n - k)
        dr.ellipse([0, y, S, y + S * 0.42], fill=_shade(col, 0.6))
        dr.rectangle([0, y + S * 0.21 - hh, S, y + S * 0.21], fill=_shade(col, 0.72))
        dr.ellipse([0, y - hh, S, y - hh + S * 0.42], fill=col)
        dr.ellipse([S * 0.18, y - hh + S * 0.07, S * 0.82, y - hh + S * 0.35], outline=_shade(col, 0.8), width=3)
    return im

# ---------------- end card ----------------
def end_card_wij(sources, note="Estimates only, not a guarantee of income.", follow="Follow for more jobs, decoded"):
    """sources: list of short source names (max 4). Card 900x740."""
    card = Image.new("RGBA", (900, 740), (0, 0, 0, 0))
    sh = rrect((880, 720), 44, (0, 0, 0, 150)).filter(ImageFilter.GaussianBlur(12)); card.alpha_composite(sh, (12, 16))
    card.alpha_composite(rrect((880, 720), 44, (250, 252, 250, 250)))
    d = ImageDraw.Draw(card)
    d.text((60, 52), "SOURCES", font=PXB(34), fill=(120, 120, 120))
    for i, s in enumerate(sources[:4]):
        f = PXB(40)
        while f.getlength(s) > 760 and f.size > 26: f = PXB(f.size - 2)
        d.ellipse([60, 122 + i * 66, 76, 138 + i * 66], fill=C.YEL)
        d.text((96, 130 + i * 66), s, font=f, fill=INK, anchor="lm")
    d.rounded_rectangle([40, 410, 840, 500], 26, fill=(255, 236, 228))
    f = PSB(32)
    while f.getlength(note) > 760 and f.size > 22: f = PSB(f.size - 2)
    d.text((440, 455), note, font=f, fill=(170, 50, 50), anchor="mm")
    d.line([(60, 540), (840, 540)], fill=(220, 225, 222), width=3)
    card.alpha_composite(coin(120), (60, 570))
    d.text((205, 568), "WORTH IT JOB", font=ANTON(80), fill=INK)
    d.text((207, 660), follow, font=PSB(34), fill=(110, 110, 110))
    return card

# ---------------- more charts (added for 001 v2) ----------------
def receipt(rows, ps, total=None, total_p=0.0, width=900, title="MONTHLY BILLS"):
    """Paper receipt that prints line by line. rows: [(label, amount_text)], ps: per-row progress."""
    rh = 92; head = 130; foot = 150 if total else 30
    Hh = head + rh * len(rows) + foot
    im = Image.new("RGBA", (width + 40, Hh + 60), (0, 0, 0, 0))
    paper = Image.new("RGBA", (width, Hh), (248, 246, 238, 255)); d = ImageDraw.Draw(paper)
    for x in range(0, width, 24):  # zig-zag torn bottom
        d.polygon([(x, Hh), (x + 12, Hh - 14), (x + 24, Hh)], fill=(0, 0, 0, 0))
    d.text((width / 2, 62), title, font=ANTON(64), fill=INK, anchor="mm")
    d.line([(36, 112), (width - 36, 112)], fill=(150, 150, 150), width=3)
    for i, ((lab, amt), q) in enumerate(zip(rows, ps)):
        if q <= 0: continue
        a = int(255 * clamp(q * 2)); y = head + i * rh + 40
        d.text((40, y), lab, font=PXB(38), fill=(30, 30, 30, a), anchor="lm")
        d.text((width - 40, y), amt, font=ANTON(56), fill=(30, 30, 30, a), anchor="rm")
        for x in range(40, width - 40, 16): d.point((x, y + 40), fill=(170, 170, 170, a))
    if total and total_p > 0:
        y = head + rh * len(rows) + 60; a = int(255 * clamp(total_p * 2))
        d.rectangle([24, y - 48, width - 24, y + 52], fill=C.YEL + (a,))
        d.text((44, y), total[0], font=PXB(44), fill=(20, 20, 20, a), anchor="lm")
        d.text((width - 44, y), total[1], font=ANTON(64), fill=(20, 20, 20, a), anchor="rm")
    # reveal from top (printing)
    vis = int(Hh * clamp(max([0.25] + [min(1, (head + (i + 1) * rh) / Hh) for i, q in enumerate(ps) if q > 0]) + (0.2 if total_p > 0 else 0)))
    m = Image.new("L", paper.size, 0); ImageDraw.Draw(m).rectangle([0, 0, width, vis], fill=255)
    paper.putalpha(Image.fromarray(np.minimum(np.array(paper.split()[3]), np.array(m))))
    sh = Image.new("RGBA", paper.size, (0, 0, 0, 0)); sh.putalpha(paper.split()[3].point(lambda v: int(v * 0.6)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (26, 30))
    im.alpha_composite(paper, (20, 20))
    return im

def waffle(groups, p, cell=74, gap=8, cols=10):
    """100-cell grid ($1 per cell). groups: [(n_cells, colour)] filled in order; p 0..1 fills cells progressively."""
    n = sum(g[0] for g in groups); S = cols * cell + (cols - 1) * gap
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    colours = []
    for k, c in groups: colours += [c] * k
    shown = p * n
    for i in range(100):
        r, cidx = divmod(i, cols); x = cidx * (cell + gap); y = r * (cell + gap)
        if i < len(colours) and i < shown:
            q = clamp(shown - i); s = 0.6 + 0.4 * ease_out_back(q)
            c = colours[i]; inset = cell * (1 - s) / 2
            d.rounded_rectangle([x + inset, y + inset, x + cell - inset, y + cell - inset], 12, fill=c + (255,))
        else:
            d.rounded_rectangle([x, y, x + cell, y + cell], 12, fill=(255, 255, 255, 26))
    return im

def year_timeline(markers, p, years=20, width=940):
    """Horizontal 0..years axis; markers: [(year, label, colour, appear_p)] drop in as p passes appear_p."""
    Hh = 360; im = Image.new("RGBA", (width, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y0 = 230; L = width - 60; x0 = 30
    d.rounded_rectangle([x0, y0 - 10, x0 + L * ease_out(p), y0 + 10], 10, fill=(255, 255, 255, 200))
    for yr in range(0, years + 1, 5):
        x = x0 + L * yr / years
        if yr / years <= ease_out(p) + 1e-6:
            d.line([(x, y0 + 14), (x, y0 + 40)], fill=(220, 220, 220), width=5)
            d.text((x, y0 + 50), f"{yr}y", font=PXB(34), fill=(220, 220, 220), anchor="ma")
    for yr, lab, col, ap in markers:
        q = clamp((p - ap) / 0.15)
        if q <= 0: continue
        x = x0 + L * yr / years; drop = (1 - ease_out_back(q)) * 80
        d.ellipse([x - 22, y0 - 22 - drop, x + 22, y0 + 22 - drop], fill=col)
        d.text((x, y0 - 50 - drop), lab, font=ANTON(64), fill=col, anchor="mb")
    return im

def versus_bars(rows, p, vmax, width=900, row_h=190):
    """rows: [(label, value, value_text, colour)] -> thick horizontal bars, each grows in turn."""
    im = Image.new("RGBA", (width, row_h * len(rows)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = len(rows)
    for i, (lab, v, vt, col) in enumerate(rows):
        q = ease_out(clamp(p * n - i))
        if q <= 0: continue
        y = i * row_h
        d.text((0, y + 8), lab, font=PXB(42), fill=WHITE)
        w = (width - 10) * v / vmax * q
        d.rounded_rectangle([0, y + 70, max(40, w), y + 150], 26, fill=col)
        d.text((max(40, w) - 20 if w > 260 else max(40, w) + 20, y + 110), vt, font=ANTON(62),
               fill=INK if w > 260 else col, anchor="rm" if w > 260 else "lm")
    return im

# ---------------- props added for 002 electrician / 003 vending (2026-12-03) ----------------
def _face_quad(P, dpt, x0, x1, z0, z1):
    """Rectangle on the front-left face (y = dpt) of an iso_box3, x in 0..w, z in 0..h."""
    return [P(x0, dpt, z0), P(x1, dpt, z0), P(x1, dpt, z1), P(x0, dpt, z1)]

def bolt(d=160, col=None):
    """Lightning-bolt icon (electricity), d px tall."""
    col = _a(col); S = d * 3; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    pts = [(0.58, 0.02), (0.18, 0.56), (0.45, 0.56), (0.36, 0.98), (0.82, 0.40), (0.54, 0.40), (0.70, 0.02)]
    dr.polygon([(x * S + 10, y * S + 14) for x, y in pts], fill=(0, 0, 0, 120))
    dr.polygon([(x * S, y * S) for x, y in pts], fill=col, outline=_shade(col, 0.6), width=int(S * 0.02))
    return im.resize((d, d), Image.LANCZOS)

_PC = {}
def iso_panel(t=0.0, scale=1.0, door=1.0):
    """Isometric electrical breaker panel (own design): grey box, open front, two rows of breakers with
    status LEDs that blink; a spark flickers at the main breaker. Cached per frame (loops every 24 frames)."""
    key = (int(round(t * 30)) % 24, round(scale, 3), round(door, 2))
    if key in _PC: return _PC[key]
    if len(_PC) > 300: _PC.clear()
    tt = key[0] / 30.0
    S = 3; im = Image.new("RGBA", (900 * S, 1100 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dpt, depth, h = 440 * S, 120 * S, 640 * S
    ox, oy = 250 * S, 900 * S
    P = iso_box3(d, ox, oy, dpt, depth, h, (150, 156, 166))
    def Q(y, z): return P(y, depth, z)
    d.polygon([Q(0.06 * dpt, 0.05 * h), Q(0.94 * dpt, 0.05 * h), Q(0.94 * dpt, 0.95 * h), Q(0.06 * dpt, 0.95 * h)],
              fill=(38, 40, 48))
    for col_i in range(2):
        for r in range(6):
            y0 = (0.14 + col_i * 0.42) * dpt; y1 = y0 + 0.30 * dpt
            z1 = (0.80 - r * 0.12) * h; z0 = z1 - 0.08 * h
            d.polygon([Q(y0, z0), Q(y1, z0), Q(y1, z1), Q(y0, z1)], fill=(220, 222, 226))
            d.polygon([Q(y0 + 0.10 * dpt, z0 + 0.02 * h), Q(y0 + 0.20 * dpt, z0 + 0.02 * h),
                       Q(y0 + 0.20 * dpt, z1 - 0.02 * h), Q(y0 + 0.10 * dpt, z1 - 0.02 * h)], fill=(60, 62, 70))
            on = (r * 7 + col_i * 3 + int(tt * 10)) % 5 != 0
            lx, ly = Q(y1 - 0.04 * dpt, (z0 + z1) / 2)
            c = (61, 220, 151) if on else (255, 72, 72)
            d.ellipse([lx - 9 * S, ly - 9 * S, lx + 9 * S, ly + 9 * S], fill=c)
    d.polygon([Q(0.14 * dpt, 0.86 * h), Q(0.86 * dpt, 0.86 * h), Q(0.86 * dpt, 0.92 * h), Q(0.14 * dpt, 0.92 * h)],
              fill=C.YEL)
    # spark
    sx, sy = Q(0.5 * dpt, 0.89 * h)
    if key[0] % 8 < 3:
        for k in range(7):
            a = k * 2 * math.pi / 7 + tt * 9; L = (40 + 30 * ((k + key[0]) % 3)) * S
            d.line([(sx, sy), (sx + math.cos(a) * L, sy + math.sin(a) * L)], fill=(255, 245, 160), width=5 * S)
    bb = im.getbbox(); im = im.crop(bb)
    out = im.resize((int(im.width / S * 0.9 * scale), int(im.height / S * 0.9 * scale)), Image.LANCZOS)
    _PC[key] = out
    return out

_VC = {}
def iso_vending(t=0.0, scale=1.0, body=None, drop=-1.0):
    """Isometric snack vending machine (own design, no brand): coloured cabinet, glass front with 5 rows of snacks,
    keypad + card reader on the side column, glowing top sign. drop in 0..1 animates one snack falling (or -1 = none).
    Cached per (frame%30, scale, drop)."""
    body = body or C.GOLD
    key = (int(round(t * 30)) % 30, round(scale, 3), body, round(drop, 2))
    if key in _VC: return _VC[key]
    if len(_VC) > 300: _VC.clear()
    tt = key[0] / 30.0
    S = 3; im = Image.new("RGBA", (1000 * S, 1300 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dpt, depth, h = 520 * S, 230 * S, 900 * S   # dpt = width of the front (visible left) face
    ox, oy = 300 * S, 1000 * S
    P = iso_box3(d, ox, oy, dpt, depth, h, body)
    def Q(y, z): return P(y, depth, z)   # front face (plane y = depth); y runs 0..dpt left -> right on screen
    # glass window
    gy0, gy1, gz0, gz1 = 0.05 * dpt, 0.70 * dpt, 0.30 * h, 0.95 * h
    d.polygon([Q(gy0, gz0), Q(gy1, gz0), Q(gy1, gz1), Q(gy0, gz1)], fill=(24, 30, 40))
    snack_cols = [(255, 72, 72), (61, 160, 255), (255, 214, 0), (61, 220, 151), (255, 122, 0), (200, 120, 255)]
    for r in range(5):
        z0 = gz0 + 0.03 * h + r * 0.125 * h
        d.polygon([Q(gy0, z0), Q(gy1, z0), Q(gy1, z0 + 0.012 * h), Q(gy0, z0 + 0.012 * h)], fill=(160, 166, 176))
        for c in range(5):
            y0 = gy0 + 0.02 * dpt + c * 0.128 * dpt; y1 = y0 + 0.10 * dpt
            col = snack_cols[(r * 2 + c) % len(snack_cols)]
            d.polygon([Q(y0, z0 + 0.014 * h), Q(y1, z0 + 0.014 * h), Q(y1, z0 + 0.10 * h), Q(y0, z0 + 0.10 * h)],
                      fill=col)
    # falling snack
    if 0 <= drop <= 1:
        zz = gz0 + 0.3 * h - 0.28 * h * ease_out(drop) ** 2
        y0 = gy0 + 0.3 * dpt
        d.polygon([Q(y0, zz), Q(y0 + 0.1 * dpt, zz), Q(y0 + 0.1 * dpt, zz + 0.08 * h), Q(y0, zz + 0.08 * h)],
                  fill=(255, 214, 0))
    # pickup slot
    d.polygon([Q(0.08 * dpt, 0.08 * h), Q(0.66 * dpt, 0.08 * h), Q(0.66 * dpt, 0.20 * h), Q(0.08 * dpt, 0.20 * h)],
              fill=(15, 15, 18))
    # side column: screen, keypad, card reader
    d.polygon([Q(0.75 * dpt, 0.80 * h), Q(0.95 * dpt, 0.80 * h), Q(0.95 * dpt, 0.90 * h), Q(0.75 * dpt, 0.90 * h)],
              fill=(61, 220, 151) if key[0] % 20 < 14 else (30, 120, 90))
    for r in range(4):
        for c in range(3):
            y0 = 0.77 * dpt + c * 0.06 * dpt; z1 = 0.74 * h - r * 0.05 * h
            d.polygon([Q(y0, z1 - 0.035 * h), Q(y0 + 0.045 * dpt, z1 - 0.035 * h), Q(y0 + 0.045 * dpt, z1),
                       Q(y0, z1)], fill=(230, 230, 235))
    d.polygon([Q(0.78 * dpt, 0.36 * h), Q(0.92 * dpt, 0.36 * h), Q(0.92 * dpt, 0.50 * h), Q(0.78 * dpt, 0.50 * h)],
              fill=(30, 30, 36))
    d.polygon([Q(0.80 * dpt, 0.44 * h), Q(0.90 * dpt, 0.44 * h), Q(0.90 * dpt, 0.47 * h), Q(0.80 * dpt, 0.47 * h)],
              fill=(61, 160, 255))
    # top sign glow
    d.polygon([Q(0.05 * dpt, 0.965 * h), Q(0.95 * dpt, 0.965 * h), Q(0.95 * dpt, 0.995 * h), Q(0.05 * dpt, 0.995 * h)],
              fill=(255, 255, 255, 200 + int(55 * math.sin(tt * 2 * math.pi))))
    bb = im.getbbox(); im = im.crop(bb)
    out = im.resize((int(im.width / S * 0.85 * scale), int(im.height / S * 0.85 * scale)), Image.LANCZOS)
    _VC[key] = out
    return out

# ---------------- props added for 004 air traffic controller / 005 laundromat (2026-12-04) ----------------
_TW = {}
def iso_tower(t=0.0, scale=1.0, beacon=True):
    """Isometric airport control tower (own design): concrete shaft, wide glass cab with tinted slanted panes and
    mullions, catwalk, roof antenna with a blinking red beacon and a rotating radar bar. Cached per frame%30."""
    key = (int(round(t * 30)) % 30, round(scale, 3), beacon)
    if key in _TW: return _TW[key]
    if len(_TW) > 200: _TW.clear()
    tt = key[0] / 30.0
    S = 3; im = Image.new("RGBA", (900 * S, 1500 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # shadow
    d.ellipse([170 * S, 1280 * S, 640 * S, 1420 * S], fill=(0, 0, 0, 110))
    # shaft
    P = iso_box3(d, 410 * S, 1360 * S, 150 * S, 150 * S, 760 * S, (205, 208, 214))
    for k in range(1, 7):   # floor bands
        z = k * 108 * S
        d.line([P(0, 150 * S, z), P(150 * S, 150 * S, z)], fill=(150, 154, 162), width=3 * S)
        d.line([P(150 * S, 0, z), P(150 * S, 150 * S, z)], fill=(130, 134, 142), width=3 * S)
    # catwalk slab
    oz = 760 * S
    Pc = iso_box3(d, 410 * S, 1360 * S - oz + 75 * S, 300 * S, 300 * S, 26 * S, (90, 94, 104))
    # cab (glass)
    def Pg(x, y, z): return Pc(x - 75 * S, y - 75 * S, z)
    base = 1360 * S - oz
    G = iso_box3(d, 410 * S + 0, base - 26 * S + 75 * S - 75 * S * 0, 1, 1, 1, (0, 0, 0))  # helper origin only
    cab = iso_box3(d, 410 * S, base - 26 * S + 75 * S, 260 * S, 260 * S, 170 * S, (40, 52, 70))
    # glass panes on both visible faces
    for f in range(2):
        for i in range(5):
            a0 = 12 * S + i * 49 * S; a1 = a0 + 40 * S
            if f == 0:
                q = [cab(a0, 260 * S, 18 * S), cab(a1, 260 * S, 18 * S), cab(a1, 260 * S, 150 * S), cab(a0, 260 * S, 150 * S)]
                col = (70, 150, 210) if (i + key[0] // 6) % 5 else (150, 210, 250)
            else:
                q = [cab(260 * S, a0, 18 * S), cab(260 * S, a1, 18 * S), cab(260 * S, a1, 150 * S), cab(260 * S, a0, 150 * S)]
                col = (50, 115, 170)
            d.polygon(q, fill=col)
            # reflection streak
            d.line([q[0], q[2]], fill=(255, 255, 255, 60), width=4 * S)
    # roof
    roof = iso_box3(d, 410 * S, base - 26 * S + 75 * S - 170 * S + 0, 1, 1, 1, (0, 0, 0))
    rp = iso_box3(d, 410 * S, base - 26 * S + 75 * S - 170 * S, 280 * S, 280 * S, 22 * S, (230, 232, 236))
    # antenna + beacon
    ax, ay = rp(140 * S, 140 * S, 22 * S)
    d.line([(ax, ay), (ax, ay - 170 * S)], fill=(200, 200, 205), width=8 * S)
    # radar bar rotating
    ang = tt * 2 * math.pi
    rx, ry = math.cos(ang) * 70 * S, math.sin(ang) * 22 * S
    d.line([(ax - rx, ay - 110 * S - ry), (ax + rx, ay - 110 * S + ry)], fill=(240, 240, 245), width=12 * S)
    if beacon and key[0] < 12:
        for r, a in ((46, 70), (26, 255)):
            d.ellipse([ax - r * S, ay - 170 * S - r * S, ax + r * S, ay - 170 * S + r * S], fill=(255, 72, 72, a))
    else:
        d.ellipse([ax - 14 * S, ay - 184 * S, ax + 14 * S, ay - 156 * S], fill=(140, 40, 40))
    bb = im.getbbox(); im = im.crop(bb)
    out = im.resize((int(im.width / S * 0.9 * scale), int(im.height / S * 0.9 * scale)), Image.LANCZOS)
    _TW[key] = out
    return out

_WS = {}
def iso_washer(t=0.0, scale=1.0, body=(236, 238, 242), spin=True):
    """Isometric front-load commercial washer (own design, no brand): white cabinet, round porthole door with a
    tumbling load (coloured clothes rotate), control strip with a coin/card slot and a glowing status light.
    Cached per frame%30."""
    key = (int(round(t * 30)) % 30, round(scale, 3), body, spin)
    if key in _WS: return _WS[key]
    if len(_WS) > 200: _WS.clear()
    tt = key[0] / 30.0
    S = 3; im = Image.new("RGBA", (900 * S, 1100 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dpt, depth, h = 420 * S, 300 * S, 480 * S
    ox, oy = 400 * S, 560 * S
    d.ellipse([ox - 360 * S, oy + 250 * S, ox + 420 * S, oy + 420 * S], fill=(0, 0, 0, 110))
    P = iso_box3(d, ox, oy, dpt, depth, h, body)
    def F(x, z): return P(x, depth, z)   # front-left face (plane y = depth), x runs 0..dpt
    # control strip
    d.polygon([F(0.04 * dpt, 0.80 * h), F(0.96 * dpt, 0.80 * h), F(0.96 * dpt, 0.95 * h), F(0.04 * dpt, 0.95 * h)],
              fill=(60, 64, 74))
    d.polygon([F(0.10 * dpt, 0.84 * h), F(0.30 * dpt, 0.84 * h), F(0.30 * dpt, 0.91 * h), F(0.10 * dpt, 0.91 * h)],
              fill=C.YEL if key[0] % 20 < 14 else _shade(C.YEL, 0.6))
    d.polygon([F(0.70 * dpt, 0.85 * h), F(0.88 * dpt, 0.85 * h), F(0.88 * dpt, 0.89 * h), F(0.70 * dpt, 0.89 * h)],
              fill=(20, 20, 24))
    # porthole
    cxp, czp, R = 0.5 * dpt, 0.42 * h, 0.33 * h
    ring = [F(cxp + math.cos(a) * R * 1.12, czp + math.sin(a) * R * 1.12) for a in np.linspace(0, 2 * math.pi, 60)]
    d.polygon(ring, fill=(170, 176, 186))
    glass = [F(cxp + math.cos(a) * R, czp + math.sin(a) * R) for a in np.linspace(0, 2 * math.pi, 60)]
    d.polygon(glass, fill=(28, 44, 66))
    if spin:
        rot = tt * 2 * math.pi
        cols = [(255, 72, 72), (61, 160, 255), (255, 214, 0), (61, 220, 151), (255, 122, 0)]
        for i, c in enumerate(cols):
            a = rot + i * 2 * math.pi / len(cols); rr = R * 0.55
            bx, bz = cxp + math.cos(a) * rr, czp + math.sin(a) * rr - R * 0.12
            blob = [F(bx + math.cos(b) * R * 0.28, bz + math.sin(b) * R * 0.2) for b in np.linspace(0, 2 * math.pi, 24)]
            d.polygon(blob, fill=c)
        # water line
        wl = [F(cxp + math.cos(a) * R * 0.96, czp + math.sin(a) * R * 0.96) for a in np.linspace(math.pi * 1.05, math.pi * 1.95, 20)]
        d.line(wl, fill=(120, 190, 255, 160), width=6 * S)
    hl = [F(cxp + math.cos(a) * R * 0.8, czp + math.sin(a) * R * 0.8) for a in np.linspace(0.6, 1.4, 12)]
    d.line(hl, fill=(255, 255, 255, 120), width=8 * S)
    bb = im.getbbox(); im = im.crop(bb)
    out = im.resize((int(im.width / S * 0.85 * scale), int(im.height / S * 0.85 * scale)), Image.LANCZOS)
    _WS[key] = out
    return out

def clock_24(t, size=420, hl=None):
    """24-hour dial (own design): ring with 24 ticks, night half shaded, a hand sweeping round fast. hl: (h0,h1)
    hours to highlight in the accent colour."""
    S = 2; im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = size * S / 2; R = c * 0.92
    d.ellipse([c - R, c - R, c + R, c + R], fill=(255, 255, 255, 22), outline=(255, 255, 255, 120), width=6 * S)
    d.pieslice([c - R, c - R, c + R, c + R], 90, 270, fill=(40, 50, 120, 120))   # night half (left)
    if hl:
        d.pieslice([c - R, c - R, c + R, c + R], -90 + hl[0] * 15, -90 + hl[1] * 15, fill=C.YEL + (90,))
    for k in range(24):
        a = math.radians(-90 + k * 15); r0 = R * (0.82 if k % 6 else 0.74)
        d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * R * 0.95, c + math.sin(a) * R * 0.95)],
               fill=WHITE, width=(6 if k % 6 == 0 else 3) * S)
    for k, lab in ((0, "0"), (6, "6"), (12, "12"), (18, "18")):
        a = math.radians(-90 + k * 15)
        d.text((c + math.cos(a) * R * 0.58, c + math.sin(a) * R * 0.58), lab, font=ANTON(40 * S), fill=WHITE, anchor="mm")
    a = math.radians(-90 + (t * 140) % 360)
    d.line([(c, c), (c + math.cos(a) * R * 0.8, c + math.sin(a) * R * 0.8)], fill=C.YEL, width=10 * S)
    d.ellipse([c - 16 * S, c - 16 * S, c + 16 * S, c + 16 * S], fill=C.YEL)
    return im.resize((size, size), Image.LANCZOS)

def dot_field(n_on, n_total, p, cols=50, cell=18, on=None, off=(255, 255, 255, 40)):
    """n_total small dots in a grid, the first n_on (scaled by p) lit in `on`. Good for '1 in X' / scarcity beats."""
    on = _a(on); rows = (n_total + cols - 1) // cols
    im = Image.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lit = int(n_on * clamp(p))
    for i in range(n_total):
        r, c = divmod(i, cols); x, y = c * cell + cell / 2, r * cell + cell / 2; s = cell * 0.36
        d.ellipse([x - s, y - s, x + s, y + s], fill=on if i < lit else off)
    return im

def donut(parts, p, size=600, hole=0.58, start=-90):
    """parts: [(share 0..1, colour)] drawn clockwise; p 0..1 sweeps the whole ring in."""
    S = 2; im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bb = [10 * S, 10 * S, size * S - 10 * S, size * S - 10 * S]
    d.ellipse(bb, fill=(255, 255, 255, 25))
    a = start; lim = start + 360 * ease_out(clamp(p))
    for sh, col in parts:
        b = a + 360 * sh
        if a >= lim: break
        d.pieslice(bb, a, min(b, lim), fill=col); a = b
    c = size * S / 2; r = (size * S / 2 - 10 * S) * hole
    dd = Image.new("L", im.size, 255); ImageDraw.Draw(dd).ellipse([c - r, c - r, c + r, c + r], fill=0)
    al = Image.fromarray(np.minimum(np.array(im.split()[3]), np.array(dd))); im.putalpha(al)
    return im.resize((size, size), Image.LANCZOS)

_CAR = {}
def iso_car(t=0.0, scale=1.0, body=(70, 130, 220), bag=True, moving=True):
    """Isometric compact car (own design, no brand) facing right-down, with an insulated delivery bag on the roof
    (plain red box, no logo), spinning wheel hubs and moving road dashes when moving=True. Cached per frame%30."""
    key = (int(round(t * 30)) % 30, round(scale, 3), body, bag, moving)
    if key in _CAR: return _CAR[key]
    if len(_CAR) > 200: _CAR.clear()
    tt = key[0] / 30.0
    S = 3; im = Image.new("RGBA", (1000 * S, 800 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    L, Wd, Hb = 520 * S, 240 * S, 120 * S
    ox, oy = 330 * S, 300 * S
    cx, sx = math.cos(math.radians(30)), math.sin(math.radians(30))
    def P(x, y, z): return (ox + (x - y) * cx, oy + (x + y) * sx - z)
    d.ellipse([P(-40 * S, Wd, 0)[0] - 40 * S, P(0, Wd, 0)[1] - 70 * S, P(L + 60 * S, 0, 0)[0] + 40 * S,
               P(L, Wd, 0)[1] + 40 * S], fill=(0, 0, 0, 110))
    if moving:   # road dashes sliding backwards (towards upper-left)
        for k in range(4):
            u = ((k / 4 + tt) % 1.0)
            if not 0.12 < u < 0.88: continue
            x0 = L * 1.5 - u * L * 2.2
            d.polygon([P(x0, Wd + 70 * S, 0), P(x0 + 90 * S, Wd + 70 * S, 0), P(x0 + 90 * S, Wd + 90 * S, 0),
                       P(x0, Wd + 90 * S, 0)], fill=(255, 255, 255, 150))
    Hw = 26 * S   # body floats on its wheels
    def box(x0, y0, z0, w, dp, h, col):
        return iso_box3(d, *P(x0, y0, z0), w, dp, h, col)
    def wheel(xc, y, r):
        pts = [P(xc + math.cos(a) * r, y, Hw + math.sin(a) * r * 0.95 + 4 * S) for a in np.linspace(0, 2 * math.pi, 36)]
        d.polygon(pts, fill=(22, 22, 26))
        hub = [P(xc + math.cos(a) * r * 0.5, y, Hw + math.sin(a) * r * 0.48 + 4 * S) for a in np.linspace(0, 2 * math.pi, 24)]
        d.polygon(hub, fill=(170, 174, 182))
        a = -tt * 2 * math.pi * 3
        for k in range(3):
            b = a + k * 2 * math.pi / 3
            d.line([P(xc, y, Hw + 4 * S), P(xc + math.cos(b) * r * 0.48, y, Hw + 4 * S + math.sin(b) * r * 0.46)],
                   fill=(90, 92, 100), width=5 * S)
    box(0, 0, Hw, L, Wd, Hb, body)
    # cabin
    cab0, cabL, Hc = 120 * S, 280 * S, 105 * S
    Pc = box(cab0, 14 * S, Hw + Hb, cabL, Wd - 28 * S, Hc, _shade(body, 1.08))
    gl = (34, 48, 70)
    def side(x0, x1, z0, z1, y=Wd - 14 * S): return [Pc(x0, Wd - 28 * S, z0), Pc(x1, Wd - 28 * S, z0), Pc(x1, Wd - 28 * S, z1), Pc(x0, Wd - 28 * S, z1)]
    d.polygon(side(18 * S, 128 * S, 14 * S, Hc - 14 * S), fill=gl)
    d.polygon(side(148 * S, cabL - 18 * S, 14 * S, Hc - 14 * S), fill=gl)
    # windscreen on the front (x = cabL face)
    d.polygon([Pc(cabL, 18 * S, 14 * S), Pc(cabL, Wd - 46 * S, 14 * S), Pc(cabL, Wd - 46 * S, Hc - 14 * S),
               Pc(cabL, 18 * S, Hc - 14 * S)], fill=_shade(gl, 1.3))
    # headlights + bumper on the front face (x = L)
    for yy in (30 * S, Wd - 70 * S):
        d.polygon([P(L, yy, Hw + Hb * 0.55), P(L, yy + 40 * S, Hw + Hb * 0.55), P(L, yy + 40 * S, Hw + Hb * 0.8),
                   P(L, yy, Hw + Hb * 0.8)], fill=(255, 240, 180))
    d.polygon([P(L, 0, Hw), P(L, Wd, Hw), P(L, Wd, Hw + 18 * S), P(L, 0, Hw + 18 * S)], fill=(40, 40, 46))
    d.polygon([P(0, Wd, Hw), P(L, Wd, Hw), P(L, Wd, Hw + 14 * S), P(0, Wd, Hw + 14 * S)], fill=(40, 40, 46))
    for xc in (0.2 * L, 0.8 * L): wheel(xc, Wd, 52 * S)
    if bag:
        bx0, bw, bd, bh = cab0 + 70 * S, 130 * S, 130 * S, 100 * S
        Pb = box(bx0, 40 * S, Hw + Hb + Hc, bw, bd, bh, (220, 50, 50))
        d.polygon([Pb(0, bd, bh * 0.78), Pb(bw, bd, bh * 0.78), Pb(bw, bd, bh * 0.9), Pb(0, bd, bh * 0.9)],
                  fill=(240, 240, 240))
        d.polygon([Pb(bw * 0.25, bd * 0.42, bh), Pb(bw * 0.75, bd * 0.42, bh), Pb(bw * 0.75, bd * 0.58, bh),
                   Pb(bw * 0.25, bd * 0.58, bh)], fill=(40, 40, 44))
    bb = im.getbbox(); im = im.crop(bb)
    out = im.resize((int(im.width / S * 0.85 * scale), int(im.height / S * 0.85 * scale)), Image.LANCZOS)
    _CAR[key] = out
    return out
