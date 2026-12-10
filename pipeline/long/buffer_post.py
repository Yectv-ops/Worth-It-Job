"""Build the exact arguments for the Buffer MCP `create_post` call (CLAUDE.md section 7).
The agent passes the printed JSON to the tool AFTER the owner approves. This script never posts.

    python pipeline/long/buffer_post.py long  <slug> <asset_id> <YYYY-MM-DD>
    python pipeline/long/buffer_post.py short <short_slug> <asset_id> <YYYY-MM-DD>

Steps for the agent: (1) host the MP4 (`python -m sk.publish`), (2) Buffer `upload_asset` with that URL -> asset id,
(3) this script -> args, (4) every gate in pipeline/WEEKLY.md passed, (5) `create_post` with the args.
Checked against the live create_post schema on 2026-12-09: one `channelId` (no organizationId), media by asset id,
youtube.type is "regularVideo" (landscape / >3 min) or "short". Buffer has NO custom-thumbnail field for YouTube:
the 1280x720 thumbnail must be set by the owner in YouTube Studio (send it with the approval message).

Reads work/<slug>/meta.json: {"title": ..., "description": ...} (a Short has its own work/<short_slug>/meta.json)
Times: long Saturday 10:00 ET, Shorts 18:00 ET (CLAUDE.md WEEKLY PUBLISHING SCHEDULE). Offset from America/New_York (cross-check get_account currentTime).
"""
import json
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from common import WORK, load_json

ORG = "6b10adc856f21532041c22bb"  # for get_account / upload_asset
CHANNEL = "6b10b4f28541f09ecb26cd9c"  # Worth It Job YouTube: the ONLY channel this repo may touch
DISCLAIMER = "USA · USD · Estimates, not guarantees."
AI_VOICE = False  # generic premade TTS narrator, not a real person's voice (CLAUDE.md brief)


def due(date: str, hour: int) -> str:
    return datetime.fromisoformat(date).replace(hour=hour, tzinfo=ZoneInfo("America/New_York")).isoformat()


def main(kind: str, slug: str, asset_id: str, date: str) -> None:
    m = load_json(WORK / slug / "meta.json")
    title, desc = m["title"], m["description"]
    assert len(title) <= 100, f"title too long ({len(title)})"
    if not desc.rstrip().endswith(DISCLAIMER):
        desc = desc.rstrip() + "\n\n" + DISCLAIMER
    args = {
        "channelId": CHANNEL,
        "text": desc,
        "schedulingType": "automatic",
        "mode": "customScheduled",
        "dueAt": due(date, 10 if kind == "long" else 18),
        "assets": [{"video": {"id": asset_id, "metadata": {"title": title}}}],
        "metadata": {
            "youtube": {
                "type": "regularVideo" if kind == "long" else "short",
                "title": title,
                "categoryId": "27",
                "privacy": "public",
                "madeForKids": False,
                "notifySubscribers": True,
                "isAiGenerated": AI_VOICE,
            }
        },
    }
    print(json.dumps(args, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:5])
