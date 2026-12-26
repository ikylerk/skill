---
name: cinema-broll-longform
description: >-
  End-to-end theatrical cinema video production studio (V2.0) for 16:9 long-form
  documentaries and 3:4 / 9:16 vertical opinion essays or notebook lessons in Remotion
  (24fps). Unifies 4 strict 4-color palettes (Dark Emerald-Gold, High-Key Daylight
  Glacier-Amber, Sunlit Kinfolk, Notebook Ink-Teal), cross-workspace asset blocklist
  governance (`build-blocklist`), hybrid live B-roll + AI Hero Shot sourcing & FFmpeg
  LUT grading, reusable parameterized Motion Primitives (`MotionPrimitives.tsx`),
  V3.0 bilingual & cross-lingual English TTS with persistent in-memory Whisper worker
  and auto char-level alignment (`align.json`) for Word-Driven Motion, automated audio
  & HSV palette-purity / mobile readability auditing, and EBU R128 broadcast dual-master
  delivery. 制作 16:9 电影感实拍长片、3:4 / 9:16 竖版观点短片（Dan Koe / Kinfolk 视觉论文）与教学笔记视频；
  若制作产品宣传片、真实网页截图动效、125 张单镜头配方卡或仅处理已有视频音效，请使用兄弟技能 `rk-video`。
---

# Cinema B-Roll Long-Form Production (`cinema-broll-longform` · V2.0)

## Overview

Produces broadcast-grade, non-PPT Remotion films across **16:9 (`1920x1080`)**, **3:4 (`1080x1440`)**, and **9:16 (`1080x1920`)** at `24fps`. Synthesizes all four generations of production craft into a **Theme-Token + Reusable Primitive + Word-Driven Motion** architecture so new films take minutes of structured configuration instead of thousands of lines of bespoke TSX.

## Scope & Boundary vs Sibling Skill `rk-video`

| Dimension | `cinema-broll-longform` *(this skill)* | `rk-video` *(`video/rk-video/`)* |
|---|---|---|
| **Primary Genre** | 16:9 long-form documentaries, 3:4 / 9:16 vertical opinion essays & notebook lessons | Web / desktop product promo videos, Ink Press template, single-shot motion effects |
| **Visual Source** | `>=70%` live-action B-roll (4-color LUT graded) + 3–5 AI Hero Shots + Mind Canvas primitives (`SafeCinemaVideo`) | Real 2x/4x webpage screenshots (`PageCam`), 125 shot recipe cards (`demos/`), framed video cards (`ClipCard`) |
| **Canvas & FPS** | `16:9`, `3:4`, `9:16` at **`24fps`** | `16:9` (`1920x1080`) at **`30fps`** |
| **Narration & Subtitles** | Voiceover-driven (V3.0 bilingual/English TTS + `align.json`), borderless `TheatricalSubtitle` (`36–44px`), continuous BGM ducking | BGM beat-sync driven (`librosa` grid), punchy promo captions (Q11 `>=56px` / `Caption` info-strip) |
| **Dual-Master Delivery** | Single silent H.264 render + 2× PCM16 WAV + two-pass EBU R128 (`-16.4 LUFS`) + stream-copy mux (**bit-identical video MD5**) | Remotion `--props=props-nobgm.json` two-pass render (best for short 15–60s promos) |

> **Routing rule**: If the user asks for a web/desktop product demo from real page screenshots, Ink Press reproduction, a specific shot card from the 125-card gallery, or standalone SFX search/alignment on an existing video, hand off to **`rk-video`**.

## Dependencies & Shared Capabilities

- **`rk-video`** *(sibling skill in `video/rk-video/`, compatible with standalone `video-shotcraft`)*:
  - **Freesound SFX sourcing & provenance**: `assets/scripts/sfx-source.py` + `references/sfx-sourcing.md` (`FREESOUND-CREDITS.md`, `audio-manifest.json`).
  - **Two-offset SFX alignment theory**: `references/sound-design.md §4.6` (source peak lag + measured AAC priming offset, supported directly by `CinemaEngine.tsx`'s `sfxFrom()`).
  - **Independent clean-context audit gate**: `references/final-review.md` (frame-numbered third-party review before final delivery).
  - **Optional post-delivery tools**: single-shot kinetic cards (`demos/`), multi-track `workbench/`, `jianying-export/`, and `publish/upload_post.py`.
- **`uv`**: Required runtime for executing `scripts/cinema_pipeline.py` (`uv run`).
- **Local MLX Voice Runtime** *(optional, for TTS synthesis)*: Qwen3-TTS (`Qwen3-TTS-12Hz-1.7B-Base-8bit`) + `faster_whisper` for `scripts/kyle_voice_pipeline.py`. Configure via environment variables (`CINEMA_VOICE_RUNTIME`, `CINEMA_VOICE_REF_WAV`, `CINEMA_VOICE_REF_TEXT`) or a local gitignored `assets/voice_profile.json` (see [assets/voice_profile.example.json](./assets/voice_profile.example.json)). You may also bring pre-recorded narration MP3s directly.

## Quick Start (Lock 5 Parameters Before Writing Code)

1. **Aspect Ratio & Target Matrix**: `16x9` (`1920x1080`), `3x4` (`1080x1440`), or `9x16` (`1080x1920`). Design shots cleanly so one script can compile to multiple formats (long-form master + 30–45s high-hook clips + carousel stills).
2. **Theme Preset (Strict 4-Color System)**:
   - `daylight-glacier-amber` *(High-Key 16:9 Flagship)*: Slate-Ink + Alabaster + Swiss Glacier Aqua + Sunlit Dawn Amber.
   - `sunlit-kinfolk` *(Bright 3:4 Editorial Essay)*: Warm Ivory `#FAF7F2` + Espresso Ink `#1D1C1A` + Terracotta `#C8502A` + Botanical Teal `#1F6E61`.
   - `notebook-ink-teal` *(3:4 Teaching Notebook)*: Paper White + Ink Black + Vermilion `#D9502B` + Studio Teal `#1E7B72`.
   - `phoenix-emerald-gold` *(Dark Cinema Editorial)*: Obsidian Black `#050807` + Pearl White + Imperial Emerald + Champagne Gold.
3. **Audience & Narrative Format**: Executive Flagship / Dan Koe Visual Essay / Notebook Teaching (`~55%` B-roll + progressive learning maps) / Plain-English Beginner. See [narrative-and-voice-playbook.md](./references/narrative-and-voice-playbook.md).
4. **Voiceover Persona (`V3.0`)**:
   - `--persona silky_exec` *(default, `4.30 syl/s`)* — poised executive narration.
   - `--persona natural_conv` *(`5.15 syl/s`, `temp=0.64`, `top_p=0.88`)* — relaxed founder face-to-face conversational cadence.
   - `--persona epic_doc` *(`4.05 syl/s`)* — weighty documentary gravitas.
   - `--lang english` *(auto-detected if zero CJK)* — pure `x-vector` cross-lingual speaker-lock (`ref_text=None`, ECAPA-TDNN cosine gate).
5. **Cross-Workspace Asset Governance**: Always run `build-blocklist` first when producing inside a multi-project workspace so zero Mixkit/BGM/SFX IDs ever collide with prior films.

---

## Workflow & Utility Scripts

Always run `cinema_pipeline.py` with `uv run` (never bare `python` or `python3`). Replace `<skill-dir>` with your installed path to `cinema-broll-longform`. All commands emit structured JSON to `--output`.

### 1. Build Cross-Workspace Asset Blocklist (`build-blocklist`)
Scans sibling projects' `VIDEO-CREDITS.md`, `BGM-CREDITS.md`, `FREESOUND-CREDITS.md`, and `*broll*.json` files into a unified blocklist:

```bash
uv run <skill-dir>/scripts/cinema_pipeline.py build-blocklist \
  --workspace-dir <workspace-dir> \
  --exclude-dir <current-project-dir> \
  --output out/qa/asset_blocklist.json
```

### 2. Discover Fresh B-Roll & Plan Hybrid Hero Shots (`search-mixkit`)
Pass `--blocklist` so already-used Mixkit IDs are automatically skipped:

```bash
uv run <skill-dir>/scripts/cinema_pipeline.py search-mixkit \
  --query "sunlit modern architecture" \
  --limit 15 \
  --blocklist out/qa/asset_blocklist.json \
  --output /tmp/mixkit_arch.json
```

**Hybrid Visual Supply Chain Rule (Breaking the Stock Ceiling)**:
- Keep `~70%` live-action stock footage (Mixkit/Pexels/Coverr) for grounded reality pacing.
- Reserve **3–5 Hero Conceptual Beats** per film for **AI-Generated Bespoke Video / 4-Color Art Plates** (Veo / Kling / Runway / Imagen passed via `{"source": "/abs/path/hero.mp4", ...}`) or **3D WebGL/scientific visualizations**—never force generic coffee/pill stock clips to carry a signature metaphor.

### 3. Batch-Download & 4-Color LUT Grade (`grade-broll`)
Supports Mixkit IDs (`"id"`), local/AI Hero files (`"source"`), real FFmpeg reverse shots (`"reverse": true`), automatic blocklist enforcement, `avgRgb` luminance telemetry, and automatic `VIDEO-CREDITS.md` + contact sheet generation:

```bash
uv run <skill-dir>/scripts/cinema_pipeline.py grade-broll \
  --spec scripts/broll_spec.json \
  --aspect 3x4 \
  --palette sunlit-kinfolk \
  --blocklist out/qa/asset_blocklist.json \
  --out-dir public/videos \
  --contact-sheet out/qa/broll_contact_sheet.jpg \
  --output out/qa/broll-grade-report.json
```

### 4. Synthesize `V3.0` Voiceover + Char-Level Alignment (`kyle_voice_pipeline.py`)
Built-in **Persistent In-Memory Whisper Worker** (zero repeated 244MB cold model loads), automatic `out/qa/align.json` character-level timestamps for Word-Driven Motion, and automated `flaggedForEarCheck` QA shortlist.

The script auto-discovers `voice-runtime` from `Path(sys.prefix).parent` when executed via `<voice-runtime>/venv/bin/python`, or from `CINEMA_VOICE_RUNTIME` / `--runtime-base`. Reference voiceprint is loaded from `--ref-wav` / `CINEMA_VOICE_REF_WAV` / local `assets/voice_ref.wav` (with matching `.json` profile):

```bash
"$VOICE_PYTHON" <skill-dir>/scripts/kyle_voice_pipeline.py \
  --segments scripts/segments.json \
  --persona natural_conv \
  --out-dir public/audio/vo \
  --raw-dir out/qa/vo_raw
```

- **Environment Health Check**: Run `"$VOICE_PYTHON" <skill-dir>/scripts/kyle_voice_pipeline.py --check` anytime to verify reference WAV, `refText`, model weights, and `faster_whisper`.
- **Targeted QA Gate**: Inspect `flaggedForEarCheck` in `vo-manifest.json` first and ear-audition `audition_part1.mp3` / `audition_part2.mp3` before locking `src/data/timeline.ts`. Re-roll single flagged takes via `--only sXX --force --seed-offset 500`.

### 5. Build Scenes with Unified Engine + Reusable Primitives (Anti-Bloat Rule)
Copy **`resources/CinemaEngine.tsx`** and **`resources/MotionPrimitives.tsx`** into `src/lib/`:
- **Anti-17k-LOC Sprawl Rule**: NEVER hand-code 1,000–2,000 lines of bespoke one-off SVG per film when a reusable primitive fits. Compose diagrams from `MotionPrimitives.tsx` (`MindCanvasFrame`, `TheStopBeat`, `StrikeThroughReframe`, `StepLadderCard`, `ScissorsCompareCard`, `ChecklistTakeawayCard`) + `THEMES[palette]`.
- **Word-Driven Motion**: Use `useWordTrigger(wordTimeSec)` and `<Swash wordTimeSec={...} />` anchored to `out/qa/align.json` so curves, highlights, and beat cuts land on the exact millisecond a key phrase is spoken.
- **Typography & Mobile-First Discipline**:
  - Default title position is **`upper-left`** (F-pattern, frees visual subject & bottom subtitle zone).
  - Borderless bottom cinema subtitles (`TheatricalSubtitle`) automatically **omit tiny italic English sub-lines on `3:4` / `9:16`** unless `showEnglishSub={true}`, preventing mobile visual clutter.
  - Keep vertical diagram body copy **`>= 24px`** and concise (`<= 25` chars per beat; split dense frameworks into progressive spotlight steps).
- **Audio Continuity & SFX Sync**:
  - Use `buildMergedSpeechSpans()` + `computeContinuousDuck(..., 0.72)`, `computeAudioDrop()` for `THE STOP` silence cliffs, and `48–52f` sinusoidal BGM movement crossfades.
  - Source SFX via sibling `rk-video`'s `assets/scripts/sfx-source.py` (generating `FREESOUND-CREDITS.md` + `audio-manifest.json`) and align transients with `sfxFrom(targetPeakFrame, peakOffsetFrames, outputAudioOffsetFrames)` (matching `rk-video/references/sound-design.md §4.6`).

### 6. Pre-Render Hard Audit (`audit-cinema`)
Verifies `0` off-palette hexes, `100%` video/image asset usage, `0` forbidden words, **palette-aware HSV pixel hue purity** (`strayPct <= 1.0%`), and **vertical mobile font-size floor** (`--min-mobile-font 24`):

```bash
uv run <skill-dir>/scripts/cinema_pipeline.py audit-cinema \
  --project-dir <current-project-dir> \
  --palette sunlit-kinfolk \
  --aspect 3x4 \
  --spots-dir <current-project-dir>/out/qa/spots \
  --output <current-project-dir>/out/qa/cinema-audit.json
```

Also render a multi-tile Spot QA contact sheet (`npx remotion still`) and visually verify top safe margin (`>= 6.5%` height), bottom safe-stage fill above captions, and zero visual glitches.

### 7. Broadcast Dual-Master Delivery & Optional Standalone Split (`split-standalone`)
Owned directly by `cinema-broll-longform` for long-form efficiency and broadcast parity:
1. Render **silent H.264 video once** (`--muted`) + **Main PCM16 WAV** (VO + SFX + BGM) + **No-BGM PCM16 WAV** (VO + SFX only).
2. Run **two-pass EBU R128 loudnorm** (`-16.4 LUFS`, `TP <= -1.0 dBFS`, `LRA 7`) on both audio tracks and stream-copy mux (`-c:v copy -c:a copy`) into `<name>.mp4` and `<name>-nobgm.mp4` so both masters guarantee **bit-identical H.264 video stream MD5**.
3. Verify `freezedetect=0`, `blackdetect=0`, loudness metrics, and run an independent clean-context final review (referencing sibling `rk-video`'s `references/final-review.md`).
4. Use `split-standalone` to slice self-contained editions at the deepest silent pocket with a closing brand emblem and automatic verification.

---

## Rate Limiting & Common Mistakes

- **Mixkit endpoints**: Enforced at `<= 1 req/s` via cross-process lock (`/tmp/cinema_broll_mixkit.lock`), exponential backoff on `429/5xx`, automatic `1080p -> 720p` fallback, and macOS keychain `curl` TLS fallback.
- **Frame-0 cover**: Always render `isFirst ? 1 : springValue` on Frame 0 so `cover-f0.png` is 100% crisp immediately.
- **Zero black-flash transitions**: Keep outgoing shots at `opacity: 1` (`fadeOut = 0`) for `+10f` while incoming shots dissolve in on top.
- **Zero freeze hits**: Wrap long shots in `<Loop durationInFrames={avail}>` (`SafeCinemaVideo`) and wrap all mind canvases in `MindCanvasFrame` (built-in crane zoom + specular sweep).
- **TTS guardrails**: Never put raw `&` in `tts`; never pass Chinese `ref_text` in English mode (always use `--lang english` or `--lang auto` pure `x-vector`); never time-stretch or pitch-shift TTS outputs.
