"""Shared per-video helpers (added 2026-12-03 for 002/003): timing from segs.json/words.json so scenes follow the
voice automatically, plus the badge / source tag / punch cut used in every Worth It Job video.
  from sk.vid import Timing, badge, src_tag, punch
  T = Timing(VD); T.seg("ladder") -> (start, end); T.word("$108,510", "ladder") -> start time of that display word
"""
import json
from PIL import Image
from . import core
from .core import W, H, PSB, pill, paste_c, ease_out

class Timing:
    def __init__(self, vd):
        self.segs = {s["id"]: s for s in json.load(open(f"{vd}/segs.json"))}
        self.words = json.load(open(f"{vd}/words.json"))
        self.total = round(max(s["end"] for s in self.segs.values()) + 0.9, 2)
    def seg(self, sid):
        s = self.segs[sid]; return s["start"], s["end"]
    def word(self, needle, sid=None, nth=0):
        """Start time of the nth display word containing `needle` (case-insensitive), inside segment sid if given."""
        a, b = self.seg(sid) if sid else (-1, 1e9)
        hits = [w["s"] for w in self.words if a - 0.2 <= w["s"] <= b + 0.2 and needle.lower() in w["w"].lower()]
        if not hits: raise KeyError(f"word {needle!r} not found in {sid}")
        return hits[min(nth, len(hits) - 1)]

def badge(im, t, t0):
    from . import fin as F
    if not hasattr(badge, "b"): badge.b = F.est_badge()
    paste_c(im, badge.b, 540, 215, alpha=ease_out((t - t0) / 0.2))

def src_tag(txt):
    return pill(txt, PSB(28), bg=(0, 0, 0, 150), fg=(200, 200, 200), padx=22, pady=8)

def punch(im, t, t0):
    """Fast-cut feel: 0.25 s zoom-in settle + a 2-frame white flash at every scene start."""
    a = max(0.0, t - t0)   # frames before t0 (scene starts a little before its line) get the settle, not a >255 flash
    if a < 0.25:
        z = 1 + 0.07 * (1 - ease_out(a / 0.25))
        w, h = int(W / z), int(H / z)
        im = im.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.BILINEAR)
    if a < 0.07:
        im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, int(110 * (1 - a / 0.07)))))
    return im

def write_srt(cap, path):
    """Write the renderer's caption chunks (core.Captions) to SRT for the caption-speed QA (≤ 20 characters/s)."""
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(path, "w") as f:
        for i, c in enumerate(cap.chunks, 1):
            txt = " ".join(w["w"].upper().strip(".,!?") for w in c["words"])
            f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{txt}\n\n")
