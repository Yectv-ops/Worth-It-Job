"""Cut a vertical Short out of a long episode (re-edited, not a crop: the Short composition re-lays every scene
for 1080x1920 and adds big captions).

    python pipeline/long/cut_short.py <short_slug>

Reads work/<short_slug>/short.json:
  {"from": "<long slug>",
   "hook":  {"id": "hook", "type": "number", "value": "$31", "title": "...", "narration": "..."},   # own hook, <=2 s to the number
   "scenes": ["s12", {"id": "s13", "narration": "shorter line for the Short"}, ...],                # ids from the long episode
   "verdict": {"verdict": "only_if", "condition": "you own the van", "narration": "..."},           # optional; default = long video's
   "outro": "Full breakdown on the channel."}
Writes work/<short_slug>/episode.json. Then: eleven.py narrate <short_slug>; render.sh <short_slug> short.
Target 35-42 s: narrate prints the length; trim lines and re-narrate if it is outside.
"""
import sys

from common import WORK, load_json, save_json


def main(short_slug: str) -> None:
    spec = load_json(WORK / short_slug / "short.json")
    src = WORK / spec["from"]
    long_ep = load_json(src / "episode.built.json") if (src / "episode.built.json").exists() else load_json(src / "episode.json")
    by_id = {s["id"]: s for s in long_ep["scenes"]}
    scenes = [dict(spec["hook"], seconds=spec["hook"].get("seconds", 3))]
    for item in spec["scenes"]:
        sid = item if isinstance(item, str) else item["id"]
        if sid not in by_id:
            sys.exit(f"scene {sid} not in {spec['from']}")
        sc = {k: v for k, v in by_id[sid].items()}
        if isinstance(item, dict):
            sc.update(item)
        if sc["type"] == "chapter":
            continue  # chapter cards don't belong in a Short
        scenes.append(sc)
    v = next((s for s in long_ep["scenes"] if s["type"] == "verdict"), None)
    if v or spec.get("verdict"):
        vs = dict(v or {}, **(spec.get("verdict") or {}))
        vs.update(id="verdict", type="verdict", seconds=vs.get("seconds", 3))
        out = spec.get("outro", "Full breakdown on the channel.")
        vs["narration"] = (vs.get("narration", "").rstrip() + " " + out).strip()
        scenes.append(vs)
    for s in scenes:
        s.setdefault("seconds", 3)
    ep = {"slug": short_slug, "title": spec.get("title", long_ep["title"]), "placeholder": long_ep.get("placeholder", False),
          "split": long_ep.get("split", {"slices": []}), "scenes": scenes,
          "thumbnail": spec.get("thumbnail", long_ep.get("thumbnail"))}
    save_json(WORK / short_slug / "episode.json", ep)
    words = sum(len(s.get("narration", "").split()) for s in scenes)
    print(f"{short_slug}: {len(scenes)} scenes, {words} words (~{words * 0.4:.0f} s at the channel pace; target 35-42 s)")


if __name__ == "__main__":
    main(sys.argv[1])
