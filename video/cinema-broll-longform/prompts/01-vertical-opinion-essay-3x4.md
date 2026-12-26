# 01 · 竖版观点短片 / 视觉论文（3:4 · Sunlit Kinfolk）

> 适用：小红书 / 视频号 / 公众号深度观点短片（3.5–7 分钟，Dan Koe 视觉论文风格 + `THE STOP` 静默反转 + Word-Driven Motion）

## 提示词模板

```text
用 cinema-broll-longform 制作一支 3:4 竖版观点短片（视觉论文风格）。
- 主题与核心论点：【一句话核心观点 / 反常识命题】
- 目标受众：【如 创业者 / 职场管理者 / 关注健康管理的人群】
- 参考文稿或要点：【粘贴脚本初稿，或给出 3–5 个核心论据】
- 规格：3:4（1080×1440）· 24fps · 目标时长【3.5–5 分钟】
- 视觉主题：sunlit-kinfolk（暖象牙白 + 浓缩咖啡黑 + 陶土红 + 植物青，严格 4 色）
- 画面构成：≥75% 实拍 B-roll（按 sunlit-kinfolk LUT 调色）+ 3–4 个思维画布（复用 MotionPrimitives.tsx）+ 1 处 THE STOP 静默反转
- 配音与字幕：V3.0 中文口播（persona: natural_conv），移动端无边框中文字幕（不显示英文小副行），开启 align.json 字级对齐驱动动效
- 合规禁词：【列出需规避的敏感词/品牌词；默认禁用私信/关注/扫码等引流词】
- 工作区防撞库：【工作区父目录路径，用于 build-blocklist 避免素材重复】
- 交付：通过 audit-cinema 与 Contact Sheet 视觉验收后，交付主版与无 BGM 版双母版（EBU R128 -16.4 LUFS，同视频流 MD5）
```

## 示例（填好版）

```text
用 cinema-broll-longform 制作一支 3:4 竖版观点短片：
- 主题与核心论点：为什么 90% 的健康管理在 90 天内就会放弃——不是意志力问题，而是反馈周期错配
- 目标受众：35–55 岁高压创业者与企业管理者
- 规格：3:4（1080×1440）· 24fps · 约 4 分钟
- 视觉主题：sunlit-kinfolk
- 画面构成：≥75% 实拍 B-roll + 3 个复用思维画布（StrikeThroughReframe + ScissorsCompareCard + StepLadderCard）+ 1 处 THE STOP 静默反转
- 配音与字幕：natural_conv 语态，关闭竖屏英文小副行，使用 align.json 驱动划线与曲线出现
- 合规禁词：不提具体医院与药企名称，禁用所有引流词
- 交付：通过四色纯度与竖屏字号审计后，输出主版与无 BGM 双母版
```
