#!/usr/bin/env bash
# Long-form (Remotion) setup on a fresh cloud machine. Safe to re-run. Run after pipeline/setup.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
python3 -m pip install -q -r "$ROOT/pipeline/long/requirements.txt"
(cd "$ROOT/remotion" && npm ci --silent)
command -v ffmpeg >/dev/null || { echo "ffmpeg missing"; exit 1; }
[[ -n "${ELEVEN_KEY:-${ELEVENLABS_API_KEY:-}}" ]] || echo "WARNING: \$ELEVEN_KEY is not set (needed for narration)"
echo "long-form setup ok"
