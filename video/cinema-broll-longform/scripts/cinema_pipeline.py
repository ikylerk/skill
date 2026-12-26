#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cinema B-Roll Long-Form Production CLI (cinema-broll-longform · V2.0).

Stdlib-only multi-command CLI executed via `uv run`:
  - build-blocklist   Scan sibling workspace projects to prevent Mixkit/BGM/SFX reuse
  - search-mixkit     Rate-limited (<= 1 req/s cross-process lock) Mixkit B-roll discovery
  - grade-broll       Batch download/FFmpeg 4-color LUT grading (16x9 / 3x4 / 9x16, 24fps, -g 24, -an)
  - audit-cinema      Strict 4-color hex & HSV pixel hue audit, 100% asset usage, forbidden-word & mobile font gate
  - split-standalone  Silent-pocket waveform finder + seamless closing-logo EBU R128 dual-master splitter

All subcommands write structured JSON output to --output and exit 1 on errors.
"""
from __future__ import annotations

import argparse
import array
import fcntl
import glob
import html
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

MIXKIT_LOCK_PATH = "/tmp/cinema_broll_mixkit.lock"
MIXKIT_STATE_PATH = "/tmp/cinema_broll_mixkit.ts"
MIXKIT_RPS = 1.0  # Conservative default (no published official Mixkit API limit)

ASPECT_DIMS = {
    "16x9": (1920, 1080),
    "3x4": (1080, 1440),
    "9x16": (1080, 1920),
}

# Strict 4-color LUT grading presets (Base Dark + Base Light + <=2 brand/theme colors)
PALETTE_FILTERS = {
    "phoenix-emerald-gold": {
        "emerald_obsidian": (
            "hue=s=0.22,"
            "colorbalance=rs=-0.16:gs=0.11:bs=-0.09:rm=-0.14:gm=0.14:bm=-0.09:rh=0.06:gh=0.06:bh=-0.06,"
            "eq=contrast=1.16:brightness=-0.05:gamma=0.94"
        ),
        "pure_emerald": (
            "format=gray,format=rgb24,"
            "colorbalance=rs=-0.22:gs=0.16:bs=-0.12:rm=-0.22:gm=0.20:bm=-0.14:rh=0.06:gh=0.12:bh=-0.08,"
            "eq=contrast=1.22:brightness=-0.06:gamma=0.94"
        ),
        "monochrome_gold": (
            "format=gray,format=rgb24,"
            "colorbalance=rs=0.14:gs=0.07:bs=-0.16:rm=0.18:gm=0.10:bm=-0.20:rh=0.14:gh=0.07:bh=-0.12,"
            "eq=contrast=1.18:brightness=-0.06:gamma=0.95"
        ),
    },
    "daylight-glacier-amber": {
        "daylight_glacier": (
            "hue=s=0.38,"
            "colorbalance=rs=-0.04:gs=0.03:bs=0.04:rm=-0.03:gm=0.04:bm=0.05:rh=0.05:gh=0.04:bh=0.00,"
            "eq=contrast=1.04:brightness=0.10:gamma=1.12"
        ),
        "daylight_amber": (
            "hue=s=0.40,"
            "colorbalance=rs=0.06:gs=0.03:bs=-0.06:rm=0.08:gm=0.04:bm=-0.08:rh=0.08:gh=0.05:bh=-0.04,"
            "eq=contrast=1.04:brightness=0.10:gamma=1.12"
        ),
        "daylight_alabaster": (
            "hue=s=0.20,"
            "colorbalance=rs=0.02:gs=0.02:bs=0.00:rm=0.02:gm=0.02:bm=0.00:rh=0.04:gh=0.04:bh=0.02,"
            "eq=contrast=1.03:brightness=0.12:gamma=1.14"
        ),
    },
    "sunlit-kinfolk": {
        "sunlit_warm": (
            "hue=s=0.44,"
            "colorbalance=rs=0.07:gs=0.03:bs=-0.07:rm=0.08:gm=0.04:bm=-0.08:rh=0.06:gh=0.04:bh=-0.03,"
            "eq=contrast=1.05:brightness=0.09:gamma=1.12"
        ),
        "sunlit_botanical": (
            "hue=s=0.40,"
            "colorbalance=rs=-0.05:gs=0.05:bs=0.01:rm=-0.04:gm=0.06:bm=0.02:rh=0.04:gh=0.04:bh=-0.02,"
            "eq=contrast=1.05:brightness=0.09:gamma=1.10"
        ),
    },
    "notebook-ink-teal": {
        "paper_ink": (
            "hue=s=0.26,"
            "colorbalance=rs=0.04:gs=0.02:bs=-0.05:rm=0.04:gm=0.02:bm=-0.06:rh=0.05:gh=0.04:bh=-0.02,"
            "eq=contrast=1.06:brightness=0.08:gamma=1.10"
        ),
        "paper_teal": (
            "hue=s=0.32,"
            "colorbalance=rs=-0.06:gs=0.05:bs=0.03:rm=-0.06:gm=0.06:bm=0.04:rh=0.03:gh=0.04:bh=0.00,"
            "eq=contrast=1.06:brightness=0.08:gamma=1.10"
        ),
    },
    "obsidian-gold": {
        "default": (
            "format=gray,format=rgb24,"
            "colorbalance=rs=0.12:gs=0.06:bs=-0.14:rm=0.16:gm=0.09:bm=-0.18:rh=0.12:gh=0.06:bh=-0.10,"
            "eq=contrast=1.18:brightness=-0.05:gamma=0.95"
        ),
    },
    "obsidian-emerald": {
        "default": (
            "format=gray,format=rgb24,"
            "colorbalance=rs=-0.18:gs=0.14:bs=-0.10:rm=-0.18:gm=0.18:bm=-0.12:rh=0.04:gh=0.10:bh=-0.06,"
            "eq=contrast=1.20:brightness=-0.05:gamma=0.94"
        ),
    },
}

PALETTE_ALLOWED_HEXES = {
    "phoenix-emerald-gold": {
        "#050807", "#0B1210", "#0B1311", "#0D1B17", "#1E2B27", "#364640", "#53635E",
        "#FFFFFF", "#F6F4EE", "#ECE8DD", "#E8E4DA",
        "#042E26", "#064E40", "#065F4C", "#0D7A63", "#149E7C",
        "#9E7C3C", "#D9B66B", "#EED291", "#F0D79A",
    },
    "daylight-glacier-amber": {
        # Slate-Ink Charcoal
        "#141C1E", "#1E282B", "#334247", "#5A6B70", "#7F9096",
        # Daylight Alabaster & Pure Gallery White
        "#FFFFFF", "#FAF9F5", "#F2EFE8", "#E4DFD4",
        # Swiss Glacier Aqua
        "#0B646E", "#0F7E8A", "#199BA8", "#42B8C4", "#E3F4F6",
        # Sunlit Dawn Amber
        "#A86A20", "#CC8229", "#E59E3E", "#F4BC64", "#FDF3E1",
    },
    "sunlit-kinfolk": {
        # Warm Sunlit Ivory / Linen
        "#FAF7F2", "#F2ECE2", "#E5DDD0", "#FFFFFF",
        # Espresso Charcoal Ink
        "#1D1C1A", "#46433E", "#7A756C",
        # Warm Terracotta
        "#C8502A", "#A63D1C", "#F0C6B4",
        # Botanical Sage-Teal
        "#1F6E61", "#165147", "#BDDCD4",
    },
    "notebook-ink-teal": {
        # Ink Black
        "#1C1B19", "#3A3733", "#6B665E",
        # Paper White
        "#F5F0E6", "#FBF8F2", "#E9E1D3", "#FFFFFF",
        # Vermilion Orange-Red
        "#D9502B", "#B8401F", "#F2B8A2",
        # Studio Teal
        "#1E7B72", "#155A54", "#A9D3CC",
    },
}

# HSV allowed hue windows per palette: (min_sat_to_check, list of (lo_deg, hi_deg) allowed)
PALETTE_HSV_WINDOWS = {
    "phoenix-emerald-gold": (0.24, [(25.0, 62.0), (125.0, 185.0)]),
    "daylight-glacier-amber": (0.24, [(18.0, 58.0), (165.0, 206.0)]),
    "sunlit-kinfolk": (0.24, [(0.0, 58.0), (95.0, 200.0), (344.0, 360.0)]),
    "notebook-ink-teal": (0.24, [(0.0, 52.0), (140.0, 198.0), (345.0, 360.0)]),
}

DEFAULT_PLATFORM_BAIT = [
    "私信", "评论", "回复", "领取", "加微", "关注", "主页", "后台",
    "留言", "点赞", "收藏", "转发", "微信", "公众号", "扫码", "加群",
    "点击", "置顶", "橱窗", "小黄车",
]


class RateLimitError(Exception):
    """Raised when HTTP 429 rate limit persists after retries."""


def wait_cross_process_rate_limit(rps: float = MIXKIT_RPS) -> None:
    """Cross-process file-lock rate limiter using time.monotonic()."""
    min_interval = 1.0 / max(0.05, rps)
    os.makedirs(os.path.dirname(MIXKIT_LOCK_PATH), exist_ok=True)
    with open(MIXKIT_LOCK_PATH, "a+") as lock_f:
        fcntl.flock(lock_f.fileno(), fcntl.LOCK_EX)
        try:
            last_ts = 0.0
            if os.path.exists(MIXKIT_STATE_PATH):
                try:
                    last_ts = float(open(MIXKIT_STATE_PATH).read().strip())
                except (OSError, ValueError):
                    last_ts = 0.0
            now = time.monotonic()
            # Guard against reboot / monotonic epoch jump
            if last_ts > now:
                last_ts = 0.0
            elapsed = now - last_ts
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            with open(MIXKIT_STATE_PATH, "w") as st_f:
                st_f.write(f"{time.monotonic():.6f}")
        finally:
            fcntl.flock(lock_f.fileno(), fcntl.LOCK_UN)


def http_get_text(url: str, retries: int = 3) -> str:
    """Rate-limited HTTP GET with exponential backoff and macOS curl TLS fallback."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Accept": "text/html,application/json,*/*",
    }
    for attempt in range(retries):
        wait_cross_process_rate_limit(MIXKIT_RPS)
        try:
            req = urllib_request.Request(url, headers=headers)
            with urllib_request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib_error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", errors="replace")[:500]
            except OSError:
                body = str(e.reason)
            if e.code == 429:
                wait = 2 ** attempt
                print(f"Rate limited (429) on {url}, retrying in {wait}s ({attempt+1}/{retries})...", file=sys.stderr)
                if attempt == retries - 1:
                    raise RateLimitError(f"HTTP 429 on {url} (limit {MIXKIT_RPS} req/s): {body}") from e
                time.sleep(wait)
                continue
            if e.code >= 500:
                wait = 2 ** attempt
                print(f"Server error {e.code} on {url}, retrying in {wait}s ({attempt+1}/{retries})...", file=sys.stderr)
                if attempt == retries - 1:
                    raise RuntimeError(f"HTTP {e.code} on {url} after {retries} retries: {body}") from e
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code} on {url}: {body}") from e
        except (urllib_error.URLError, OSError) as e:
            # Automatic macOS keychain curl fallback for SSL cert errors
            if "CERTIFICATE_VERIFY_FAILED" in str(e) or "SSL" in str(e):
                p = subprocess.run(
                    ["curl", "-sS", "-L", "--max-time", "30", "-w", "\n%{http_code}", url],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                if p.returncode == 0 and "\n" in p.stdout:
                    body_txt, code_str = p.stdout.rsplit("\n", 1)
                    code = int(code_str.strip()) if code_str.strip().isdigit() else 0
                    if 200 <= code < 300:
                        return body_txt
                    if code == 429:
                        wait = 2 ** attempt
                        print(f"Rate limited (429 via curl) on {url}, retrying in {wait}s...", file=sys.stderr)
                        if attempt == retries - 1:
                            raise RateLimitError(f"HTTP 429 on {url} (limit {MIXKIT_RPS} req/s)")
                        time.sleep(wait)
                        continue
                    if code >= 500 and attempt < retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    raise RuntimeError(f"HTTP {code} via curl on {url}: {body_txt[:400]}")
            if attempt == retries - 1:
                raise RuntimeError(f"Failed to fetch {url} after {retries} attempts: {e}") from e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"Exhausted retries for {url}")


def download_mixkit_video(mixkit_id: str, out_raw: str, retries: int = 3) -> str:
    """Rate-limited Mixkit MP4 download with automatic 1080p -> 720p fallback."""
    last_err = ""
    for res in ("1080", "720"):
        url = f"https://assets.mixkit.co/videos/{mixkit_id}/{mixkit_id}-{res}.mp4"
        for attempt in range(retries):
            wait_cross_process_rate_limit(MIXKIT_RPS)
            p = subprocess.run(
                ["curl", "-sS", "-L", "--max-time", "60", "-o", out_raw, "-w", "%{http_code}", url],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            code = int(p.stdout.strip()) if p.stdout.strip().isdigit() else 0
            if p.returncode == 0 and 200 <= code < 300 and os.path.exists(out_raw) and os.path.getsize(out_raw) > 50000:
                return f"{res}p"
            if code == 429:
                wait = 2 ** attempt
                print(f"Rate limited (429) downloading {url}, retrying in {wait}s...", file=sys.stderr)
                if attempt == retries - 1:
                    raise RateLimitError(f"HTTP 429 downloading {url} (limit {MIXKIT_RPS} req/s)")
                time.sleep(wait)
                continue
            if code >= 500 and attempt < retries - 1:
                wait = 2 ** attempt
                print(f"Server {code} downloading {url}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            last_err = f"HTTP {code} on {url} (curl rc={p.returncode}: {p.stderr.strip()[:200]})"
            break  # 403/404 on 1080p -> fall back to 720p
    raise RuntimeError(f"Failed downloading Mixkit clip {mixkit_id}: {last_err}")


def write_json_output(data, output_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Success! Output written to: {output_path}")


def run_cmd(cmd, capture: bool = False):
    if capture:
        return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    subprocess.run(cmd, check=True)


def load_blocked_mixkit_ids(blocklist_path: str | None) -> set[str]:
    if not blocklist_path or not os.path.exists(blocklist_path):
        return set()
    data = json.load(open(blocklist_path, encoding="utf-8"))
    if isinstance(data, list):
        return {str(x) for x in data}
    if isinstance(data, dict):
        ids = data.get("mixkit_ids") or data.get("video_ids") or []
        return {str(x) for x in ids}
    return set()


def measure_clip_avg_rgb(mp4_path: str) -> float:
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", "1.0", "-i", mp4_path, "-frames:v", "1",
         "-vf", "scale=160:90", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if p.returncode != 0 or not p.stdout:
        return 0.0
    return round(sum(p.stdout) / float(len(p.stdout)), 1)


# ==============================================================================
# SUBCOMMAND 0: build-blocklist (Cross-Workspace Asset Governance / Local DAM)
# ==============================================================================
def cmd_build_blocklist(args) -> dict:
    ws = os.path.abspath(args.workspace_dir)
    exclude = {os.path.abspath(p) for p in (args.exclude_dir or [])}
    mixkit_ids: set[str] = set()
    bgm_ids: set[str] = set()
    freesound_ids: set[str] = set()
    scanned_projects = []

    for entry in sorted(os.listdir(ws)):
        proj = os.path.join(ws, entry)
        if not os.path.isdir(proj) or proj in exclude or entry.startswith("."):
            continue
        found_any = False
        for pattern in (
            os.path.join(proj, "VIDEO-CREDITS.md"),
            os.path.join(proj, "public", "VIDEO-CREDITS.md"),
            os.path.join(proj, "public", "videos", "VIDEO-CREDITS.md"),
            os.path.join(proj, "scripts", "*broll*.json"),
        ):
            for fp in glob.glob(pattern):
                txt = open(fp, encoding="utf-8", errors="ignore").read()
                hits = re.findall(r"(?:#|\"id\"\s*:\s*\"?)(\d{3,6})", txt)
                if hits:
                    mixkit_ids.update(hits)
                    found_any = True
        for pattern in (
            os.path.join(proj, "BGM-CREDITS.md"),
            os.path.join(proj, "public", "BGM-CREDITS.md"),
            os.path.join(proj, "public", "audio", "bgm", "BGM-CREDITS.md"),
        ):
            for fp in glob.glob(pattern):
                txt = open(fp, encoding="utf-8", errors="ignore").read()
                bgm_ids.update(re.findall(r"(?:#|mixkit[-_])(\d{2,5})", txt, re.I))
                found_any = True
        for pattern in (
            os.path.join(proj, "FREESOUND-CREDITS.md"),
            os.path.join(proj, "public", "FREESOUND-CREDITS.md"),
            os.path.join(proj, "public", "audio", "sfx", "FREESOUND-CREDITS.md"),
        ):
            for fp in glob.glob(pattern):
                txt = open(fp, encoding="utf-8", errors="ignore").read()
                freesound_ids.update(re.findall(r"(?:fs-|sounds/|#)(\d{4,7})", txt, re.I))
                found_any = True
        if found_any:
            scanned_projects.append(entry)

    return {
        "workspaceDir": ws,
        "projectsScanned": len(scanned_projects),
        "projects": scanned_projects,
        "counts": {
            "mixkit_ids": len(mixkit_ids),
            "bgm_ids": len(bgm_ids),
            "freesound_ids": len(freesound_ids),
        },
        "mixkit_ids": sorted(mixkit_ids, key=int),
        "bgm_ids": sorted(bgm_ids, key=int),
        "freesound_ids": sorted(freesound_ids, key=int),
    }


# ==============================================================================
# SUBCOMMAND 1: search-mixkit
# ==============================================================================
def cmd_search_mixkit(args) -> dict:
    blocked = load_blocked_mixkit_ids(args.blocklist)
    slug = urllib_parse.quote(args.query.strip())
    url = f"https://mixkit.co/free-stock-video/{slug}/"
    page = http_get_text(url)

    found = {}
    skipped_blocked = 0
    for m in re.finditer(r'href="/free-stock-video/([a-z0-9-]+)-(\d+)/"', page):
        title_slug, vid_id = m.group(1), m.group(2)
        if vid_id in blocked:
            skipped_blocked += 1
            continue
        if vid_id not in found:
            found[vid_id] = {
                "id": vid_id,
                "title": html.unescape(title_slug.replace("-", " ")),
                "pageUrl": f"https://mixkit.co/free-stock-video/{title_slug}-{vid_id}/",
                "preview1080": f"https://assets.mixkit.co/videos/{vid_id}/{vid_id}-1080.mp4",
                "preview720": f"https://assets.mixkit.co/videos/{vid_id}/{vid_id}-720.mp4",
                "license": "Mixkit Stock Video Free License",
            }
    if not found:
        for m in re.finditer(r'https://assets\.mixkit\.co/videos/(\d+)/\1-(?:1080|720|preview)\.mp4', page):
            vid_id = m.group(1)
            if vid_id in blocked:
                skipped_blocked += 1
                continue
            if vid_id not in found:
                found[vid_id] = {
                    "id": vid_id,
                    "title": f"mixkit-{vid_id}",
                    "pageUrl": f"https://mixkit.co/free-stock-video/{vid_id}/",
                    "preview1080": f"https://assets.mixkit.co/videos/{vid_id}/{vid_id}-1080.mp4",
                    "preview720": f"https://assets.mixkit.co/videos/{vid_id}/{vid_id}-720.mp4",
                    "license": "Mixkit Stock Video Free License",
                }

    items = list(found.values())[: args.limit]
    return {
        "query": args.query,
        "sourceUrl": url,
        "rateLimitRps": MIXKIT_RPS,
        "skippedBlocked": skipped_blocked,
        "count": len(items),
        "items": items,
    }


# ==============================================================================
# SUBCOMMAND 2: grade-broll
# ==============================================================================
def cmd_grade_broll(args) -> dict:
    blocked = load_blocked_mixkit_ids(args.blocklist)
    spec = json.load(open(args.spec, encoding="utf-8"))
    if isinstance(spec, dict) and "clips" in spec:
        clips = spec["clips"]
    elif isinstance(spec, list):
        clips = spec
    else:
        raise ValueError("--spec JSON must be a list of clip dicts or {\"clips\": [...]}")

    w, h = ASPECT_DIMS[args.aspect]
    os.makedirs(args.out_dir, exist_ok=True)
    raw_cache = args.raw_cache or tempfile.mkdtemp(prefix="cinema_raw_")
    os.makedirs(raw_cache, exist_ok=True)

    palette_map = PALETTE_FILTERS.get(args.palette, {})
    results = []
    clip_frames = {}
    seen_ids = set()

    for item in clips:
        name = item["name"]
        out_name = name if name.endswith(".mp4") else f"{name}.mp4"
        max_sec = float(item.get("max_sec", 12))
        reverse_clip = bool(item.get("reverse", False))
        grade_key = item.get("grade", next(iter(palette_map.keys()), "default"))

        if args.custom_filter:
            color_flt = args.custom_filter
        elif grade_key in palette_map:
            color_flt = palette_map[grade_key]
        elif palette_map:
            color_flt = next(iter(palette_map.values()))
        else:
            raise ValueError(f"Unknown palette {args.palette!r}; pass --custom-filter for custom LUT.")

        if "source" in item and item["source"]:
            raw_path = item["source"]
            source_desc = f"Local/AI Hero source ({os.path.basename(raw_path)})"
        elif "id" in item and item["id"]:
            mid = str(item["id"])
            if mid in blocked and not args.allow_blocked:
                raise ValueError(f"Mixkit ID #{mid} ({out_name}) is in --blocklist! Choose a fresh clip or pass --allow-blocked.")
            if mid in seen_ids:
                raise ValueError(f"Duplicate Mixkit ID #{mid} inside spec ({out_name})!")
            seen_ids.add(mid)
            raw_path = os.path.join(raw_cache, f"{mid}.mp4")
            if not (os.path.exists(raw_path) and os.path.getsize(raw_path) > 50000):
                res = download_mixkit_video(mid, raw_path)
            else:
                res = "cached"
            source_desc = f"Mixkit Stock Video #{mid} ({res}, Free License)"
        else:
            raise ValueError(f"Clip {name!r} must specify either 'id' (Mixkit) or 'source' (local path).")

        out_path = os.path.join(args.out_dir, out_name)
        rev_flt = ",reverse" if reverse_clip else ""
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},fps=24,{color_flt}{rev_flt},format=yuv420p"
        )
        run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", raw_path, "-t", f"{max_sec:.3f}",
            "-vf", vf, "-an",
            "-c:v", "libx264", "-crf", "19", "-preset", "fast",
            "-g", "24", "-movflags", "+faststart",
            out_path,
        ])

        pr = run_cmd([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=nb_frames:format=duration",
            "-of", "json", out_path,
        ], capture=True)
        info = json.loads(pr.stdout)
        nb_frames = int(info["streams"][0]["nb_frames"])
        dur_s = round(float(info["format"]["duration"]), 3)
        avg_rgb = measure_clip_avg_rgb(out_path)
        clip_frames[out_name] = nb_frames
        results.append({
            "file": out_name,
            "source": source_desc,
            "grade": grade_key,
            "reverse": reverse_clip,
            "resolution": f"{w}x{h}",
            "fps": 24,
            "frames": nb_frames,
            "durationSec": dur_s,
            "avgRgb": avg_rgb,
        })

    # Write VIDEO-CREDITS.md into out_dir
    credits_path = os.path.join(args.out_dir, "VIDEO-CREDITS.md")
    lines = [
        f"# Graded Cinema B-Roll Credits ({args.aspect}, palette: {args.palette})\n",
        f"Total graded clips: **{len(results)}** (`{w}x{h}`, `24fps`, `-g 24`, muted `-an`).\n",
    ] + [f"- `{r['file']}` — {r['source']} | grade: `{r['grade']}` | `{r['durationSec']}s` (`{r['frames']}f`)" for r in results]
    with open(credits_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    # Optional contact sheet via pure FFmpeg (zero Pillow dependency)
    sheet_path = None
    if args.contact_sheet and results:
        sheet_path = args.contact_sheet
        os.makedirs(os.path.dirname(os.path.abspath(sheet_path)), exist_ok=True)
        tmp_dir = tempfile.mkdtemp(prefix="cinema_thumbs_")
        try:
            thumb_paths = []
            for idx, r in enumerate(results):
                tp = os.path.join(tmp_dir, f"t_{idx:03d}.jpg")
                seek_t = min(2.0, max(0.2, r["durationSec"] * 0.25))
                run_cmd([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{seek_t:.2f}", "-i", os.path.join(args.out_dir, r["file"]),
                    "-frames:v", "1", "-vf", "scale=480:-2", tp,
                ])
                thumb_paths.append(tp)
            cols = min(5, len(thumb_paths))
            rows = math.ceil(len(thumb_paths) / cols)
            run_cmd([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-pattern_type", "glob", "-i", os.path.join(tmp_dir, "t_*.jpg"),
                "-vf", f"tile={cols}x{rows}:margin=4:padding=4:color=0x050807",
                sheet_path,
            ])
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    return {
        "aspect": args.aspect,
        "resolution": f"{w}x{h}",
        "palette": args.palette,
        "count": len(results),
        "creditsPath": credits_path,
        "contactSheet": sheet_path,
        "clipFrames": clip_frames,
        "clips": results,
    }


# ==============================================================================
# SUBCOMMAND 3: audit-cinema
# ==============================================================================
def check_png_hue_purity(png_path: str, palette: str = "phoenix-emerald-gold") -> dict:
    """Palette-aware HSV hue-window purity check via FFmpeg downscaled RGB24 (stdlib-only)."""
    import colorsys
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", png_path, "-vf", "scale=240:180",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    buf = p.stdout
    total_px = max(1, len(buf) // 3)
    sat_thresh, windows = PALETTE_HSV_WINDOWS.get(
        palette, (0.24, [(0.0, 62.0), (120.0, 206.0), (344.0, 360.0)])
    )
    stray_px = 0
    lum_sum = 0.0
    for i in range(0, len(buf), 3):
        r, g, b = buf[i] / 255.0, buf[i + 1] / 255.0, buf[i + 2] / 255.0
        lum_sum += (r + g + b) / 3.0
        h_norm, s, v = colorsys.rgb_to_hsv(r, g, b)
        if s < sat_thresh or v < 0.12:
            continue
        deg = h_norm * 360.0
        if not any(lo <= deg <= hi for lo, hi in windows):
            stray_px += 1
    stray_pct = round(stray_px * 100.0 / total_px, 3)
    return {
        "file": os.path.basename(png_path),
        "totalPx": total_px,
        "strayPx": stray_px,
        "strayPct": stray_pct,
        "avgLuminance": round(lum_sum * 255.0 / total_px, 1),
    }


def cmd_audit_cinema(args) -> dict:
    proj = os.path.abspath(args.project_dir)
    src_dir = os.path.join(proj, "src")
    if not os.path.isdir(src_dir):
        raise ValueError(f"Missing src/ directory in {proj}")

    if args.allowed_hexes:
        allowed_hexes = {h.strip().upper() for h in args.allowed_hexes.split(",") if h.strip()}
    elif args.palette in PALETTE_ALLOWED_HEXES:
        allowed_hexes = set(PALETTE_ALLOWED_HEXES[args.palette])
    else:
        raise ValueError(f"Unknown palette {args.palette!r}; pass --allowed-hexes explicitly.")

    forbidden = list(DEFAULT_PLATFORM_BAIT)
    if args.forbidden_file:
        with open(args.forbidden_file, encoding="utf-8") as f:
            for line in f:
                w = line.strip()
                if w and not w.startswith("#"):
                    forbidden.append(w)

    src_files = sorted(glob.glob(os.path.join(src_dir, "**", "*.ts*"), recursive=True))
    full_src_text = []
    off_palette_hits = []
    forbidden_hits = []
    mobile_font_warnings = []
    all_hexes = set()

    for fp in src_files:
        txt = open(fp, encoding="utf-8").read()
        full_src_text.append(txt)
        rel = os.path.relpath(fp, proj)
        if rel.endswith("CinemaEngine.tsx"):
            continue
        for m in re.finditer(r"#[0-9A-Fa-f]{6}", txt):
            hx = m.group(0).upper()
            all_hexes.add(hx)
            if hx not in allowed_hexes:
                line_no = txt.count("\n", 0, m.start()) + 1
                off_palette_hits.append({"file": rel, "line": line_no, "hex": hx})
        for w in forbidden:
            if w in txt:
                forbidden_hits.append({"file": rel, "word": w})
        if args.aspect in ("3x4", "9x16") and "lib/" not in rel:
            for m in re.finditer(r"fontSize\s*:\s*(\d+)", txt):
                sz = int(m.group(1))
                if 0 < sz < args.min_mobile_font:
                    line_no = txt.count("\n", 0, m.start()) + 1
                    mobile_font_warnings.append({"file": rel, "line": line_no, "fontSize": sz})

    combined_src = "\n".join(full_src_text)

    vid_dir = os.path.join(proj, "public", "videos")
    img_dir = os.path.join(proj, "public", "images")
    videos = sorted(f for f in os.listdir(vid_dir) if f.endswith(".mp4")) if os.path.isdir(vid_dir) else []
    images = sorted(f for f in os.listdir(img_dir) if re.search(r"\.(jpg|jpeg|png|webp)$", f, re.I)) if os.path.isdir(img_dir) else []
    unused_videos = [v for v in videos if v not in combined_src]
    unused_images = [im for im in images if im not in combined_src]

    spot_checks = []
    spot_failures = []
    if args.spots_dir and os.path.isdir(args.spots_dir):
        for png in sorted(glob.glob(os.path.join(args.spots_dir, "*.png"))):
            res = check_png_hue_purity(png, palette=args.palette)
            spot_checks.append(res)
            if res["strayPct"] > args.max_stray_pct:
                spot_failures.append(res)

    passed = (
        len(off_palette_hits) == 0
        and len(forbidden_hits) == 0
        and len(unused_videos) == 0
        and len(unused_images) == 0
        and len(spot_failures) == 0
    )

    return {
        "projectDir": proj,
        "palette": args.palette or "custom",
        "aspect": args.aspect,
        "passed": passed,
        "sourceFilesChecked": len(src_files),
        "uniqueHexesFound": sorted(all_hexes),
        "offPaletteHits": off_palette_hits,
        "forbiddenHits": forbidden_hits,
        "mobileFontWarnings": mobile_font_warnings,
        "videos": {"total": len(videos), "used": len(videos) - len(unused_videos), "unused": unused_videos},
        "images": {"total": len(images), "used": len(images) - len(unused_images), "unused": unused_images},
        "spotHueChecks": {"checked": len(spot_checks), "maxStrayPct": args.max_stray_pct, "failures": spot_failures},
    }


# ==============================================================================
# SUBCOMMAND 4: split-standalone
# ==============================================================================
def read_pcm16_stereo(path: str) -> array.array:
    with wave.open(path, "rb") as w:
        assert w.getnchannels() == 2 and w.getsampwidth() == 2 and w.getframerate() == 48000, (
            f"Expected 48kHz stereo PCM16 WAV: {path}"
        )
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
        return a


def write_pcm16_stereo(path: str, arr: array.array) -> None:
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes(arr.tobytes())


def find_deepest_silent_pocket(audio_path: str, win_start: float, win_end: float) -> float:
    """Scan 20ms RMS bins inside [win_start, win_end] and return center of deepest silent run."""
    tmp_f = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_wav = tmp_f.name
    tmp_f.close()
    try:
        run_cmd([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{win_start:.3f}", "-t", f"{max(0.5, win_end - win_start):.3f}",
            "-i", audio_path, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", tmp_wav,
        ])
        with wave.open(tmp_wav, "rb") as w:
            sr = w.getframerate()
            raw = w.readframes(w.getnframes())
        samps = struct.unpack(f"<{len(raw)//2}h", raw)
        step = int(sr * 0.02)
        bins = []
        for i in range(0, max(1, len(samps) - step), step):
            chunk = samps[i:i + step]
            rms = math.sqrt(sum(s * s for s in chunk) / len(chunk)) / 32768.0
            db = 20.0 * math.log10(max(rms, 1e-6))
            bins.append((win_start + (i + step * 0.5) / sr, db))

        # Find longest contiguous run below -55 dB; else minimum-RMS bin
        best_run = []
        cur_run = []
        for t_val, db in bins:
            if db <= -55.0:
                cur_run.append((t_val, db))
            else:
                if len(cur_run) > len(best_run):
                    best_run = cur_run
                cur_run = []
        if len(cur_run) > len(best_run):
            best_run = cur_run

        if best_run:
            mid = best_run[len(best_run) // 2][0]
        else:
            mid = min(bins, key=lambda x: x[1])[0]
        # Snap cleanly to exact 24fps frame boundary
        return round(mid * 24.0) / 24.0
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)


def loudnorm_two_pass(in_wav: str, out_m4a: str, target_i: float = -16.4, target_tp: float = -1.5, target_lra: float = 7.0) -> None:
    p1 = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-i", in_wav,
         "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
         "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True,
    )
    st = json.loads(re.findall(r"\{[\s\S]*?\}", p1.stderr)[-1])
    flt = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
        f"offset={st['target_offset']}:linear=true:print_format=summary"
    )
    run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", in_wav,
        "-af", flt, "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", out_m4a,
    ])


def measure_loudness(path: str) -> dict:
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-vn",
         "-af", "loudnorm=I=-16.4:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True,
    )
    st = json.loads(re.findall(r"\{[\s\S]*?\}", p.stderr)[-1])
    return {
        "LUFS": round(float(st["input_i"]), 2),
        "TP_dBFS": round(float(st["input_tp"]), 2),
        "LRA": round(float(st["input_lra"]), 2),
    }


def video_stream_md5(path: str) -> str:
    return run_cmd(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", path,
         "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"],
        capture=True,
    ).stdout.strip()


def cmd_split_standalone(args) -> dict:
    parts = args.cut_window.split(":")
    if len(parts) != 2:
        raise ValueError("--cut-window must be START_SEC:END_SEC (e.g. 1295.5:1297.5)")
    win_start, win_end = float(parts[0]), float(parts[1])
    if win_end <= win_start:
        raise ValueError("--cut-window END must be greater than START")

    cut_sec = find_deepest_silent_pocket(args.nobgm_audio, win_start, win_end)
    xfade_sec = 0.625  # 15 frames at 24fps
    tail_sec = float(args.tail_sec)
    tail_frames = int(round(tail_sec * 24.0))
    total_sec = cut_sec + tail_sec - xfade_sec

    # Probe source dimensions
    pr_src = run_cmd([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "json", args.main_video,
    ], capture=True)
    src_s = json.loads(pr_src.stdout)["streams"][0]
    w, h = int(src_s["width"]), int(src_s["height"])

    out_main = f"{args.out_prefix}.mp4"
    out_nobgm = f"{args.out_prefix}-nobgm.mp4"
    os.makedirs(os.path.dirname(os.path.abspath(out_main)), exist_ok=True)
    tmp_dir = tempfile.mkdtemp(prefix="cinema_split_")

    try:
        # 1. Supersampled closing brand logo clip (2x zoompan -> crisp motion, 0 freeze hits, <0.5s curtain fade)
        logo_clip = os.path.join(tmp_dir, "logo_tail.mp4")
        vf_logo = (
            f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,crop={w*2}:{h*2},"
            f"zoompan=z='1+0.00055*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={tail_frames}:s={w}x{h}:fps=24,"
            f"fade=t=out:st={max(0.2, tail_sec - 0.35):.3f}:d=0.35,format=yuv420p"
        )
        run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-i", args.logo_image,
            "-vf", vf_logo, "-t", f"{tail_sec:.6f}", "-r", "24",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            logo_clip,
        ])

        # 2. Seamless unified video stream with xfade into closing emblem
        v_only = os.path.join(tmp_dir, "video_only.mp4")
        run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-t", f"{cut_sec:.6f}", "-i", args.main_video,
            "-i", logo_clip,
            "-filter_complex",
            f"[0:v]setpts=PTS-STARTPTS,fps=24[v0];"
            f"[1:v]setpts=PTS-STARTPTS,fps=24[v1];"
            f"[v0][v1]xfade=transition=fade:duration={xfade_sec:.6f}:offset={cut_sec - xfade_sec:.6f},format=yuv420p[vout]",
            "-map", "[vout]", "-an",
            "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-r", "24", "-movflags", "+faststart",
            v_only,
        ])

        # 3. Main audio: pure-Python 120ms PCM crossfade into warm BGM resolution + optional chime
        tail_dur = total_sec - cut_sec + 0.12
        bgm_dur = float(run_cmd(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", args.bgm_file],
            capture=True,
        ).stdout.strip())
        bgm_seek = 60.0 if bgm_dur > 70.0 else 0.0
        tail_main_wav = os.path.join(tmp_dir, "tail_main.wav")
        if args.chime_file:
            run_cmd([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{bgm_seek:.2f}", "-t", f"{tail_dur:.6f}", "-i", args.bgm_file,
                "-i", args.chime_file,
                "-filter_complex",
                f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.26,"
                f"afade=t=in:st=0:d=0.40,afade=t=out:st={max(0.5, tail_dur - 2.4):.3f}:d=2.4[abgm];"
                f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22,adelay=280|280[ach];"
                f"[abgm][ach]amix=inputs=2:duration=first:normalize=0,atrim=0:{tail_dur:.6f}[tout]",
                "-map", "[tout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", tail_main_wav,
            ])
        else:
            run_cmd([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{bgm_seek:.2f}", "-t", f"{tail_dur:.6f}", "-i", args.bgm_file,
                "-af", f"aresample=48000,aformat=channel_layouts=stereo,volume=0.26,"
                       f"afade=t=in:st=0:d=0.40,afade=t=out:st={max(0.5, tail_dur - 2.4):.3f}:d=2.4",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", tail_main_wav,
            ])

        bridge_start = max(0.0, cut_sec - 2.0)
        main_head = os.path.join(tmp_dir, "main_head.wav")
        main_br_src = os.path.join(tmp_dir, "main_br_src.wav")
        main_br = os.path.join(tmp_dir, "main_br.wav")
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.main_video, "-vn",
                 "-t", f"{bridge_start:.6f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", main_head])
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{bridge_start:.6f}",
                 "-t", f"{cut_sec - bridge_start:.6f}", "-i", args.main_video, "-vn",
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", main_br_src])

        b_arr = read_pcm16_stereo(main_br_src)
        t_arr = read_pcm16_stereo(tail_main_wav)
        xf_frames = min(int(round(0.12 * 48000)), len(b_arr) // 2, len(t_arr) // 2)
        xf_samps = xf_frames * 2
        out_arr = array.array("h", b_arr[:-xf_samps])
        for i in range(xf_frames):
            w2 = i / float(max(1, xf_frames))
            w1 = 1.0 - w2
            for ch in (0, 1):
                idx = i * 2 + ch
                val = int(round(b_arr[len(b_arr) - xf_samps + idx] * w1 + t_arr[idx] * w2))
                out_arr.append(max(-32768, min(32767, val)))
        out_arr.extend(t_arr[xf_samps:])
        target_samps = int(round((total_sec - bridge_start) * 48000)) * 2
        if len(out_arr) > target_samps:
            del out_arr[target_samps:]
        elif len(out_arr) < target_samps:
            out_arr.extend([0] * (target_samps - len(out_arr)))
        write_pcm16_stereo(main_br, out_arr)

        main_list = os.path.join(tmp_dir, "main.txt")
        with open(main_list, "w") as f:
            f.write(f"file '{main_head}'\nfile '{main_br}'\n")
        main_raw = os.path.join(tmp_dir, "main_raw.wav")
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
                 "-i", main_list, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", main_raw])
        main_m4a = os.path.join(tmp_dir, "main_norm.m4a")
        loudnorm_two_pass(main_raw, main_m4a)

        # 4. No-BGM audio: clean fade + silence/chime tail -> two-pass EBU R128
        nb_body = os.path.join(tmp_dir, "nb_body.wav")
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.nobgm_audio, "-vn",
                 "-t", f"{cut_sec:.6f}", "-af", f"afade=t=out:st={max(0.0, cut_sec - 0.08):.3f}:d=0.08",
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", nb_body])
        nb_tail_dur = total_sec - cut_sec
        nb_tail = os.path.join(tmp_dir, "nb_tail.wav")
        if args.chime_file:
            run_cmd([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-t", f"{nb_tail_dur:.6f}", "-i", "anullsrc=r=48000:cl=stereo",
                "-i", args.chime_file,
                "-filter_complex",
                f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22,adelay=160|160[ach];"
                f"[0:a][ach]amix=inputs=2:duration=first:normalize=0,atrim=0:{nb_tail_dur:.6f}[tout]",
                "-map", "[tout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", nb_tail,
            ])
        else:
            run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                     "-f", "lavfi", "-t", f"{nb_tail_dur:.6f}", "-i", "anullsrc=r=48000:cl=stereo",
                     "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", nb_tail])
        nb_list = os.path.join(tmp_dir, "nb.txt")
        with open(nb_list, "w") as f:
            f.write(f"file '{nb_body}'\nfile '{nb_tail}'\n")
        nb_raw = os.path.join(tmp_dir, "nb_raw.wav")
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
                 "-i", nb_list, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", nb_raw])
        nb_m4a = os.path.join(tmp_dir, "nb_norm.m4a")
        loudnorm_two_pass(nb_raw, nb_m4a)

        # 5. Bit-identical dual mux
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                 "-i", v_only, "-i", main_m4a, "-map", "0:v:0", "-map", "1:a:0",
                 "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", out_main])
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                 "-i", v_only, "-i", nb_m4a, "-map", "0:v:0", "-map", "1:a:0",
                 "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", out_nobgm])

        # 6. Full broadcast verification
        pr = run_cmd([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,nb_frames:format=duration",
            "-of", "json", out_main,
        ], capture=True)
        info = json.loads(pr.stdout)
        vs = info["streams"][0]
        dur_s = float(info["format"]["duration"])
        md5_m = video_stream_md5(out_main)
        md5_n = video_stream_md5(out_nobgm)
        l_main = measure_loudness(out_main)
        l_nb = measure_loudness(out_nobgm)

        fz = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", out_main, "-vf", "freezedetect=n=0.001:d=2.0", "-an", "-f", "null", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True,
        )
        fz_hits = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", fz.stderr)]
        bk = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", out_main, "-vf", "blackdetect=d=0.5:pix_th=0.05", "-an", "-f", "null", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True,
        )
        bk_hits = [float(x) for x in re.findall(r"black_start: ([0-9.]+)", bk.stderr)]

        # 6-tile ending QA strip via pure FFmpeg
        ending_strip = f"{args.out_prefix}_ending_6.jpg"
        times = [max(0.0, cut_sec - 8.5), max(0.0, cut_sec - 3.0), max(0.0, cut_sec - 0.7),
                 cut_sec - 0.1, cut_sec + 1.5, max(0.0, total_sec - 0.6)]
        for idx, ts in enumerate(times):
            run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                     "-ss", f"{ts:.3f}", "-i", out_main, "-frames:v", "1", "-vf", "scale=480:-2",
                     os.path.join(tmp_dir, f"e_{idx}.jpg")])
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                 "-pattern_type", "glob", "-i", os.path.join(tmp_dir, "e_*.jpg"),
                 "-vf", "tile=3x2:margin=4:padding=4:color=0x050807", ending_strip])

        passed = (md5_m == md5_n) and len(fz_hits) == 0 and len(bk_hits) == 0
        return {
            "passed": passed,
            "mainVideo": out_main,
            "nobgmVideo": out_nobgm,
            "endingStrip": ending_strip,
            "silentPocketCutSec": round(cut_sec, 3),
            "durationSec": round(dur_s, 3),
            "durationMin": round(dur_s / 60.0, 2),
            "resolution": f"{vs['width']}x{vs['height']}",
            "fps": vs["r_frame_rate"],
            "nbFrames": int(vs["nb_frames"]),
            "videoStreamMD5": md5_m,
            "videoBitIdentical": md5_m == md5_n,
            "mainAudio": l_main,
            "nobgmAudio": l_nb,
            "freezedetectHits": len(fz_hits),
            "freezeStarts": fz_hits,
            "blackdetectHits": len(bk_hits),
            "blackStarts": bk_hits,
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cinema_pipeline.py",
        description="Cinema B-Roll Long-Form V2.0 CLI (build-blocklist | search-mixkit | grade-broll | audit-cinema | split-standalone)",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p0 = sub.add_parser("build-blocklist", help="Scan sibling video projects to build cross-workspace asset blocklist JSON")
    p0.add_argument("--workspace-dir", required=True, help="Parent directory containing video project folders")
    p0.add_argument("--exclude-dir", action="append", default=[], help="Optional project path(s) to exclude (e.g. current project)")
    p0.add_argument("--output", required=True, help="Output asset_blocklist.json path")

    p1 = sub.add_parser("search-mixkit", help="Search Mixkit royalty-free live-action stock videos (<= 1 req/s)")
    p1.add_argument("--query", required=True, help="Search keywords (e.g. 'microscope cells')")
    p1.add_argument("--limit", type=int, required=True, help="Maximum number of clips to return")
    p1.add_argument("--blocklist", default=None, help="Optional asset_blocklist.json path to auto-skip already-used Mixkit IDs")
    p1.add_argument("--output", required=True, help="Output JSON file path")

    p2 = sub.add_parser("grade-broll", help="Batch download & FFmpeg 4-color LUT grade live-action B-roll or AI Hero Shots")
    p2.add_argument("--spec", required=True, help="Input JSON clip spec list")
    p2.add_argument("--aspect", required=True, choices=list(ASPECT_DIMS.keys()), help="Target aspect ratio")
    p2.add_argument("--palette", required=True, help="Palette preset (phoenix-emerald-gold | daylight-glacier-amber | sunlit-kinfolk | notebook-ink-teal | obsidian-gold | obsidian-emerald | custom)")
    p2.add_argument("--out-dir", required=True, help="Output directory for graded MP4 files")
    p2.add_argument("--output", required=True, help="Output JSON report path")
    p2.add_argument("--blocklist", default=None, help="Optional asset_blocklist.json path to reject reused Mixkit IDs")
    p2.add_argument("--allow-blocked", action="store_true", help="Bypass blocklist check when intentional")
    p2.add_argument("--custom-filter", default=None, help="Custom FFmpeg color filter chain when --palette custom")
    p2.add_argument("--raw-cache", default=None, help="Optional directory to cache raw Mixkit downloads")
    p2.add_argument("--contact-sheet", default=None, help="Optional output JPG path for visual inspection sheet")

    p3 = sub.add_parser("audit-cinema", help="Audit 4-color compliance, 100% asset usage, forbidden words, HSV spot hues & mobile font floor")
    p3.add_argument("--project-dir", required=True, help="Path to Remotion project root")
    p3.add_argument("--palette", default="phoenix-emerald-gold", help="Allowed palette preset name")
    p3.add_argument("--aspect", default="16x9", choices=list(ASPECT_DIMS.keys()), help="Target aspect ratio (enables mobile font linter on 3x4/9x16)")
    p3.add_argument("--min-mobile-font", type=int, default=24, help="Warning threshold for small font sizes in vertical 3x4/9x16 components (default 24)")
    p3.add_argument("--max-stray-pct", type=float, default=1.0, help="Max stray HSV pixel percentage per spot PNG (default 1.0%%)")
    p3.add_argument("--allowed-hexes", default=None, help="Comma-separated explicit allowed hex colors (overrides --palette)")
    p3.add_argument("--forbidden-file", default=None, help="Optional newline-separated forbidden words file")
    p3.add_argument("--spots-dir", default=None, help="Optional directory of Spot QA PNGs for HSV hue purity check")
    p3.add_argument("--output", required=True, help="Output JSON audit report path")

    p4 = sub.add_parser("split-standalone", help="Split self-contained dual masters at deepest silent pocket with closing emblem")
    p4.add_argument("--main-video", required=True, help="Source Main MP4 (with BGM + VO)")
    p4.add_argument("--nobgm-audio", required=True, help="Source No-BGM WAV or MP4 matching --main-video timeline")
    p4.add_argument("--cut-window", required=True, help="Search window START:END in seconds (e.g. 1295.5:1297.5)")
    p4.add_argument("--logo-image", required=True, help="Closing brand emblem image path")
    p4.add_argument("--bgm-file", required=True, help="BGM audio file for smooth closing swell & fade")
    p4.add_argument("--chime-file", default=None, help="Optional closing chime SFX path")
    p4.add_argument("--tail-sec", type=float, default=4.5, help="Closing brand emblem duration in seconds (default 4.5)")
    p4.add_argument("--out-prefix", required=True, help="Output file prefix (creates <prefix>.mp4 & <prefix>-nobgm.mp4)")
    p4.add_argument("--output", required=True, help="Output JSON broadcast report path")

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "build-blocklist":
            data = cmd_build_blocklist(args)
        elif args.command == "search-mixkit":
            data = cmd_search_mixkit(args)
        elif args.command == "grade-broll":
            data = cmd_grade_broll(args)
        elif args.command == "audit-cinema":
            data = cmd_audit_cinema(args)
        elif args.command == "split-standalone":
            data = cmd_split_standalone(args)
        else:
            print(f"Unknown command: {args.command}", file=sys.stderr)
            sys.exit(1)

        write_json_output(data, args.output)
        if isinstance(data, dict) and data.get("passed") is False:
            print("Audit/verification failed — inspect JSON report for details.", file=sys.stderr)
            sys.exit(1)
    except Exception as e:
        print(f"Error ({args.command}): {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
