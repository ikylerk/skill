# Narrative, Audience-Tier & Bilingual Voice Playbook (V2.0)

Reference guide for scripting, pacing, visual framing, and `V3.0` bilingual / cross-lingual voice synthesis in `cinema-broll-longform`.

---

## 1. Four Proven Format & Audience Tiers

Lock the tier before drafting a single sentence:

| Dimension | Executive / Flagship (`16:9` 纪录片) | Dan Koe 视觉论文 (`3:4` 小红书/视频号) | Notebook 教学笔记 (`3:4` 边听边学) | Plain-English Beginner (`16:9`/`3:4` 科普) |
|---|---|---|---|---|
| **Opening 15s** | Worldview tension ("when wealth is solved, biological entropy is the only scarcity"). | Second-person psychological mirror + sharp reframe ("连 90 天都留不住人，凭什么谈 100 岁？"). | Clear 4-station route map so viewers know where they are and what they will learn. | Blunt everyday question ("skip jargon — what real problem does it solve?"). |
| **Visual Budget** | `>=78%` live B-roll + 3–5 AI Hero Shots + 3–7 Mind Canvases. | `>=75%` live B-roll + 3–4 Dan Koe Mind Canvases + `THE STOP` silence cliff. | `~55%` live B-roll + `~45%` progressive learning diagrams + 1-line takeaway cards. | `>=75%` live B-roll + 1:1 anatomical/mechanism visuals + metaphor cards. |
| **Recommended Theme** | `daylight-glacier-amber` or `phoenix-emerald-gold` | `sunlit-kinfolk` or `phoenix-emerald-gold` | `notebook-ink-teal` | `sunlit-kinfolk` or `phoenix-emerald-gold` |
| **Voice Persona** | `natural_conv` or `epic_doc` | `silky_exec` or `natural_conv` | `natural_conv` | `silky_exec` |
| **Target Length** | `7–15 min` multi-act film | `3.5–7 min` single-thesis essay | `4–6 min` structured lesson | `35–45s` clips or `3–8 min` explainer |

---

## 2. Mobile-First Readability & Anti-Fatigue Visual Rules

1. **No Micro-Text Walls on `3:4` / `9:16`**: Body copy inside vertical mind canvases MUST be **`>= 24px`** (enforced by `audit-cinema --min-mobile-font 24`), with at most `25` Chinese characters per progressive beat. Split complex 3×3 frameworks into sequential spotlight steps (`StepLadderCard` with `activeIndex`) instead of cramming 9 boxes onto one mobile frame.
2. **Clean Mobile Subtitles (vs Product Promo Captions)**:
   - On `3:4` and `9:16`, `TheatricalSubtitle` defaults `showEnglishSub={false}` so viewers read crisp `36–42px` borderless continuous narration captions without tiny 14–16px italic English cluttering the bottom band. Keep bilingual subtitles for `16:9` widescreen flagship films where screen width supports `38–44px` ZH + `20px` EN cleanly.
   - *Boundary vs sibling `rk-video` Q11*: `rk-video`'s `>= 56px` rule targets short 15–60s product promo impact titles (`Caption` / kinetic typography), whereas `cinema-broll-longform`'s `36–44px` band serves continuous documentary/essay spoken subtitles (headline cards inside `MindCanvasFrame` / `SingleCinemaShot` still render at `54–86px`).
3. **F-Pattern Title Placement**: Use `mode: "upper-left"` (`left: 104, top: 78` on 16:9; `left: 68, top: 112` on 3:4) for in-film titles so the visual subject and bottom subtitle band stay completely unobstructed.
4. **Hybrid Visual Supply Chain**: Never let generic Mixkit stock carry a film's core metaphor. Pair `70%` real live-action B-roll with **3–5 AI Hero Shots** (Veo / Kling / Runway / 4-color art plates via `{"source": "..."}`) or real 3D scientific modules for key conceptual peaks.

---

## 3. Bilingual & Cross-Lingual Voice Pipeline (`V3.0`)

- **Zero-Artifact Golden Rule**: Always run `speed=1.0` with **zero pitch-shift, zero formant-shift, zero time-stretch** on generated TTS outputs.
- **Portable Voiceprint Configuration**:
  - Supply your own clean `24kHz` mono reference WAV (`15–25s`) via `--ref-wav` or `CINEMA_VOICE_REF_WAV`, or place `assets/voice_ref.wav` + `assets/voice_profile.json` locally (gitignored; see [voice_profile.example.json](../assets/voice_profile.example.json)).
  - Point to your local MLX Qwen3-TTS runtime via `--runtime-base` or `CINEMA_VOICE_RUNTIME` (auto-detected automatically when executed with `<voice-runtime>/venv/bin/python`).
- **Persistent In-Memory Whisper Worker**: Built directly into `scripts/kyle_voice_pipeline.py` (auto-discovers offline local `faster-whisper-small` snapshot), eliminating repeated 244MB cold model loads across multi-seed runs.
- **Three Chinese/Bilingual Personas (`--persona`)**:
  - `silky_exec` *(default)*: `temp=0.50`, `top_p=0.82`, `target_rate=4.30 syl/s`, `max_burst=5.55` — poised executive gravitas.
  - `natural_conv`: `temp=0.64`, `top_p=0.88`, `target_rate=5.15 syl/s`, `max_burst=6.15` — relaxed, expressive founder-to-founder conversation (pair with conversational phrasing, strip formal "第一幕/第一维" announcer phrasing).
  - `epic_doc`: `temp=0.45`, `top_p=0.80`, `target_rate=4.05 syl/s`, `max_burst=5.35` — deliberate documentary weight.
- **Native English Cross-Lingual Mode (`--lang english` / `--lang auto`)**:
  - Pure `x-vector` conditioning (`ref_text=None`, `temp=0.35`, `top_p=0.80`, `repetition_penalty=1.08`) + ECAPA-TDNN speaker-embedding cosine gate + dynamic `max_tokens` EOS hang guard. **NEVER** pass Chinese `ref_text` in ICL mode for English scripts.
- **Word-Driven Motion (`align.json`)**:
  - Enabled by default (`--emit-align`), writing character-level millisecond timestamps to `out/qa/align.json` and word arrays to `vo-manifest.json`.
  - Drive `<Swash wordTimeSec={...} />`, `StrikeThroughReframe`, `ScissorsCompareCard`, and spotlight reveals directly via `useWordTrigger(wordTimeSec)` so visual punchlines land on the exact spoken word.
- **Automated Audio QA Gate**:
  - Every Chinese segment is automatically scored for Whisper text fidelity and pace anomalies (`qaFlags` + `flaggedForEarCheck` in `vo-manifest.json`). Always inspect flagged segments first, plus ear-audition `audition_part1.mp3` / `audition_part2.mp3` before locking `timeline.ts`.
- **Spoken Text Hygiene**:
  - **NEVER** include raw `&` in `tts` (`R&D` → `研发` or `R and D`).
  - Write spoken Chinese numerals naturally (`二零二六年`, `百分之零点零零`, `两百二十万`) and avoid stacked `n`/`l` tongue-twisters.

---

## 4. Seamless Transitions, Beat-Sync & Continuous BGM Mixing

1. **Zero Dip-to-Black Cross-Dissolves**: Keep outgoing shots at `opacity: 1` (`fadeOut = 0`) for `+10f` while incoming shots dissolve in over `10f` with `Easing.inOut(Easing.sin)`.
2. **J-Cut Visual Lead & Organic Breathing Pauses**: Lead visual cuts `6f` (`0.25s`) ahead of VO. Vary inter-sentence pauses organically (`10f / 14f / 18f / 26f`) instead of robotic fixed gaps.
3. **$C^1$-Continuous BGM + `THE STOP` Drops**:
   - Merge VO spans separated by `<= 28f` via `buildMergedSpeechSpans()` and duck smoothly with `computeContinuousDuck(..., 0.72)` (`20f` attack / `26f` release).
   - Use `computeAudioDrop()` for `1.0–1.75s` dramatic silence cliffs (`THE STOP`) with `8f` sinusoidal ramps (zero click/pop).
   - Use `sfxFrom(targetPeakFrame, peakOffsetFrames, outputAudioOffsetFrames)` aligned with sibling `rk-video`'s two-offset rule (`references/sound-design.md §4.6`) so SFX acoustic transients (chimes, paper flips, pencil scratches) compensate both source peak lag and measured AAC output priming.
4. **Broadcast Dual-Master Rendering (Owned by `cinema-broll-longform`)**:
   - Render silent H.264 video once + Main PCM16 WAV + No-BGM PCM16 WAV, run two-pass EBU R128 loudnorm (`-16.4 LUFS`, `TP <= -1.0 dBFS`), and stream-copy mux both editions so Main and No-BGM guarantee **bit-identical H.264 video stream MD5** at 1× video render cost.

---

## 5. Standing Guardrails Checklist

1. Confirm domain-specific compliance exclusions before scripting (e.g., regulated medical/financial claims, unapproved brand names, platform bait words like `私信 / 扫码 / 关注`).
2. Always run `build-blocklist` + `audit-cinema` (with `--palette` and `--aspect`) before full render so off-palette hexes, stray HSV hues, unused files, or tiny vertical fonts fail fast.
3. Before final delivery, run Spot QA stills + an independent clean-context audit (referencing sibling `rk-video`'s `references/final-review.md` for objective frame-numbered checks).
