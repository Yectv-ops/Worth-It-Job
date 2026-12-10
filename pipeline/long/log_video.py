"""Append a video record to data/log.json . Pull --rebase before, commit+push after.

    python pipeline/long/log_video.py '{"date": "2026-12-12", "format": "long", "slug": "007-plumber-long", ...}'

Fields: date, format (long|short|independent short), slug, topic, verdict, look (scene types, 3D models, chart
types, chapter order), sources [urls], buffer_post_id, video_url, "published_via": "buffer". "n" is added here.
"""
import json
import sys

from common import ROOT, load_json, save_json

REQUIRED = {"date", "format", "slug", "topic", "look", "sources"}

if __name__ == "__main__":
    rec = json.loads(sys.argv[1])
    missing = REQUIRED - rec.keys()
    if missing:
        sys.exit(f"missing fields: {sorted(missing)}")
    p = ROOT / "data" / "log.json"
    log = load_json(p)
    rec.setdefault("n", max([x.get("n", 0) for x in log] + [0]) + 1)
    rec.setdefault("date_made", rec["date"])
    log.append(rec)
    save_json(p, log)
    print(f"logged {rec['slug']} ({rec['format']}); {len(log)} entries")
