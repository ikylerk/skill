# samples/ — 样片文件

用本技能（rk-video）的镜头配方卡实际渲染出的 12 支样片，覆盖 10 类镜头风格，
每支 **精确 5 秒（150f）· 30fps · 1920×1080**。带封面图的展示网格见
[上级 README](../README.md#样片展示)（点击封面播放）。

- `*.mp4` — 样片视频（渲染自对应镜头卡 demo 的前 150 帧）
- `posters/*.jpg` — 每支样片第 2.5 秒的封面帧（供 README 网格展示）

| 样片 | 提示词 | 风格类别 | 镜头卡 | 效果说明 |
|------|--------|----------|--------|----------|
| `01-opening-fracture.mp4` | [📝](../prompts/01-opening-fracture.md) | 开场 | fracture | 5×5 瓦片从 3D 碎片态波纹聚合成整面海报，停一拍亮字后碎片旋转飞出 |
| `02-opening-spotlight-hero-card.mp4` | [📝](../prompts/02-opening-spotlight-hero-card.md) | 开场 | spotlight-hero-card | 剧场聚光扫过页面锁定一张卡，推进悬浮、轮廓光束、贴回原位 |
| `03-camera-bullet-time-freeze-orbit.mp4` | [📝](../prompts/03-camera-bullet-time-freeze-orbit.md) | 运镜 | tension-camera-moves | bullet-time 冻结环绕——相机替观众「感受」而非「看」 |
| `04-transition-mosaic-reframe.mp4` | [📝](../prompts/04-transition-mosaic-reframe.md) | 转场 | mosaic-reframe | 12 张瓦片在网格、feature mosaic、对角瀑布三种排版间连续变形 |
| `05-typography-letter-drop-physics.mp4` | [📝](../prompts/05-typography-letter-drop-physics.md) | 字版 | type-entrance-moves | 字符重力砸落、弹跳、歪斜站定，最后一拍集体立正归位 |
| `06-rhythm-comic-panel-split.mp4` | [📝](../prompts/06-rhythm-comic-panel-split.md) | 节奏 | panel-grid-moves | 漫画斜格劈出同一主体的三个机位，三格定格后末格吃屏成海报 |
| `07-data-unit-dot-swarm-regroup.mp4` | [📝](../prompts/07-data-unit-dot-swarm-regroup.md) | 数据可视化 | chart-live-moves | 点群三幕迁徙聚成数字——活体图表 |
| `08-interaction-palette-theme-ripple.mp4` | [📝](../prompts/08-interaction-palette-theme-ripple.md) | 交互反馈 | theme-switch-moves | ⌘K 面板收缩成点，涟漪从点荡开换肤 |
| `09-effects-hit-counter.mp4` | [📝](../prompts/09-effects-hit-counter.md) | 冲击光效 | impact-feedback | 连招计数：顿帧 + 伤害数字 + combo 跳字 |
| `10-ui-entrance-deck-deal-flyin.mp4` | [📝](../prompts/10-ui-entrance-deck-deal-flyin.md) | UI 入场（位移型） | deck-deal-flyin | 牌堆特写开局，一摞卡发牌式甩进网格，相机升起俯瞰定格 |
| `11-ui-entrance-bento-light-up.mp4` | [📝](../prompts/11-ui-entrance-bento-light-up.md) | UI 入场（原位型） | wall-reveal-moves | Bento 墙逐格点亮，全部原位显形不位移 |
| `12-outro-neon-triple-marquee.mp4` | [📝](../prompts/12-outro-neon-triple-marquee.md) | 收尾 | neon-triple-marquee | 三行对向霓虹跑马灯 recap，相位轮流点亮、结尾逐行断电 |

画面中的「video-shotcraft」品牌与文案是 demo 自带的演示品牌件
（`demos/_fixtures/Brand.tsx`），给自己的产品做片时换成你的标志与文案即可。

## 复现

```bash
# 渲染任意镜头卡 demo（在仓库根准备一个注册了对应 Composition 的入口文件），
# 取前 150 帧即得 5 秒样片
cd template && npx remotion render src/render-root.tsx <CompositionId> out.mp4 --frames=0-149
```

全部 125 张镜头卡可在 `gallery/`（`python3 -m http.server 4178`）浏览动态样片后按名挑卡。
