#!/usr/bin/env bash
# Download the motion-preview MP4s from the gallery-media release into
# gallery/media/ for local preview. They are not tracked in git — the
# deploy-pages workflow assembles them the same way (assemble-media.py:
# bulk gallery-media.zip + any single mp4 uploaded after it) when publishing.
set -euo pipefail
cd "$(dirname "$0")"
python3 assemble-media.py media --repo Vincentwei1021/video-shotcraft
echo "done: $(ls media/*.mp4 | wc -l | tr -d ' ') clips in gallery/media/"
