# 02 · 16:9 电影感长篇纪录片（Daylight Glacier / Emerald-Gold）

> 适用：B 站 / YouTube / 品牌旗舰深度叙事长片（7–15 分钟，多幕剧结构 + 实拍 B-roll + 3–5 支 AI Hero Shot + 双语影院字幕）

## 提示词模板

```text
用 cinema-broll-longform 制作一支 16:9 电影感深度长片。
- 影片主题与主线：【宏大命题 / 行业趋势 / 品牌叙事主线】
- 分幕结构：【如 第一幕 现实困境 → 第二幕 底层机制 → 第三幕 未来十年范式】
- 目标受众：【高维决策者 / 投资人 / 行业从业者】
- 规格：16:9（1920×1080）· 24fps · 目标时长【8–12 分钟】
- 视觉主题：【daylight-glacier-amber（明亮高调冷灰冰川青+琥珀金）或 phoenix-emerald-gold（深色黑金翡翠）】
- 画面构成：≥78% 实拍 B-roll（LUT 统色，每 5–9 秒切镜）+ 3–5 个核心隐喻 AI Hero Shots + 3–5 个极简思维画布
- 配音与字幕：V3.0 配音（中文选 epic_doc 或 natural_conv；纯英文片自动走 pure x-vector 跨语言锁声），16:9 双语影院无边框字幕
- 声音与转场：10f 无黑闪正弦叠化、连续 BGM 压低（duckFloor=0.72）、48–52f 乐章交叉淡化；必要 SFX 用 rk-video 的 sfx-source.py 从 Freesound 选材
- 工作区防撞库：【工作区父目录路径】
- 交付：通过 audit-cinema + Spot QA + 独立终检后，交付主版与无 BGM 版同 MD5 双母版（EBU R128 -16.4 LUFS）
```
