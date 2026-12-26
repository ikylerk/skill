# cinema-broll-longform

电影感实拍长片 & 竖版观点短片制片技能（V2.0）：面向 **16:9 纪录片长片**、**3:4 / 9:16 竖版观点短片（Dan Koe / Kinfolk 视觉论文）** 与 **3:4 教学笔记视频** 的端到端 Remotion（24fps）制片工作流。

> 与兄弟技能 [`rk-video`](../rk-video/README.md) 明确分工：**`rk-video`** 专注 Web/桌面产品宣传片、真实网页截图与 125 张单镜头动效卡（30fps）；**`cinema-broll-longform`** 专注实拍 B-roll + AI Hero Shot + 口播配音 + 思维画布的叙事型长/中视频（24fps），并按需复用 `rk-video` 的 Freesound 音效选材、独立终检清单与后期工作台。

## 核心能力

| 模块 | 能力说明 |
|---|---|
| 🎨 **4 套严格四色美学预设** | `daylight-glacier-amber`（16:9 明亮冷光纪录片）、`sunlit-kinfolk`（3:4 暖调观点短片）、`notebook-ink-teal`（3:4 教学笔记）、`phoenix-emerald-gold`（深色黑金电影感），全链路 FFmpeg LUT 统色 + HSV 像素纯度审计 |
| 🛡 **跨工作区防撞库治理** | `build-blocklist` 自动扫描工作区历史项目的 `VIDEO-CREDITS.md` / `BGM-CREDITS.md` / `FREESOUND-CREDITS.md`，检索与调色阶段自动拦截已用素材 ID |
| 🎬 **实拍 + AI Hero Shot 混合供给** | `search-mixkit`（跨进程 ≤1 req/s 限流）+ `grade-broll` 批量下载/倒放/LUT 调色/生成 `VIDEO-CREDITS.md` 与预览拼图；支持本地 AI 视频与艺术底板无缝混剪 |
| 🧩 **复用式思维画布原语** | `CinemaEngine.tsx` + `MotionPrimitives.tsx`（`MindCanvasFrame` / `TheStopBeat` / `StrikeThroughReframe` / `StepLadderCard` / `ScissorsCompareCard` / `ChecklistTakeawayCard`），告别单片数千行一次性 SVG |
| 🎙 **V3.0 双语/跨语言配音与字级对齐** | `kyle_voice_pipeline.py` 内置常驻内存 `faster_whisper` Worker、三种中文语态预设（`silky_exec` / `natural_conv` / `epic_doc`）、纯 `x-vector` 英语跨语言锁声、`out/qa/align.json` 毫秒级字对齐与丝绒播音母带链 |
| 📡 **广电级审计与同 MD5 双母版** | `audit-cinema` 自动核查色板 hex / HSV 杂色比例 / 100% 素材利用率 / 违禁词 / 竖屏 `≥24px` 字号；支持单次静音 H.264 渲染 + 两遍 EBU R128（`-16.4 LUFS`）+ 无损合流，保证主版与无 BGM 版视频流 MD5 完全一致 |

## 快捷提示词模板

复制 → 替换 `【】` 占位符 → 直接发给 Agent 开拍：

| 模板 | 适用片型 | 推荐画幅与配色 |
|---|---|---|
| [01 · 竖版观点短片（视觉论文）](prompts/01-vertical-opinion-essay-3x4.md) | 小红书 / 视频号深度观点短片（Dan Koe 视觉论文 + `THE STOP` 静默反转） | `3:4` (`1080×1440`) · `sunlit-kinfolk` |
| [02 · 16:9 电影感长篇纪录片](prompts/02-longform-documentary-16x9.md) | B站 / YouTube 7–15 分钟高维深度叙事长片（多幕剧 + AI Hero Shot） | `16:9` (`1920×1080`) · `daylight-glacier-amber` 或 `phoenix-emerald-gold` |
| [03 · 3:4 教学笔记视频](prompts/03-notebook-teaching-3x4.md) | 知识拆解、方法论教学（`55%` B-roll + 渐进式学习卡片 + 要点清单） | `3:4` (`1080×1440`) · `notebook-ink-teal` |

## 目录结构

| 路径 | 说明 |
|---|---|
| `SKILL.md` | 技能入口：适用边界、5 项开拍参数、7 步制片工作流与常见坑 |
| `references/narrative-and-voice-playbook.md` | 叙事分层、移动端可读性、V3.0 配音语态与 BGM 混音手册 |
| `resources/CinemaEngine.tsx` | 4 套主题 Token、无黑闪蒙太奇引擎、电影字幕、连续 BGM 压低与双偏移 `sfxFrom` |
| `resources/MotionPrimitives.tsx` | 参数化思维画布原语库（自带安全区防顶格/防底部留白、防冻结微推镜） |
| `scripts/cinema_pipeline.py` | 零三方依赖 CLI（`uv run`）：`build-blocklist` / `search-mixkit` / `grade-broll` / `audit-cinema` / `split-standalone` |
| `scripts/kyle_voice_pipeline.py` | V3.0 双语/跨语言配音、字级对齐与自动 QA 标红管线（环境变量/本地配置驱动，零个人路径硬编码） |
| `assets/voice_profile.example.json` | 脱敏版声音配置模板（个人参考音频 `*.wav` 与本地配置已加入 `.gitignore`） |
| `prompts/` | 3 份即用型开拍提示词模板 |

## 快速开始

### 1. 准备依赖

- 必选：`uv`、`ffmpeg`、`ffprobe`、Node.js（Remotion 项目）
- 可选（本地语音合成）：Apple Silicon MLX `Qwen3-TTS-12Hz-1.7B-Base-8bit` 运行环境 + `faster_whisper`

### 2. 配置本地音色（仅使用本地 TTS 时）

仓库不包含任何个人录音文件。将你的 15–25 秒干净 `24kHz` 单声道参考人声保存至本地（已 `.gitignore`），或通过环境变量指定：

```bash
export CINEMA_VOICE_RUNTIME="/path/to/voice-runtime"
export CINEMA_VOICE_REF_WAV="/path/to/voice_ref.wav"
export CINEMA_VOICE_REF_TEXT="参考音频的逐字转写文本（仅中文 ICL 模式需要）"

# 验证语音环境
"$CINEMA_VOICE_RUNTIME/venv/bin/python" scripts/kyle_voice_pipeline.py --check
```

### 3. 运行核心制片 CLI

```bash
# 1) 扫描历史项目生成防撞库清单
uv run scripts/cinema_pipeline.py build-blocklist \
  --workspace-dir /path/to/video-workspace \
  --exclude-dir /path/to/current-project \
  --output out/qa/asset_blocklist.json

# 2) 按四色 LUT 批量调色 B-roll 与 AI Hero Shots
uv run scripts/cinema_pipeline.py grade-broll \
  --spec scripts/broll_spec.json \
  --aspect 3x4 \
  --palette sunlit-kinfolk \
  --blocklist out/qa/asset_blocklist.json \
  --out-dir public/videos \
  --contact-sheet out/qa/broll_contact_sheet.jpg \
  --output out/qa/broll-grade-report.json

# 3) 渲染前硬审计（四色纯度 / 资产 100% 使用 / 移动端字号 / 违禁词）
uv run scripts/cinema_pipeline.py audit-cinema \
  --project-dir /path/to/current-project \
  --palette sunlit-kinfolk \
  --aspect 3x4 \
  --spots-dir /path/to/current-project/out/qa/spots \
  --output /path/to/current-project/out/qa/cinema-audit.json
```

完整工作流与规范细则见 [SKILL.md](SKILL.md)。
