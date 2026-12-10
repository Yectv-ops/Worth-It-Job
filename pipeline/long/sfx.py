"""Sound-effect plan for long videos and the Shorts cut from them. Uses the channel's own library in
brand/audio/sfx (CLAUDE.md "Audio library"); nothing is downloaded or synthesised here.

    python pipeline/long/sfx.py plan <slug>     # write work/<slug>/sfx.json from the episode timeline

mix.py puts every effect ~20 dB under the voice.
"""
import json
import sys

from common import WORK
from timeline import FPS, VERDICT_LAND_S, starts, transition_for

FX = "brand/audio/sfx/"


def plan(slug: str) -> None:
    p = WORK / slug / "episode.built.json"
    if not p.exists():
        p = WORK / slug / "episode.json"
    ep = json.loads(p.read_text())
    sc = ep["scenes"]
    st = starts(sc)
    n_slices = len(ep.get("split", {}).get("slices", []))
    fx = []
    for i, (s, t0) in enumerate(zip(sc, st)):
        tr = transition_for(s, i)
        if tr != "none":
            fx.append({"file": FX + ("whoosh_fast.wav" if tr in ("push", "wipe") else "whoosh_soft.wav"), "at": round(t0, 3)})
        t = s["type"]
        if t.startswith("three-"):
            fx.append({"file": FX + "pop_in.wav", "at": round(t0 + 0.25, 3)})
        if t in ("number", "hourly"):
            fx.append({"file": FX + "tick_number.wav", "at": round(t0 + 1.0, 3)})
        if t == "bar":
            for k in range(int(s.get("upTo") or n_slices)):
                fx.append({"file": FX + "tick_number.wav", "at": round(t0 + (k * 12 + 6) / FPS, 3)})
        if t == "summary":
            for k in range(n_slices):
                fx.append({"file": FX + "tick_number.wav", "at": round(t0 + (k * 8 + 6) / FPS, 3)})
            fx.append({"file": FX + "notify_ding.wav", "at": round(t0 + (n_slices * 8 + 10) / FPS, 3)})
        if t == "verdict":
            fx.append({"file": FX + "pop_in.wav", "at": round(t0 + 0.1, 3)})
            fx.append({"file": FX + "stamp_thunk.wav", "at": round(t0 + VERDICT_LAND_S - 0.03, 3)})
    out = WORK / slug / "sfx.json"
    out.write_text(json.dumps(fx, indent=1) + "\n")
    print(f"{len(fx)} effects -> {out}")


if __name__ == "__main__":
    plan(sys.argv[2] if sys.argv[1] == "plan" else sys.argv[1])
