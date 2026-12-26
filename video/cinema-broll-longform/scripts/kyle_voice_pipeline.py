#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reusable Bilingual & Cross-Lingual English Cinema Voiceover Pipeline (V3.0 Standard)
Part of the `cinema-broll-longform` skill.

Supports two locked production modes (auto-selected via `--lang auto` or forced via `--lang chinese|english`):

1. Chinese / Bilingual Mode (`--lang chinese`):
   - Single-source reference voiceprint (`--ref-wav` / `CINEMA_VOICE_REF_WAV` / local
     `assets/voice_ref.wav`), zero output pitch-shift, zero output time-stretch, zero formant warp.
   - Anti-high-pitch-opening previous-sentence continuation: prepends the preceding
     segment's final clause (or a calm default lead-in for s01) so Qwen3-TTS absorbs
     its cold-start pitch lift before the real opening word, then trims strictly at
     the post-lead-in silent onset valley (<= -42 dB backward walk).
   - Three voice personas (`silky_exec` / `natural_conv` / `epic_doc`), persistent
     in-memory offline `faster_whisper` worker, `out/qa/align.json` char-level timestamps
     for Word-Driven Motion, and automated `flaggedForEarCheck` QA shortlist.

2. Native English Cross-Lingual Speaker-Lock Mode (`--lang english`):
   - Pure `x-vector` conditioning (`ref_text=None`, `lang_code="english"`,
     `temperature=0.35`, `top_p=0.80`, `repetition_penalty=1.08`). NEVER passes
     Chinese `ref_text` in ICL mode for English scripts, eliminating Chinese->English
     token-boundary speaker drift toward generic English narrators.
   - Dynamic `max_tokens` EOS hang guard to prevent runaway decoding loops.
   - Multi-seed ECAPA-TDNN speaker-embedding cosine similarity gate against the reference
     WAV (and optional unstretched raw vocal stem `--orig-ref-wav` / `CINEMA_ORIG_STEM_WAV`),
     combined with offline Whisper English fidelity, anti-stutter check, and calm cadence scoring.
   - Automatic Whisper millisecond word-timestamp alignment into single-line editorial
     English subtitle cues (`cues` in `vo-manifest.json`), with incremental cache saves.

3. Unified Silky Velvet Broadcast Studio Mastering Chain (both modes):
   - Zero pitch-shift, zero time-stretch; softens harsh 2.35 kHz lecture bite into
     warm Neumann-style silk while preserving grounded clarity
     (+1.6 dB @ 155 Hz, -2.0 dB @ 2.35 kHz, gentle de-esser, 1.9:1 soft-knee opto
     leveling, EBU R128 -16.5 LUFS, smooth 25ms / 65ms fades).

Environment / local config auto-discovery (zero hardcoded personal paths):
  - Runtime base: `--runtime-base` > `CINEMA_VOICE_RUNTIME` / `KYLE_VOICE_RUNTIME` >
    `profile.runtimeBase` > auto-detected `Path(sys.prefix).parent` when run via
    `<voice-runtime>/venv/bin/python`.
  - Reference WAV: `--ref-wav` > `CINEMA_VOICE_REF_WAV` / `KYLE_VOICE_REF_WAV` >
    local `assets/voice_ref.wav` (or local gitignored `assets/kyle_silky_ref.wav`).
  - Reference transcript (Chinese ICL mode): `--ref-text` > `CINEMA_VOICE_REF_TEXT` >
    `<ref_wav>.json` `refText` (see `assets/voice_profile.example.json`).

Example usage:
  # Health check:
  "$VOICE_PYTHON" <skill-dir>/scripts/kyle_voice_pipeline.py --check

  # Chinese / Bilingual project:
  "$VOICE_PYTHON" <skill-dir>/scripts/kyle_voice_pipeline.py \
    --segments scripts/segments.json \
    --persona natural_conv \
    --out-dir public/audio/vo \
    --raw-dir out/qa/vo_raw

  # Native English project (auto-detected when segments have no CJK, or explicit `--lang english`):
  "$VOICE_PYTHON" <skill-dir>/scripts/kyle_voice_pipeline.py \
    --lang english \
    --segments scripts/segments.json \
    --out-dir public/audio/vo \
    --raw-dir out/qa/vo_xvec

Input `segments.json` schema (array of objects):
  [
    {
      "id": "s01",
      "act": "act1",
      "tts": "Spoken text (Chinese/bilingual OR pure English; never include raw '&')",
      "display": "(optional, English mode) subtitle display override (e.g. '2029' for 'twenty-twenty-nine')",
      "zh": "(optional, Chinese mode) Chinese subtitle text",
      "en": "(optional, Chinese mode) English subtitle text",
      "leadin": "(optional, Chinese mode) custom warm-up sentence; auto-derived if omitted",
      "anchor": "(optional, Chinese mode) first 2-3 chars of tts; auto-derived if omitted",
      "seed": 751
    }
  ]
"""
from __future__ import annotations

import argparse
import difflib
import gc
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_FIRST_LEADIN = "聊到这个话题，其实很多人忽略了一个最核心的现实问题。"


def discover_default_ref_wav() -> Path:
    """Resolve reference WAV from env vars or local gitignored assets/."""
    for env_key in ("CINEMA_VOICE_REF_WAV", "KYLE_VOICE_REF_WAV"):
        val = os.environ.get(env_key)
        if val:
            return Path(val).expanduser()
    for name in ("voice_ref.wav", "kyle_silky_ref.wav"):
        cand = SKILL_DIR / "assets" / name
        if cand.exists():
            return cand
    return SKILL_DIR / "assets" / "voice_ref.wav"


def load_voice_profile_meta(ref_wav: Path) -> dict:
    """Load optional sibling profile JSON (e.g. voice_profile.json / <ref_wav>.json)."""
    for cand in (
        ref_wav.with_suffix(".json"),
        SKILL_DIR / "assets" / "voice_profile.json",
        SKILL_DIR / "assets" / "kyle_silky_ref.json",
    ):
        if cand.exists():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                continue
    return {}


def discover_runtime_base(profile_meta: dict | None = None) -> Path:
    """Resolve MLX Qwen3-TTS voice runtime base without hardcoded personal paths."""
    for env_key in ("CINEMA_VOICE_RUNTIME", "KYLE_VOICE_RUNTIME"):
        val = os.environ.get(env_key)
        if val:
            return Path(val).expanduser()
    if profile_meta and profile_meta.get("runtimeBase"):
        return Path(str(profile_meta["runtimeBase"])).expanduser()
    # Auto-detect when executed via <voice-runtime>/venv/bin/python
    venv_parent = Path(sys.prefix).parent
    if (venv_parent / "models").is_dir():
        return venv_parent
    return SKILL_DIR / "voice-runtime"


def discover_orig_stem_wav(profile_meta: dict | None = None) -> Path | None:
    """Resolve optional unstretched raw vocal stem WAV for dual ECAPA-TDNN English gating."""
    for env_key in ("CINEMA_ORIG_STEM_WAV", "KYLE_ORIG_STEM_WAV"):
        val = os.environ.get(env_key)
        if val:
            return Path(val).expanduser()
    if profile_meta and profile_meta.get("origStemWav"):
        p = Path(str(profile_meta["origStemWav"])).expanduser()
        return p if p.is_absolute() else (SKILL_DIR / p)
    return None


def resolve_ref_text(cli_ref_text: str | None, profile_meta: dict) -> str:
    if cli_ref_text:
        return cli_ref_text
    for env_key in ("CINEMA_VOICE_REF_TEXT", "KYLE_VOICE_REF_TEXT"):
        val = os.environ.get(env_key)
        if val:
            return val
    return str(profile_meta.get("refText") or "").strip()


def profile_slug(profile_name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", profile_name.lower()).strip("-")
    return slug or "cinema-voice"

# Common English acronym / biotech / finance syllable counts for accurate burst detection
ENG_SYL = {
    "AI": 2, "ROI": 3, "IPO": 3, "GDP": 3, "CEO": 3, "CFO": 3, "CTO": 3, "LP": 2, "GP": 2,
    "PE": 2, "VC": 2, "DD": 2, "IP": 2, "CMC": 3, "GMP": 3, "FDA": 3, "NMPA": 4, "RNA": 3,
    "DNA": 3, "NK": 2, "iPSC": 4, "iMSC": 4, "ctDNA": 5, "ESG": 3, "KPI": 3, "ARR": 3,
    "LLM": 3, "API": 3, "GPU": 3, "AGI": 3, "OS": 2, "SaaS": 1,
    "Balance": 2, "Sheet": 1, "Cash": 1, "Flow": 1, "Healthspan": 2, "Lifespan": 2,
    "Tail": 1, "Risk": 1, "Alpha": 2, "Beta": 2, "Due": 1, "Diligence": 3,
    "Clinical": 3, "Endpoint": 2, "Biomarker": 4, "Biotech": 3, "Pathway": 2,
    "Pricing": 2, "Power": 2, "Moat": 1, "Compound": 2, "Pipeline": 2,
}

# Silky Velvet Broadcast Studio Mastering Chain (ZERO pitch-shift, ZERO time-stretch)
SILKY_EQ_AND_DYNAMICS = (
    "highpass=f=62,"
    "equalizer=f=155:t=q:w=0.85:g=1.6,"
    "equalizer=f=420:t=q:w=1.2:g=-0.8,"
    "equalizer=f=2350:t=q:w=1.1:g=-2.0,"
    "equalizer=f=4800:t=q:w=1.2:g=-0.8,"
    "deesser=i=0.25:m=0.5:f=0.5:s=o,"
    "treble=g=0.6:f=8500,"
    "acompressor=threshold=-22dB:ratio=1.9:attack=18:release=185:knee=8:makeup=1.4,"
    "loudnorm=I=-16.5:TP=-2.0:LRA=8,"
    "afade=t=in:st=0:d=0.025,areverse,afade=t=in:st=0:d=0.065,areverse"
)

ENGLISH_EDGE_TRIM = (
    "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-48dB,"
    "areverse,silenceremove=start_periods=1:start_silence=0.10:start_threshold=-54dB,areverse,"
)


def configure_offline_hf(runtime_base: Path) -> None:
    for k, v in {
        "HF_HOME": str(runtime_base / "hf-home"),
        "HF_HUB_CACHE": str(runtime_base / "hf-cache"),
        "HF_XET_CACHE": str(runtime_base / "xet-cache"),
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1",
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
    }.items():
        os.environ[k] = v


def resolve_whisper_py(requested: str | None = None) -> tuple[str, bool]:
    """Find a Python interpreter that has `faster_whisper` importable (prefers system /usr/bin/python3 on macOS)."""
    candidates = []
    if requested:
        candidates.append(requested)
    for fallback in ("/usr/bin/python3", "python3", sys.executable):
        if fallback and fallback not in candidates:
            candidates.append(fallback)
    env = dict(os.environ)
    for k in ("HF_HOME", "HF_HUB_CACHE", "HF_XET_CACHE"):
        env.pop(k, None)
    for py in candidates:
        try:
            p = subprocess.run(
                [py, "-c", "import faster_whisper"],
                capture_output=True, text=True, env=env, timeout=15,
            )
            if p.returncode == 0:
                return (py, True)
        except Exception:
            continue
    return (requested or "/usr/bin/python3", False)


def detect_language_mode(segments: list[dict], requested: str) -> str:
    if requested in ("chinese", "english"):
        return requested
    cjk_chars = sum(len(re.findall(r"[\u4e00-\u9fff]", s.get("tts", ""))) for s in segments)
    return "chinese" if cjk_chars > 0 else "english"


def probe_duration(path: Path) -> float:
    p = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(p.stdout.strip())


def count_syllables(text: str) -> int:
    syl = len(re.findall(r"[\u4e00-\u9fff]", text))
    for w in re.findall(r"[A-Za-z]+", text):
        if w in ENG_SYL:
            syl += ENG_SYL[w]
        elif w.isupper() and len(w) <= 4:
            syl += len(w)
        else:
            syl += max(1, len(re.findall(r"[aeiouyAEIOUY]+", w)))
    return syl


def count_en_syllables(text: str) -> int:
    total = 0
    for w in re.findall(r"[A-Za-z]+", text):
        if w in ENG_SYL:
            total += ENG_SYL[w]
        elif w.isupper() and len(w) <= 4:
            total += len(w)
        else:
            total += max(1, len(re.findall(r"[aeiouyAEIOUY]+", w)))
    return max(1, total)


def norm_en_word(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def load_mono_24k(path: Path):
    import mlx.core as mx
    import numpy as np

    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "24000", "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return mx.array(np.frombuffer(raw, dtype=np.float32))


def cos_sim(a, b) -> float:
    import numpy as np

    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def derive_leadin(prev_tts: str | None) -> str:
    """Take the final 16-28 chars of the preceding segment as natural prosodic warm-up (Chinese mode)."""
    if not prev_tts:
        return DEFAULT_FIRST_LEADIN
    parts = [p.strip() for p in re.split(r"[。！？!?]", prev_tts) if p.strip()]
    tail = parts[-1] if parts else prev_tts.strip()
    if len(tail) < 10 and len(parts) >= 2:
        tail = parts[-2] + "，" + tail
    if len(tail) > 32:
        clauses = [c.strip() for c in re.split(r"[，,；;]", tail) if c.strip()]
        acc = ""
        for c in reversed(clauses):
            cand = (c + "，" + acc) if acc else c
            if len(cand) > 30 and acc:
                break
            acc = cand
        tail = acc
    return tail + "。"


def derive_anchor(tts: str) -> str:
    cleaned = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", tts)
    return cleaned[:3]


# Voice persona presets (zero pitch-shift, zero time-stretch)
VOICE_PERSONAS = {
    "silky_exec": {
        "temperature": 0.50,
        "top_p": 0.82,
        "repetition_penalty": 1.05,
        "target_rate": 4.30,
        "max_burst": 5.55,
        "max_seeds": 3,
    },
    "natural_conv": {
        "temperature": 0.64,
        "top_p": 0.88,
        "repetition_penalty": 1.05,
        "target_rate": 5.15,
        "max_burst": 6.15,
        "max_seeds": 3,
    },
    "epic_doc": {
        "temperature": 0.45,
        "top_p": 0.80,
        "repetition_penalty": 1.06,
        "target_rate": 4.05,
        "max_burst": 5.35,
        "max_seeds": 3,
    },
}


class PersistentWhisperWorker:
    """
    Keeps a single offline-safe `faster_whisper` WhisperModel("small") resident in RAM
    across all segments and candidate seeds, eliminating repeated 244MB cold model loads.
    """

    def __init__(self, whisper_py: str):
        self.whisper_py = whisper_py
        self.proc: subprocess.Popen | None = None
        self._model_arg = self._discover_local_snapshot()

    @staticmethod
    def _discover_local_snapshot() -> str:
        hub_dir = Path.home() / ".cache" / "huggingface" / "hub" / "models--Systran--faster-whisper-small" / "snapshots"
        if hub_dir.is_dir():
            snaps = sorted([p for p in hub_dir.iterdir() if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True)
            if snaps:
                return str(snaps[0])
        return "small"

    def _start(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            return
        worker_code = f"""
import json, os, sys
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
m = WhisperModel({self._model_arg!r}, device="cpu", compute_type="int8", local_files_only=True)
sys.stdout.write("READY\\n")
sys.stdout.flush()
for raw_line in sys.stdin:
    raw_line = raw_line.strip()
    if not raw_line:
        continue
    try:
        req = json.loads(raw_line)
        lang = req.get("lang", "zh")
        ap = req["path"]
        kwargs = dict(language=lang, beam_size=5, temperature=0, word_timestamps=True)
        if lang == "zh":
            kwargs["initial_prompt"] = "以下是普通话的句子，使用简体中文和标点。"
        segs, _ = m.transcribe(ap, **kwargs)
        words = [
            {{"w": w.word.strip() if lang == "en" else w.word, "s": round(float(w.start), 3), "e": round(float(w.end), 3)}}
            for s in segs for w in s.words if (w.word.strip() if lang == "en" else w.word)
        ]
        sys.stdout.write(json.dumps(words, ensure_ascii=False) + "\\n")
    except Exception:
        sys.stdout.write("[]\\n")
    sys.stdout.flush()
"""
        env = dict(os.environ)
        for k in ("HF_HOME", "HF_HUB_CACHE", "HF_XET_CACHE"):
            env.pop(k, None)
        env["HF_HUB_OFFLINE"] = "1"
        self.proc = subprocess.Popen(
            [self.whisper_py, "-c", worker_code],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            env=env,
        )
        ready = self.proc.stdout.readline().strip() if self.proc.stdout else ""
        if ready != "READY":
            self.close()
            raise RuntimeError("PersistentWhisperWorker failed to initialize offline faster-whisper model.")

    def transcribe(self, audio_path: Path, lang: str) -> list[dict]:
        for attempt in range(2):
            try:
                self._start()
                assert self.proc and self.proc.stdin and self.proc.stdout
                self.proc.stdin.write(json.dumps({"path": str(audio_path), "lang": lang}, ensure_ascii=False) + "\n")
                self.proc.stdin.flush()
                line = self.proc.stdout.readline()
                if line.startswith("["):
                    return json.loads(line)
            except Exception:
                self.close()
                if attempt == 1:
                    raise
        return []

    def close(self) -> None:
        if self.proc is not None:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=3)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None


_WHISPER_WORKERS: dict[str, PersistentWhisperWorker] = {}


def _get_whisper_worker(whisper_py: str) -> PersistentWhisperWorker:
    worker = _WHISPER_WORKERS.get(whisper_py)
    if worker is None:
        worker = PersistentWhisperWorker(whisper_py)
        _WHISPER_WORKERS[whisper_py] = worker
        import atexit
        atexit.register(worker.close)
    return worker


def whisper_words_zh(audio_path: Path, whisper_py: str) -> list[dict]:
    return _get_whisper_worker(whisper_py).transcribe(audio_path, lang="zh")


def whisper_words_en(audio_path: Path, whisper_py: str) -> list[dict]:
    return _get_whisper_worker(whisper_py).transcribe(audio_path, lang="en")


def align_chars_zh(tts_text: str, words: list[dict], dur: float) -> list[dict]:
    """Map script characters/tokens to exact millisecond timestamps for Word-Driven Motion."""
    keep_re = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]")
    w_chars: list[tuple[str, float, float]] = []
    for item in words:
        tok = "".join(keep_re.findall(item["w"]))
        if not tok:
            continue
        span = max(0.02, float(item["e"]) - float(item["s"]))
        for idx, ch in enumerate(tok):
            cs = float(item["s"]) + span * (idx / len(tok))
            ce = float(item["s"]) + span * ((idx + 1) / len(tok))
            w_chars.append((ch.lower(), cs, ce))
    if not w_chars:
        return []
    script_chars = [ch for ch in tts_text if keep_re.match(ch)]
    if not script_chars:
        return []
    sm = difflib.SequenceMatcher(None, [c.lower() for c in script_chars], [c for c, _, _ in w_chars])
    mapped: list[tuple[float | None, float | None]] = [(None, None)] * len(script_chars)
    for block in sm.get_matching_blocks():
        for k in range(block.size):
            _, cs, ce = w_chars[block.b + k]
            mapped[block.a + k] = (cs, ce)
    # Linear interpolation for unmatched characters
    out = []
    n = len(script_chars)
    for i, ch in enumerate(script_chars):
        cs, ce = mapped[i]
        if cs is None:
            prev_t = next((mapped[j][1] for j in range(i - 1, -1, -1) if mapped[j][1] is not None), 0.0)
            next_t = next((mapped[j][0] for j in range(i + 1, n) if mapped[j][0] is not None), dur)
            cs = prev_t
            ce = max(prev_t + 0.04, next_t)
        out.append({"c": ch, "s": round(float(cs), 3), "e": round(float(ce), 3)})
    return out


def compute_zh_fidelity(tts_text: str, words: list[dict]) -> float:
    keep_re = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]")
    exp = "".join(keep_re.findall(tts_text)).lower()
    act = "".join(keep_re.findall("".join(w["w"] for w in words))).lower()
    if not exp:
        return 1.0
    return round(difflib.SequenceMatcher(None, exp, act).ratio(), 3)


def find_silent_onset_cut(wav_path: Path, words: list, anchor: str, min_t: float) -> tuple[float, float, float]:
    """
    Find target opening word via Whisper and walk backward from its acoustic peak to the
    last <= -42 dB frame after the preceding lead-in word. Prevents both leaked lead-in tails
    and clipped opening consonants.
    """
    import numpy as np
    import soundfile as sf

    chars = []
    for wi, item in enumerate(words):
        w = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", item["w"])
        if not w:
            continue
        dur = max(0.02, item["e"] - item["s"])
        for k, ch in enumerate(w):
            chars.append((ch, item["s"] + dur * (k / len(w)), wi))

    joined = "".join(c for c, _, _ in chars)
    hit_idx = -1
    for needle in [anchor[:3], anchor[:2], anchor[1:3], anchor[:1]]:
        if not needle:
            continue
        pos = 0
        while True:
            idx = joined.find(needle, pos)
            if idx < 0:
                break
            if chars[idx][1] >= min_t:
                hit_idx = idx
                break
            pos = idx + 1
        if hit_idx >= 0:
            break

    if hit_idx < 0:
        return (round(min_t, 3), round(min_t, 3), round(min_t, 3))

    target_s = chars[hit_idx][1]
    target_wi = chars[hit_idx][2]
    target_e = words[target_wi]["e"]
    prev_e = words[target_wi - 1]["e"] if target_wi > 0 else max(0.0, target_s - 0.12)

    x, sr = sf.read(str(wav_path))
    if x.ndim > 1:
        x = x.mean(axis=1)
    total_sec = len(x) / sr

    win_a = max(0.0, min(prev_e, target_s) - 0.04)
    win_b = min(total_sec - 0.02, max(target_s + 0.16, min(target_e + 0.04, target_s + 0.65)))
    pts = []
    t = win_a
    while t < win_b:
        seg = x[int(t * sr):int((t + 0.02) * sr)]
        db = float(20.0 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9))
        pts.append((round(t, 3), db))
        t += 0.02

    if len(pts) < 4:
        return (round(max(0.0, target_s - 0.02), 3), round(prev_e, 3), round(target_s, 3))

    mid_idx = max(1, int(len(pts) * 0.45))
    peak_idx = max(range(mid_idx, len(pts)), key=lambda i: pts[i][1])
    cut_t = pts[max(0, peak_idx - 2)][0]
    for i in range(peak_idx, -1, -1):
        if pts[i][1] <= -42.0:
            cut_t = pts[i][0]
            break

    if cut_t < prev_e - 0.01:
        post_pts = [p for p in pts if p[0] >= prev_e - 0.01 and p[0] <= pts[peak_idx][0]]
        if post_pts:
            quietest = min(post_pts, key=lambda p: p[1])
            cut_t = quietest[0]

    return (round(max(0.0, cut_t), 3), round(prev_e, 3), round(target_s, 3))


def render_silky_mp3_zh(raw_wav: Path, cut_t: float, out_mp3: Path) -> None:
    af = (
        f"atrim=start={cut_t:.3f},asetpts=N/SR/TB,"
        "areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-48dB,areverse,"
        + SILKY_EQ_AND_DYNAMICS
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", af,
            "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
            str(out_mp3),
        ],
        check=True,
    )


def render_silky_mp3_en(raw_wav: Path, out_mp3: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", ENGLISH_EDGE_TRIM + SILKY_EQ_AND_DYNAMICS,
            "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
            str(out_mp3),
        ],
        check=True,
    )


def score_stability_zh(mp3_path: Path, tts_text: str, whisper_py: str) -> tuple[float, float, float]:
    dur = probe_duration(mp3_path)
    words = whisper_words_zh(mp3_path, whisper_py=whisper_py)
    syl = count_syllables(tts_text)
    avg_rate = syl / max(0.5, dur)
    max_burst = avg_rate
    for i in range(len(words)):
        t0 = words[i]["s"]
        s_cnt = 0
        t1 = t0
        n_w = 0
        for j in range(i, len(words)):
            if words[j]["e"] - t0 > 2.2 and n_w >= 4:
                break
            s_cnt += count_syllables(words[j]["w"])
            t1 = words[j]["e"]
            n_w += 1
        span = t1 - t0
        if span >= 1.3:
            r = s_cnt / span
            if r > max_burst:
                max_burst = r
    return (dur, avg_rate, max_burst)


def score_take_en(mp3_path: Path, tts_text: str, whisper_py: str) -> tuple[float, float, float, float, list[dict]]:
    dur = probe_duration(mp3_path)
    words = whisper_words_en(mp3_path, whisper_py=whisper_py)
    syl = count_en_syllables(tts_text)
    avg_rate = syl / max(0.5, dur)
    max_burst = avg_rate
    for i in range(len(words)):
        t0 = words[i]["s"]
        s_cnt = 0
        t1 = t0
        n_w = 0
        for j in range(i, len(words)):
            if words[j]["e"] - t0 > 2.2 and n_w >= 4:
                break
            s_cnt += count_en_syllables(words[j]["w"])
            t1 = words[j]["e"]
            n_w += 1
        span = t1 - t0
        if span >= 1.2:
            r = s_cnt / span
            if r > max_burst:
                max_burst = r

    num_map = {
        "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
        "sixty": "60", "seventy": "70", "eighty": "80", "ninety": "90",
    }

    def canon(s: str) -> str:
        toks = [norm_en_word(w) for w in re.findall(r"[A-Za-z0-9]+", s) if norm_en_word(w)]
        return " ".join(num_map.get(t, t) for t in toks)

    exp_str = canon(tts_text)
    act_toks = [num_map.get(norm_en_word(w["w"]), norm_en_word(w["w"])) for w in words if norm_en_word(w["w"])]
    act_str = " ".join(act_toks)
    sim = difflib.SequenceMatcher(None, exp_str, act_str).ratio()
    stutters = sum(1 for a, b in zip(act_toks, act_toks[1:]) if a == b and len(a) >= 2)
    fidelity = max(0.0, sim - stutters * 0.08)
    return (dur, avg_rate, max_burst, fidelity, words)


def split_editorial_cues_en(text: str, max_chars: int = 74) -> list[str]:
    """Split English narration cleanly into single-line cinema subtitle cues."""
    disp = text
    for spoken, compact in (
        ("twenty-twenty-six", "2026"),
        ("twenty-twenty-seven", "2027"),
        ("twenty-twenty-eight", "2028"),
        ("twenty-twenty-nine", "2029"),
        ("twenty-thirty", "2030"),
        ("thirty-six months", "36 months"),
        ("eighty-fold", "80×"),
        ("eighty percent", "80%"),
        ("twenty percent", "20%"),
    ):
        disp = re.sub(re.escape(spoken), compact, disp, flags=re.IGNORECASE)

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", disp) if s.strip()]
    cues: list[str] = []
    for sent in sentences:
        if len(sent) <= max_chars:
            cues.append(sent)
            continue
        parts = [p.strip() for p in re.split(r"(?<=[:;])\s+|(?:\s*—\s*)", sent) if p.strip()]
        if len(parts) > 1 and all(18 <= len(p) <= max_chars + 8 for p in parts):
            cues.extend(parts)
            continue
        commas = [m.start() for m in re.finditer(r",\s+", sent)]
        if commas:
            mid = len(sent) // 2
            best_c = min(commas, key=lambda idx: abs(idx - mid))
            left = sent[: best_c + 1].strip()
            right = sent[best_c + 1 :].strip()
            if len(left) <= max_chars + 10 and len(right) <= max_chars + 10:
                cues.extend([left, right])
                continue
            cues.extend(split_editorial_cues_en(left, max_chars))
            cues.extend(split_editorial_cues_en(right, max_chars))
            continue
        words = sent.split()
        half = max(1, len(words) // 2)
        cues.append(" ".join(words[:half]))
        cues.append(" ".join(words[half:]))

    merged: list[str] = []
    for c in cues:
        if merged and len(c) < 20 and len(merged[-1]) + 1 + len(c) <= max_chars + 10:
            merged[-1] = merged[-1] + " " + c
        else:
            merged.append(c)
    return merged


def align_segment_cues_en(cues: list[str], words: list[dict], dur: float) -> list[dict]:
    if len(cues) == 1 or len(words) < len(cues):
        return [{"text": cues[0], "startSec": 0.0, "endSec": round(dur, 3)}]
    w_norms = [norm_en_word(w["w"]) for w in words]
    cue_word_counts = [max(1, len(re.findall(r"[A-Za-z0-9]+", c))) for c in cues]
    total_cw = sum(cue_word_counts)
    total_ww = len(words)
    starts = [0]
    acc = 0
    for idx in range(1, len(cues)):
        acc += cue_word_counts[idx - 1]
        approx = int(round(total_ww * (acc / total_cw)))
        first_toks = [norm_en_word(t) for t in re.findall(r"[A-Za-z0-9]+", cues[idx])[:2]]
        best_pos = max(starts[-1] + 1, min(total_ww - 1, approx))
        lo = max(starts[-1] + 1, approx - 4)
        hi = min(total_ww - 1, approx + 4)
        if first_toks:
            for cand in range(lo, hi + 1):
                if w_norms[cand] == first_toks[0]:
                    best_pos = cand
                    break
        starts.append(best_pos)

    aligned = []
    for idx, c_text in enumerate(cues):
        w_s = starts[idx]
        w_e = (starts[idx + 1] - 1) if idx + 1 < len(cues) else (total_ww - 1)
        w_e = max(w_s, min(total_ww - 1, w_e))
        t_s = 0.0 if idx == 0 else max(0.0, words[w_s]["s"] - 0.05)
        t_e = dur if idx == len(cues) - 1 else min(dur, words[w_e]["e"] + 0.06)
        if aligned and t_s < aligned[-1]["endSec"]:
            mid = round((aligned[-1]["endSec"] + t_s) / 2.0, 3)
            aligned[-1]["endSec"] = mid
            t_s = mid
        aligned.append({"text": c_text, "startSec": round(t_s, 3), "endSec": round(max(t_s + 0.4, t_e), 3)})
    return aligned


def build_audition_reels(segments: list, out_dir: Path, raw_dir: Path, gap_sec: float = 0.68) -> list[str]:
    gap = raw_dir / f"gap_{int(round(gap_sec * 1000))}ms.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-t", f"{gap_sec:.2f}", "-i", "anullsrc=r=48000:cl=stereo",
            "-c:a", "libmp3lame", "-b:a", "192k", str(gap),
        ],
        check=True,
    )
    mid = max(1, (len(segments) + 1) // 2)
    chunks = [("audition_part1.mp3", segments[:mid])]
    if segments[mid:]:
        chunks.append(("audition_part2.mp3", segments[mid:]))

    written = []
    for name, subset in chunks:
        lst = raw_dir / f"{name}.txt"
        lines = []
        for s in subset:
            mp3 = out_dir / f"{s['id']}.mp3"
            if mp3.exists():
                lines.append(f"file '{mp3}'")
                lines.append(f"file '{gap}'")
        if not lines:
            continue
        lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
        out_reel = raw_dir / name
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c:a", "libmp3lame", "-b:a", "192k", str(out_reel),
            ],
            check=True,
        )
        written.append(str(out_reel))
    return written


def run_chinese_pipeline(
    args,
    segments: list[dict],
    model_dir: Path,
    ref_sha: str,
    whisper_py: str,
    ref_text: str,
    profile_name: str,
) -> None:
    if not args.master_only and not ref_text:
        raise ValueError(
            "Missing reference transcript for Chinese ICL mode. "
            "Pass --ref-text, set CINEMA_VOICE_REF_TEXT, or configure refText in <ref_wav>.json "
            "(see assets/voice_profile.example.json)."
        )
    preset = VOICE_PERSONAS.get(args.persona, VOICE_PERSONAS["silky_exec"])
    temperature = args.temperature if args.temperature is not None else preset["temperature"]
    top_p = args.top_p if args.top_p is not None else preset["top_p"]
    rep_penalty = args.repetition_penalty if args.repetition_penalty is not None else preset["repetition_penalty"]
    max_seeds = args.max_seeds if args.max_seeds is not None else preset["max_seeds"]
    target_rate = args.target_rate if args.target_rate is not None else preset["target_rate"]
    max_burst = args.max_burst if args.max_burst is not None else preset["max_burst"]

    prev_tts = None
    for idx, s in enumerate(segments):
        if not s.get("leadin"):
            s["leadin"] = derive_leadin(prev_tts)
        if not s.get("anchor"):
            s["anchor"] = derive_anchor(s["tts"])
        if "seed" not in s:
            s["seed"] = 751 + idx
        prev_tts = s["tts"]

    cuts_path = args.raw_dir / "cuts.json"
    saved_cuts = json.loads(cuts_path.read_text(encoding="utf-8")) if cuts_path.exists() else {}
    words_cache_path = args.raw_dir / "words_cache_zh.json"
    words_cache = json.loads(words_cache_path.read_text(encoding="utf-8")) if words_cache_path.exists() else {}
    target_ids = set(args.only) if args.only else {s["id"] for s in segments}

    if args.master_only:
        for s in segments:
            sid = s["id"]
            if sid not in target_ids:
                continue
            raw_wav = args.raw_dir / f"{sid}_raw.wav"
            if not raw_wav.exists():
                raise FileNotFoundError(f"Missing raw WAV for --master-only: {raw_wav}")
            cut_t = float(saved_cuts.get(sid, 0.0))
            out_mp3 = args.out_dir / f"{sid}.mp3"
            render_silky_mp3_zh(raw_wav, cut_t, out_mp3)
            words_cache[sid] = whisper_words_zh(out_mp3, whisper_py=whisper_py)
            print(f"[master-only {sid}] cut={cut_t:.3f}s dur={probe_duration(out_mp3):.2f}s", flush=True)
    else:
        need = [
            s for s in segments
            if s["id"] in target_ids and (args.force or not (args.out_dir / f"{s['id']}.mp3").exists())
        ]
        if need:
            import mlx.core as mx
            import numpy as np
            import soundfile as sf
            from mlx_audio.tts.utils import load_model

            mx.set_default_device(mx.gpu)
            print(f"Loading Qwen3-TTS ({model_dir.name}) [Chinese/Bilingual V3.0 persona={args.persona}] for {len(need)} segments...", flush=True)
            model = load_model(str(model_dir))

            for seg in need:
                sid = seg["id"]
                base_seed = int(seg["seed"]) + int(args.seed_offset)
                seeds = [base_seed + 100 * k for k in range(max(1, max_seeds))]
                best = None

                for sd in seeds:
                    mx.random.seed(sd)
                    t0 = time.time()
                    full_text = seg["leadin"] + seg["tts"]
                    arrays, sr = [], 24000
                    for res in model.generate(
                        text=full_text,
                        lang_code="chinese",
                        ref_audio=str(args.ref_wav),
                        ref_text=ref_text,
                        stream=False,
                        speed=1.0,
                        temperature=temperature,
                        top_p=top_p,
                        repetition_penalty=rep_penalty,
                        verbose=False,
                    ):
                        wav = np.asarray(res.audio, dtype=np.float32).reshape(-1)
                        mx.eval(res.audio)
                        sr = res.sample_rate
                        arrays.append(wav)
                    full_wav = np.concatenate(arrays)
                    peak = float(np.max(np.abs(full_wav)))
                    if peak > 0.85:
                        full_wav = full_wav * (0.85 / peak)

                    raw_cand = args.raw_dir / f"{sid}_sd{sd}_raw.wav"
                    sf.write(raw_cand, full_wav, sr, subtype="PCM_16")

                    words = whisper_words_zh(raw_cand, whisper_py=whisper_py)
                    lead_chars = len(re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", seg["leadin"]))
                    min_t = max(0.45, lead_chars * 0.14)
                    cut_t, prev_e, target_s = find_silent_onset_cut(raw_cand, words, seg["anchor"], min_t)

                    mp3_cand = args.raw_dir / f"{sid}_sd{sd}.mp3"
                    render_silky_mp3_zh(raw_cand, cut_t, mp3_cand)
                    mp3_words = whisper_words_zh(mp3_cand, whisper_py=whisper_py)
                    dur = probe_duration(mp3_cand)
                    syl = count_syllables(seg["tts"])
                    avg_r = syl / max(0.5, dur)
                    max_b = avg_r
                    for i in range(len(mp3_words)):
                        t0_w = mp3_words[i]["s"]
                        s_cnt, t1_w, n_w = 0, t0_w, 0
                        for j in range(i, len(mp3_words)):
                            if mp3_words[j]["e"] - t0_w > 2.2 and n_w >= 4:
                                break
                            s_cnt += count_syllables(mp3_words[j]["w"])
                            t1_w = mp3_words[j]["e"]
                            n_w += 1
                        if t1_w - t0_w >= 1.3:
                            max_b = max(max_b, s_cnt / (t1_w - t0_w))
                    fid = compute_zh_fidelity(seg["tts"], mp3_words)
                    pen = (
                        abs(avg_r - target_rate) * 2.2
                        + max(0.0, max_b - (max_burst - 0.10)) * 3.0
                        + (1.0 - fid) * 18.0
                    )
                    print(
                        f"  [{sid} sd={sd}] dur={dur:.2f}s avg={avg_r:.2f}syl/s max={max_b:.2f}/s fid={fid:.3f} "
                        f"cut={cut_t:.3f}s [prev_e={prev_e:.2f}, tgt={target_s:.2f}] pen={pen:.2f} ({time.time()-t0:.1f}s)",
                        flush=True,
                    )
                    if best is None or pen < best[0]:
                        best = (pen, dur, avg_r, max_b, fid, raw_cand, cut_t, mp3_cand, sd, mp3_words)
                    if (target_rate - 0.45) <= avg_r <= (target_rate + 0.45) and max_b <= max_burst and fid >= 0.88:
                        break

                _, dur, avg_r, max_b, fid, raw_best, cut_best, mp3_best, sd_best, w_best = best
                (args.raw_dir / f"{sid}_raw.wav").write_bytes(raw_best.read_bytes())
                (args.out_dir / f"{sid}.mp3").write_bytes(mp3_best.read_bytes())
                saved_cuts[sid] = cut_best
                words_cache[sid] = w_best
                cuts_path.write_text(json.dumps(saved_cuts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                words_cache_path.write_text(json.dumps(words_cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(f"==> LOCKED {sid} seed={sd_best} | dur={dur:.2f}s avg={avg_r:.2f}syl/s max={max_b:.2f}/s fid={fid:.3f}", flush=True)

            del model
            gc.collect()
            mx.clear_cache()

    cuts_path.write_text(json.dumps(saved_cuts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    words_cache_path.write_text(json.dumps(words_cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    reels = build_audition_reels(segments, args.out_dir, args.raw_dir)

    manifest_segs = []
    align_map = {}
    flagged_for_ear_check = []
    total_sec = 0.0
    for s in segments:
        sid = s["id"]
        mp3 = args.out_dir / f"{sid}.mp3"
        if not mp3.exists():
            continue
        dur = probe_duration(mp3)
        total_sec += dur
        words = words_cache.get(sid) or whisper_words_zh(mp3, whisper_py=whisper_py)
        fid = compute_zh_fidelity(s["tts"], words)
        avg_r = count_syllables(s["tts"]) / max(0.5, dur)
        qa_flags = []
        if fid < 0.85:
            qa_flags.append(f"low_fidelity:{fid}")
        if avg_r > max_burst or avg_r < 2.6:
            qa_flags.append(f"pace_outlier:{avg_r:.2f}")
        if qa_flags:
            flagged_for_ear_check.append({"id": sid, "flags": qa_flags})
        if args.emit_align:
            align_map[sid] = {"durationSec": round(dur, 3), "chars": align_chars_zh(s["tts"], words, dur)}
        manifest_segs.append(
            {
                "id": sid,
                "act": s.get("act", "act1"),
                "file": f"{sid}.mp3",
                "zh": s.get("zh", s["tts"]),
                "en": s.get("en", ""),
                "tts": s["tts"],
                "durationSec": round(dur, 3),
                "durationFrames": int(round(dur * float(args.fps))),
                "fidelity": fid,
                "avgRate": round(avg_r, 2),
                "qaFlags": qa_flags,
                "words": words,
            }
        )

    if args.emit_align:
        align_out = args.raw_dir.parent / "align.json"
        align_out.write_text(json.dumps(align_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote Word-Driven Motion alignment map: {align_out}", flush=True)

    manifest = {
        "edition": f"{profile_slug(profile_name)}-v3.0",
        "lang": "chinese",
        "persona": args.persona,
        "voiceProfile": profile_name,
        "voice": f"{profile_name} V3.0 (persona={args.persona}, in-memory Whisper worker, Word-Driven char alignment, silky velvet studio polish)",
        "referenceWav": str(args.ref_wav),
        "referenceSha256": ref_sha,
        "speed": 1.0,
        "fps": args.fps,
        "totalVoSec": round(total_sec, 2),
        "flaggedForEarCheck": flagged_for_ear_check,
        "auditionReels": reels,
        "segments": manifest_segs,
    }
    mp = args.out_dir / "vo-manifest.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"\nWrote {mp} | total VO = {total_sec:.2f}s across {len(manifest_segs)} segments | "
        f"flagged={len(flagged_for_ear_check)} ({[x['id'] for x in flagged_for_ear_check]}) | reels={reels}",
        flush=True,
    )


def run_english_pipeline(
    args,
    segments: list[dict],
    model_dir: Path,
    ref_sha: str,
    whisper_py: str,
    orig_wav: Path | None,
    profile_name: str,
) -> None:
    temperature = args.temperature if args.temperature is not None else 0.35
    top_p = args.top_p if args.top_p is not None else 0.80
    rep_penalty = args.repetition_penalty if args.repetition_penalty is not None else 1.08
    max_seeds = args.max_seeds if args.max_seeds is not None else 4
    target_rate = args.target_rate if args.target_rate is not None else 4.15
    max_burst = args.max_burst if args.max_burst is not None else 6.00

    for idx, s in enumerate(segments):
        if "seed" not in s:
            s["seed"] = 751 + idx

    words_cache_path = args.raw_dir / "words_cache.json"
    words_cache = json.loads(words_cache_path.read_text(encoding="utf-8")) if words_cache_path.exists() else {}
    sim_cache_path = args.raw_dir / "speaker_sim.json"
    sim_cache = json.loads(sim_cache_path.read_text(encoding="utf-8")) if sim_cache_path.exists() else {}

    target_ids = set(args.only) if args.only else {s["id"] for s in segments}

    if args.master_only:
        for s in segments:
            sid = s["id"]
            if sid not in target_ids:
                continue
            raw_wav = args.raw_dir / f"{sid}_raw.wav"
            if not raw_wav.exists():
                raise FileNotFoundError(f"Missing raw WAV for --master-only: {raw_wav}")
            out_mp3 = args.out_dir / f"{sid}.mp3"
            render_silky_mp3_en(raw_wav, out_mp3)
            words_cache[sid] = whisper_words_en(out_mp3, whisper_py=whisper_py)
            print(f"[master-only {sid}] dur={probe_duration(out_mp3):.2f}s", flush=True)
    else:
        need = [
            s for s in segments
            if s["id"] in target_ids and (
                args.force
                or not (args.out_dir / f"{s['id']}.mp3").exists()
                or not (args.raw_dir / f"{s['id']}_raw.wav").exists()
            )
        ]
        if need:
            import mlx.core as mx
            import numpy as np
            import soundfile as sf
            from mlx_audio.tts.utils import load_model

            mx.set_default_device(mx.gpu)
            print(
                f"Loading Qwen3-TTS ({model_dir.name}) [English Cross-Lingual Pure x-vector Speaker-Lock] "
                f"for {len(need)} segments...",
                flush=True,
            )
            model = load_model(str(model_dir))

            e_ref = np.asarray(model.extract_speaker_embedding(load_mono_24k(args.ref_wav))).reshape(-1)
            e_orig = (
                np.asarray(model.extract_speaker_embedding(load_mono_24k(orig_wav)[: 24000 * 20])).reshape(-1)
                if (orig_wav is not None and orig_wav.exists())
                else e_ref
            )

            for seg in need:
                sid = seg["id"]
                base_seed = int(seg["seed"]) + int(args.seed_offset)
                seeds = [base_seed + 100 * k for k in range(max(1, max_seeds))]
                best = None

                # Dynamic max_tokens guard prevents Qwen3-TTS x-vector EOS runaway loops
                max_tok = int(min(360, max(130, count_en_syllables(seg["tts"]) * 5.0)))

                for sd in seeds:
                    mx.random.seed(sd)
                    t0 = time.time()
                    arrays, sr = [], 24000
                    for res in model.generate(
                        text=seg["tts"],
                        lang_code="english",
                        ref_audio=str(args.ref_wav),
                        ref_text=None,  # Pure x-vector speaker conditioning — zero Chinese->English ICL drift!
                        stream=False,
                        speed=1.0,
                        max_tokens=max_tok,
                        temperature=temperature,
                        top_p=top_p,
                        repetition_penalty=rep_penalty,
                        verbose=False,
                    ):
                        wav = np.asarray(res.audio, dtype=np.float32).reshape(-1)
                        mx.eval(res.audio)
                        sr = res.sample_rate
                        arrays.append(wav)

                    full_wav = np.concatenate(arrays)
                    peak = float(np.max(np.abs(full_wav)))
                    if peak > 0.85:
                        full_wav = full_wav * (0.85 / peak)

                    raw_cand = args.raw_dir / f"{sid}_sd{sd}_raw.wav"
                    sf.write(raw_cand, full_wav, sr, subtype="PCM_16")

                    mp3_cand = args.raw_dir / f"{sid}_sd{sd}.mp3"
                    render_silky_mp3_en(raw_cand, mp3_cand)

                    # Measure ECAPA-TDNN speaker-embedding cosine similarity on mastered audio
                    e_cand = np.asarray(model.extract_speaker_embedding(load_mono_24k(mp3_cand))).reshape(-1)
                    c_ref = cos_sim(e_cand, e_ref)
                    c_orig = cos_sim(e_cand, e_orig)

                    dur, avg_r, max_b, fid, w_list = score_take_en(mp3_cand, seg["tts"], whisper_py=whisper_py)

                    # Combined objective: prioritize Kyle speaker-print lock + Whisper fidelity + calm pace
                    spk_pen = max(0.0, 0.974 - c_orig) * 220.0 + max(0.0, 0.968 - c_ref) * 160.0
                    dur_pen = 6.0 if dur > (count_en_syllables(seg["tts"]) / 2.6) else 0.0
                    pen = (
                        spk_pen
                        + dur_pen
                        + (1.0 - fid) * 24.0
                        + abs(avg_r - target_rate) * 1.0
                        + max(0.0, max_b - max_burst) * 1.8
                    )
                    print(
                        f"  [{sid} sd={sd}] dur={dur:.2f}s cos_ref={c_ref:.4f} cos_orig={c_orig:.4f} "
                        f"fid={fid:.3f} avg={avg_r:.2f}syl/s max={max_b:.2f}/s pen={pen:.2f} ({time.time()-t0:.1f}s)",
                        flush=True,
                    )
                    if best is None or pen < best[0]:
                        best = (pen, dur, c_ref, c_orig, avg_r, max_b, fid, raw_cand, mp3_cand, sd, w_list)
                    if (
                        c_orig >= 0.971
                        and c_ref >= 0.965
                        and fid >= 0.96
                        and 3.3 <= avg_r <= 4.95
                        and max_b <= max_burst + 0.2
                        and dur_pen == 0.0
                    ):
                        break

                _, dur, c_ref, c_orig, avg_r, max_b, fid, raw_best, mp3_best, sd_best, w_best = best
                (args.raw_dir / f"{sid}_raw.wav").write_bytes(raw_best.read_bytes())
                (args.out_dir / f"{sid}.mp3").write_bytes(mp3_best.read_bytes())
                words_cache[sid] = w_best
                sim_cache[sid] = {
                    "seed": sd_best,
                    "cosRef": round(c_ref, 4),
                    "cosOrig": round(c_orig, 4),
                    "fid": round(fid, 3),
                }
                words_cache_path.write_text(json.dumps(words_cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                sim_cache_path.write_text(json.dumps(sim_cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(
                    f"==> LOCKED {sid} seed={sd_best} | dur={dur:.2f}s cos_ref={c_ref:.4f} cos_orig={c_orig:.4f} fid={fid:.3f}",
                    flush=True,
                )

            del model
            gc.collect()
            mx.clear_cache()

    words_cache_path.write_text(json.dumps(words_cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sim_cache_path.write_text(json.dumps(sim_cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    reels = build_audition_reels(segments, args.out_dir, args.raw_dir)

    manifest_segs = []
    total_sec = 0.0
    for s in segments:
        sid = s["id"]
        mp3 = args.out_dir / f"{sid}.mp3"
        if not mp3.exists():
            continue
        dur = probe_duration(mp3)
        total_sec += dur
        words = words_cache.get(sid) or whisper_words_en(mp3, whisper_py=whisper_py)
        display_text = s.get("display") or s["tts"]
        cues = align_segment_cues_en(split_editorial_cues_en(display_text, max_chars=args.cue_max_chars), words, dur)
        manifest_segs.append(
            {
                "id": sid,
                "act": s.get("act", "act1"),
                "file": f"{sid}.mp3",
                "tts": s["tts"],
                "cues": cues,
                "durationSec": round(dur, 3),
                "durationFrames": int(round(dur * float(args.fps))),
                "speakerSim": sim_cache.get(sid, {}),
            }
        )

    min_orig = min((v["cosOrig"] for v in sim_cache.values()), default=0.0)
    avg_orig = sum(v["cosOrig"] for v in sim_cache.values()) / max(1, len(sim_cache))
    manifest = {
        "edition": f"{profile_slug(profile_name)}-v3.0-xvec-en",
        "lang": "english",
        "voiceProfile": profile_name,
        "voice": f"{profile_name} V3.0 Cross-Lingual Speaker-Lock (Qwen3-TTS pure x-vector mode ref_text=None, lang_code=english, temp=0.35, ECAPA-TDNN speaker-sim gated, silky velvet studio polish)",
        "referenceWav": str(args.ref_wav),
        "referenceSha256": ref_sha,
        "speakerSimMinOrig": round(min_orig, 4),
        "speakerSimAvgOrig": round(avg_orig, 4),
        "speed": 1.0,
        "fps": args.fps,
        "totalVoSec": round(total_sec, 2),
        "auditionReels": reels,
        "segments": manifest_segs,
    }
    mp = args.out_dir / "vo-manifest.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"\nWrote {mp} | total VO = {total_sec:.2f}s across {len(manifest_segs)} segments | "
        f"cos_orig min={min_orig:.4f} avg={avg_orig:.4f} | reels={reels}",
        flush=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Cinema Voiceover V3.0 Reusable Bilingual (Chinese ICL) & Cross-Lingual English (Pure x-vector) Pipeline"
    )
    ap.add_argument("--segments", type=Path, help="Path to segments.json")
    ap.add_argument("--lang", choices=["auto", "chinese", "english"], default="auto",
                    help="Language mode: auto (detect CJK), chinese (ICL + continuation), or english (pure x-vector speaker-lock)")
    ap.add_argument("--persona", choices=list(VOICE_PERSONAS.keys()), default="silky_exec",
                    help="Chinese voice persona preset: silky_exec (4.3 syl/s) | natural_conv (5.15 syl/s) | epic_doc (4.05 syl/s)")
    ap.add_argument("--emit-align", action="store_true", default=True,
                    help="Emit out/qa/align.json character-level timestamps for Word-Driven Motion (default: enabled)")
    ap.add_argument("--no-emit-align", dest="emit_align", action="store_false", help="Disable align.json export")
    ap.add_argument("--out-dir", type=Path, default=Path("public/audio/vo"), help="Output VO directory")
    ap.add_argument("--raw-dir", type=Path, default=Path("out/qa/vo_raw"), help="Raw WAV & audition reel directory")
    ap.add_argument("--ref-wav", type=Path, default=None,
                    help="Reference WAV path (or set CINEMA_VOICE_REF_WAV / place assets/voice_ref.wav)")
    ap.add_argument("--orig-ref-wav", type=Path, default=None,
                    help="Optional unstretched raw vocal stem WAV for dual ECAPA-TDNN speaker-sim gating in English mode")
    ap.add_argument("--ref-text", type=str, default=None,
                    help="Verbatim transcript of reference WAV (or set CINEMA_VOICE_REF_TEXT / <ref_wav>.json refText; Chinese ICL mode only)")
    ap.add_argument("--runtime-base", type=Path, default=None,
                    help="MLX voice runtime base directory (auto-detected from venv or CINEMA_VOICE_RUNTIME)")
    ap.add_argument("--model-dir", type=Path, default=None, help="Qwen3-TTS model directory (or set CINEMA_VOICE_MODEL_DIR)")
    ap.add_argument("--whisper-py", type=str, default=None,
                    help="Python binary with faster_whisper installed (auto-detects /usr/bin/python3 if omitted)")
    ap.add_argument("--only", nargs="*", help="Only process these segment IDs")
    ap.add_argument("--force", action="store_true", help="Force re-synthesis even if cached")
    ap.add_argument("--master-only", action="store_true", help="Re-apply silky mastering to existing raw WAVs without TTS")
    ap.add_argument("--max-seeds", type=int, default=None, help="Max candidate seeds per segment (default: 3 zh / 4 en)")
    ap.add_argument("--seed-offset", type=int, default=0, help="Offset added to segment seed when re-rolling takes")
    ap.add_argument("--temperature", type=float, default=None, help="Sampling temperature (default: 0.50 zh / 0.35 en)")
    ap.add_argument("--top-p", type=float, default=None, help="Sampling top_p (default: 0.82 zh / 0.80 en)")
    ap.add_argument("--repetition-penalty", type=float, default=None, help="Repetition penalty (default: 1.05 zh / 1.08 en)")
    ap.add_argument("--target-rate", type=float, default=None, help="Target avg syllable/sec (default: 4.30 zh / 4.15 en)")
    ap.add_argument("--max-burst", type=float, default=None, help="Max 2s sliding burst rate (default: 5.55 zh / 6.00 en)")
    ap.add_argument("--cue-max-chars", type=int, default=74, help="Max chars per single-line English subtitle cue")
    ap.add_argument("--fps", type=int, default=24, help="Video FPS for durationFrames calculation")
    ap.add_argument("--check", action="store_true", help="Verify reference WAV, model, ffmpeg, and faster_whisper without synthesizing")
    args = ap.parse_args()

    args.ref_wav = (args.ref_wav.expanduser() if args.ref_wav else discover_default_ref_wav())
    profile_meta = load_voice_profile_meta(args.ref_wav)
    profile_name = str(profile_meta.get("voiceProfile") or args.ref_wav.stem or "Cinema-Voice")
    ref_text = resolve_ref_text(args.ref_text, profile_meta)
    runtime_base = (args.runtime_base.expanduser() if args.runtime_base else discover_runtime_base(profile_meta))
    env_model_dir = os.environ.get("CINEMA_VOICE_MODEL_DIR")
    model_dir = (
        args.model_dir.expanduser()
        if args.model_dir
        else (Path(env_model_dir).expanduser() if env_model_dir else (runtime_base / "models" / "Qwen3-TTS-12Hz-1.7B-Base-8bit"))
    )
    whisper_py, whisper_ok = resolve_whisper_py(args.whisper_py)
    orig_stem = (args.orig_ref_wav.expanduser() if args.orig_ref_wav else discover_orig_stem_wav(profile_meta))
    if orig_stem is not None and not orig_stem.exists():
        orig_stem = None

    if args.check:
        info = {
            "version": "v3.0",
            "voiceProfile": profile_name,
            "voice": f"{profile_name} (V3.0 Standard — Chinese ICL + English Pure x-vector Speaker-Lock)",
            "supportedLangs": ["auto", "chinese", "english"],
            "personas": list(VOICE_PERSONAS.keys()),
            "refWav": str(args.ref_wav),
            "refExists": args.ref_wav.exists(),
            "refTextLoaded": bool(ref_text),
            "refSha256": hashlib.sha256(args.ref_wav.read_bytes()).hexdigest() if args.ref_wav.exists() else None,
            "refDurationSec": round(probe_duration(args.ref_wav), 3) if args.ref_wav.exists() else None,
            "origStemWav": str(orig_stem) if orig_stem else None,
            "origStemExists": bool(orig_stem and orig_stem.exists()),
            "runtimeBase": str(runtime_base),
            "modelDir": str(model_dir),
            "modelExists": model_dir.exists(),
            "whisperPy": whisper_py,
            "fasterWhisperOk": whisper_ok,
            "chineseDefaults": VOICE_PERSONAS["silky_exec"],
            "englishDefaults": {"mode": "pure x-vector (ref_text=None) + ECAPA-TDNN gate", "temperature": 0.35, "top_p": 0.80, "repetition_penalty": 1.08, "max_seeds": 4},
            "silkyFilter": SILKY_EQ_AND_DYNAMICS,
        }
        print(json.dumps(info, ensure_ascii=False, indent=2))
        sys.exit(0 if (info["refExists"] and info["modelExists"] and whisper_ok) else 1)

    if not args.segments or not args.segments.exists():
        ap.error("--segments <path/to/segments.json> is required unless --check is passed.")
    if not whisper_ok:
        raise RuntimeError(f"faster_whisper is not importable in {whisper_py!r}; pass --whisper-py <python_with_faster_whisper>")

    assert args.ref_wav.exists(), (
        f"Missing reference WAV: {args.ref_wav}. Pass --ref-wav, set CINEMA_VOICE_REF_WAV, "
        "or place a 24kHz mono WAV at assets/voice_ref.wav."
    )
    ref_sha = hashlib.sha256(args.ref_wav.read_bytes()).hexdigest()

    configure_offline_hf(runtime_base)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.raw_dir.mkdir(parents=True, exist_ok=True)

    segments = json.loads(args.segments.read_text(encoding="utf-8"))
    for s in segments:
        if "&" in s["tts"]:
            raise ValueError(
                f"[{s['id']}] Raw '&' found in tts text ({s['tts']!r}) — replace with 'and' or Chinese to avoid mispronunciation!"
            )

    lang_mode = detect_language_mode(segments, args.lang)
    print(f"{profile_name} V3.0 Pipeline | lang={lang_mode} (requested={args.lang}) | whisper_py={whisper_py}", flush=True)

    if lang_mode == "english":
        run_english_pipeline(args, segments, model_dir, ref_sha, whisper_py, orig_stem, profile_name)
    else:
        run_chinese_pipeline(args, segments, model_dir, ref_sha, whisper_py, ref_text, profile_name)


if __name__ == "__main__":
    main()
