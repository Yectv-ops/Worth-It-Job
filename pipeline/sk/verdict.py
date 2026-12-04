"""Worth It Job VERDICT STAMP: the channel's signature ending (owner's decision, 4 Dec 2026). Same design every video.
  from sk.verdict import Verdict
  V = Verdict("only_if", "you start young")      # kind: "worth" | "not" | "only_if"
  V.draw(im, t, t_land, t_pop=None)              # composite onto a 1080x1920 RGBA frame
  V.sfx(t_land, t_pop)                           # -> [(t, "pop_in"), (t, "stamp_thunk")] for sk.audio.assemble
Spec
- Stamp: Anton condensed caps inside a double rounded border, rotated -7 deg, ink-stamp texture (speckled holes +
  rough edge), ~900 px wide, centred at (540, STAMP_Y). Colours: WORTH IT ✓ green (46, 204, 113); NOT WORTH IT ✗
  red core.RED; ONLY IF… core.YEL (noir yellow) with the one condition on a second line inside the stamp.
- Slam: lands at t_land. 0.14 s before it the stamp drops from scale 2.3 (transparent) to 1.0, overshoots to 0.94,
  settles by +0.12 s; 0.22 s screen shake (±14 px, decaying) and a short ink-dust burst. Sound: "stamp_thunk".
- Penny (brand/mascot): penny_happy (worth) / penny_shocked (not) / penny_doubtful (only_if), bottom-left, 300 px
  wide (~28 % of the frame), feet on the floor line y=FLOOR. Pops in at t_pop (scale 0 -> 1.08 -> 1 in 0.25 s, sound
  "pop_in"), idles with a ±6 px bob (1.5 s period), squashes (x 1.06 / y 0.9) for 0.12 s when the stamp lands.
  Never redrawn or recoloured. If the PNG is missing the stamp runs alone (no stand-in drawing).
Keep captions above Penny during the verdict (cy ≈ 1180) and nothing important at y > 1600 or x > 980."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import core as C
from .core import ANTON, PXB, paste_c, ease_out, ease_out_back, clamp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MASCOT = ROOT + "/brand/mascot"
STAMP_Y, FLOOR, PENNY_X, PENNY_W = 760, 1590, 200, 300
GREEN = (46, 204, 113)
PENNY = {"worth": "penny_happy.png", "not": "penny_shocked.png", "only_if": "penny_doubtful.png"}

def _ink(im, seed=5):
    """Ink-stamp texture: punch speckled holes into the alpha and roughen the edge."""
    rng = np.random.default_rng(seed)
    a = np.array(im.split()[3]).astype(np.float32)
    h, w = a.shape
    noise = rng.random((h // 6 + 1, w // 6 + 1))
    noise = np.array(Image.fromarray((noise * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) / 255.0
    fine = rng.random((h, w))
    keep = (noise > 0.18) & (fine > 0.07)
    a = a * keep * (0.82 + 0.18 * noise)
    out = im.copy(); out.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)))
    return out

def stamp_img(kind, condition=""):
    col = {"worth": GREEN, "not": C.RED, "only_if": C.YEL}[kind]
    main = {"worth": "WORTH IT ✓", "not": "NOT WORTH IT ✗", "only_if": "ONLY IF…"}[kind]
    fm = ANTON(200 if kind != "not" else 150)
    if kind != "only_if":
        main_txt = main.replace(" ✓", "").replace(" ✗", "")
    else:
        main_txt = main
    tw = fm.getlength(main_txt); mark_w = 0 if kind == "only_if" else 150
    sub = condition.upper()
    fs = ANTON(84)
    while fs.getlength(sub) > 760 and fs.size > 40: fs = ANTON(fs.size - 4)
    Wd = int(max(tw + mark_w, fs.getlength(sub) if sub else 0) + 140); Wd = max(Wd, 700)
    Hd = 300 + (140 if sub else 0)
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, Wd - 9, Hd - 9], 38, outline=col, width=16)
    d.rounded_rectangle([34, 34, Wd - 35, Hd - 35], 26, outline=col, width=6)
    x0 = (Wd - tw - mark_w) / 2; y_main = 150 if not sub else 168
    d.text((x0, y_main), main_txt, font=fm, fill=col, anchor="lm")
    if kind == "worth":   # check mark drawn as lines (font-independent)
        cx = x0 + tw + 30; cy = y_main
        d.line([(cx, cy), (cx + 40, cy + 45), (cx + 120, cy - 60)], fill=col, width=30, joint="curve")
    elif kind == "not":
        cx = x0 + tw + 40; cy = y_main
        d.line([(cx, cy - 50), (cx + 100, cy + 50)], fill=col, width=30); d.line([(cx, cy + 50), (cx + 100, cy - 50)], fill=col, width=30)
    if sub:
        d.text((Wd / 2, 338), sub, font=fs, fill=col, anchor="mm")
    return _ink(im)

class Verdict:
    def __init__(self, kind, condition=""):
        assert kind in ("worth", "not", "only_if")
        self.kind = kind; self.stamp = stamp_img(kind, condition)
        self.stamp = self.stamp.rotate(7, Image.BICUBIC, expand=True)
        p = f"{MASCOT}/{PENNY[kind]}"
        self.penny = None
        if os.path.exists(p):
            pe = Image.open(p).convert("RGBA")
            self.penny = pe.resize((PENNY_W, int(pe.height * PENNY_W / pe.width)), Image.LANCZOS)
        rnd = random.Random(9)
        self.dust = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(260, 620), rnd.uniform(6, 16)) for _ in range(26)]
        self.col = {"worth": GREEN, "not": C.RED, "only_if": C.YEL}[kind]

    def shake(self, t, t_land):
        a = t - t_land
        if 0 <= a < 0.22:
            k = (1 - a / 0.22); return int(14 * k * math.sin(a * 90)), int(10 * k * math.cos(a * 70))
        return 0, 0

    def draw(self, im, t, t_land, t_pop=None):
        """Returns the (possibly shaken) frame. Call after the scene's other layers, before captions."""
        if self.penny is not None and t_pop is not None and t >= t_pop:
            a = t - t_pop
            s = ease_out_back(a / 0.25, 2.0) if a < 0.25 else 1.0
            sx = sy = s
            b = t - t_land
            if 0 <= b < 0.12: sx, sy = s * 1.06, s * 0.9
            bob = 6 * math.sin(2 * math.pi * a / 1.5) if a > 0.25 else 0
            pw, ph = int(self.penny.width * sx), int(self.penny.height * sy)
            if pw > 2 and ph > 2:
                pe = self.penny.resize((pw, ph), Image.BICUBIC)
                im.alpha_composite(pe, (int(PENNY_X - pw / 2), int(FLOOR - ph + bob)))
        a = t - t_land
        if a >= -0.14:
            if a < 0:
                q = ease_out((a + 0.14) / 0.14); sc = 2.3 - 1.36 * q; al = q
            elif a < 0.12:
                sc = 0.94 + 0.06 * ease_out(a / 0.12); al = 1
            else:
                sc, al = 1.0, 1
            if 0 <= a < 0.35:
                d = ImageDraw.Draw(im); k = a / 0.35
                for ang, r, sz in self.dust:
                    x = 540 + math.cos(ang) * r * (0.6 + 0.6 * k); y = STAMP_Y + math.sin(ang) * r * 0.55 * (0.6 + 0.6 * k)
                    s2 = sz * (1 - k); d.ellipse([x - s2, y - s2, x + s2, y + s2], fill=self.col + (int(200 * (1 - k)),))
            paste_c(im, self.stamp, 540, STAMP_Y, scale=sc, alpha=al)
        dx, dy = self.shake(t, t_land)
        if dx or dy:
            base = Image.new("RGBA", im.size, (0, 0, 0, 255)); base.alpha_composite(im, (dx, dy)); im = base
        return im

    def sfx(self, t_land, t_pop=None):
        ev = [(t_land - 0.03, "stamp_thunk")]
        if self.penny is not None and t_pop is not None: ev.append((t_pop, "pop_in"))
        return ev
