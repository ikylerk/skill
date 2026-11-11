# samples/ — 样片展示

用本技能（rk-video）的镜头配方卡实际渲染出的 12 支样片，覆盖 10 类镜头风格，
30fps / 1920×1080。画面中的「video-shotcraft」品牌与文案是 demo 自带的演示
品牌件（`demos/_fixtures/Brand.tsx`），给自己的产品做片时换成你的标志与文案即可。
每支样片对应的配方卡源码在 `demos/` 下，方法论文档在
`references/shots/` 下——想复用哪个效果，按文件名找到对应卡与 demo 即可。

| 样片 | 风格类别 | 镜头卡 | 效果说明 |
|------|----------|--------|----------|
| `01-opening-fracture.mp4` | 开场 | fracture | 5×5 瓦片从 3D 碎片态波纹聚合成整面海报，停一拍亮字后碎片旋转飞出 |
| `02-opening-spotlight-hero-card.mp4` | 开场 | spotlight-hero-card | 剧场聚光扫过页面锁定一张卡，推进悬浮、轮廓光束、贴回原位 |
| `03-camera-bullet-time-freeze-orbit.mp4` | 运镜 | tension-camera-moves | bullet-time 冻结环绕——相机替观众"感受"而非"看" |
| `04-transition-versus-slam.mp4` | 转场 | transition-hidden-cut | 对撞开屏式藏切转场，硬切藏在撞击的 1-3 帧里 |
| `05-typography-letter-drop-physics.mp4` | 字版 | type-entrance-moves | 字符重力砸落、弹跳、歪斜站定，最后一拍集体立正归位 |
| `06-rhythm-trailer-bumper.mp4` | 节奏 | trailer-grammar-moves | 前置速剪钩子：三镜 9f 速剪 + 黑场静默一拍，再开场标题 |
| `07-data-unit-dot-swarm-regroup.mp4` | 数据可视化 | chart-live-moves | 点群三幕迁徙聚成数字——活体图表 |
| `08-interaction-theme-sweep-toggle.mp4` | 交互反馈 | theme-switch-moves | 斜向扫场换肤，边界扫过处就地切换明暗主题 |
| `09-effects-score-slam.mp4` | 冲击光效 | slam-entrance-moves | 比分砸落式高能入场 |
| `10-ui-entrance-deck-deal-flyin.mp4` | UI 入场（位移型） | deck-deal-flyin | 牌堆特写开局，一摞卡发牌式甩进网格，相机升起俯瞰定格 |
| `11-ui-entrance-bento-light-up.mp4` | UI 入场（原位型） | wall-reveal-moves | Bento 墙逐格点亮，全部原位显形不位移 |
| `12-outro-neon-triple-marquee.mp4` | 收尾 | neon-triple-marquee | 三行对向霓虹跑马灯 recap，相位轮流点亮、结尾逐行断电 |

## 复现

```bash
# 渲染任意镜头卡 demo（在仓库根准备一个注册了对应 Composition 的入口文件）
cd template && npx remotion render src/render-root.tsx <CompositionId> out.mp4
```

全部 125 张镜头卡可在 `gallery/`（`python3 -m http.server 4178`）浏览动态样片后按名挑卡。
