# rk-video

电影感产品视频制作技能：用真实页面截图、125 张镜头配方卡、Ink Press 宣传片模板、
卡点同步与声音设计，把前端项目或网页制作成 Remotion 产品宣传片（30fps · 16:9）。

> **与兄弟技能的分工**：本技能专注 Web/桌面产品宣传片、单镜头动效与 Freesound 音效/后期工具链；如果你要制作**实拍 B-roll + 口播配音的 16:9 纪录片长片或 3:4 / 9:16 竖版观点短片 / 教学笔记**（24fps），请使用 [`cinema-broll-longform`](../cinema-broll-longform/README.md)。

## 样片展示

以下 12 支样片由本技能的镜头配方卡直接渲染，每支 **精确 5 秒 · 30fps · 1920×1080**，
覆盖 10 类镜头风格。**点击封面播放对应视频**；配方卡源码在 `demos/`，方法论文档在
`references/shots/`。画面中的「video-shotcraft」是 demo 自带的演示品牌件，给自己的
产品做片时换成你的标志与文案即可。

<table>
  <tr>
    <td width="50%">
      <a href="samples/01-opening-fracture.mp4">
        <img alt="开场·瓦片碎片聚合" src="samples/posters/01-opening-fracture.jpg">
      </a>
      <p align="center"><b>开场 · 碎片聚合</b><br>瓦片从 3D 碎片态波纹聚合成整面海报，亮字后碎片旋转飞出 · <a href="prompts/01-opening-fracture.md">📝 提示词模板</a></p>
    </td>
    <td width="50%">
      <a href="samples/02-opening-spotlight-hero-card.mp4">
        <img alt="开场·聚光主角卡" src="samples/posters/02-opening-spotlight-hero-card.jpg">
      </a>
      <p align="center"><b>开场 · 聚光主角卡</b><br>剧场聚光扫过页面锁定一张卡，推进悬浮、轮廓光束 · <a href="prompts/02-opening-spotlight-hero-card.md">📝 提示词模板</a></p>
    </td>
  </tr>
  <tr>
    <td>
      <a href="samples/03-camera-bullet-time-freeze-orbit.mp4">
        <img alt="运镜·子弹时间" src="samples/posters/03-camera-bullet-time-freeze-orbit.jpg">
      </a>
      <p align="center"><b>运镜 · 子弹时间</b><br>bullet-time 冻结环绕，相机替观众「感受」而非「看」 · <a href="prompts/03-camera-bullet-time-freeze-orbit.md">📝 提示词模板</a></p>
    </td>
    <td>
      <a href="samples/04-transition-mosaic-reframe.mp4">
        <img alt="转场·马赛克重构" src="samples/posters/04-transition-mosaic-reframe.jpg">
      </a>
      <p align="center"><b>转场 · 马赛克重构</b><br>12 张瓦片在网格、mosaic、对角瀑布三种排版间连续变形 · <a href="prompts/04-transition-mosaic-reframe.md">📝 提示词模板</a></p>
    </td>
  </tr>
  <tr>
    <td>
      <a href="samples/05-typography-letter-drop-physics.mp4">
        <img alt="字版·重力落字" src="samples/posters/05-typography-letter-drop-physics.jpg">
      </a>
      <p align="center"><b>字版 · 重力落字</b><br>字符砸落、弹跳、歪斜站定，最后一拍集体立正归位 · <a href="prompts/05-typography-letter-drop-physics.md">📝 提示词模板</a></p>
    </td>
    <td>
      <a href="samples/06-rhythm-comic-panel-split.mp4">
        <img alt="节奏·漫画分格" src="samples/posters/06-rhythm-comic-panel-split.jpg">
      </a>
      <p align="center"><b>节奏 · 漫画分格</b><br>斜格劈出同一主体的三个机位，三格定格后末格吃屏成海报 · <a href="prompts/06-rhythm-comic-panel-split.md">📝 提示词模板</a></p>
    </td>
  </tr>
  <tr>
    <td>
      <a href="samples/07-data-unit-dot-swarm-regroup.mp4">
        <img alt="数据·点群重组" src="samples/posters/07-data-unit-dot-swarm-regroup.jpg">
      </a>
      <p align="center"><b>数据可视化 · 点群重组</b><br>点群三幕迁徙聚成数字——活体图表 · <a href="prompts/07-data-unit-dot-swarm-regroup.md">📝 提示词模板</a></p>
    </td>
    <td>
      <a href="samples/08-interaction-palette-theme-ripple.mp4">
        <img alt="交互·涟漪换肤" src="samples/posters/08-interaction-palette-theme-ripple.jpg">
      </a>
      <p align="center"><b>交互反馈 · 涟漪换肤</b><br>⌘K 面板收缩成点，涟漪从点荡开、扫过处就地换肤 · <a href="prompts/08-interaction-palette-theme-ripple.md">📝 提示词模板</a></p>
    </td>
  </tr>
  <tr>
    <td>
      <a href="samples/09-effects-hit-counter.mp4">
        <img alt="冲击·连击计数" src="samples/posters/09-effects-hit-counter.jpg">
      </a>
      <p align="center"><b>冲击光效 · 连击计数</b><br>顿帧 + 伤害数字 + combo 跳字的游戏式命中反馈 · <a href="prompts/09-effects-hit-counter.md">📝 提示词模板</a></p>
    </td>
    <td>
      <a href="samples/10-ui-entrance-deck-deal-flyin.mp4">
        <img alt="UI 入场·发牌飞入" src="samples/posters/10-ui-entrance-deck-deal-flyin.jpg">
      </a>
      <p align="center"><b>UI 入场 · 发牌飞入</b><br>牌堆特写开局，一摞卡发牌式甩进网格，相机升起俯瞰定格 · <a href="prompts/10-ui-entrance-deck-deal-flyin.md">📝 提示词模板</a></p>
    </td>
  </tr>
  <tr>
    <td>
      <a href="samples/11-ui-entrance-bento-light-up.mp4">
        <img alt="UI 入场·Bento 点亮" src="samples/posters/11-ui-entrance-bento-light-up.jpg">
      </a>
      <p align="center"><b>UI 入场 · Bento 点亮</b><br>整墙卡片逐格点亮，原位显形不位移 · <a href="prompts/11-ui-entrance-bento-light-up.md">📝 提示词模板</a></p>
    </td>
    <td>
      <a href="samples/12-outro-neon-triple-marquee.mp4">
        <img alt="收尾·霓虹跑马灯" src="samples/posters/12-outro-neon-triple-marquee.jpg">
      </a>
      <p align="center"><b>收尾 · 霓虹跑马灯</b><br>三行对向霓虹灯管巨字无限横滚，结尾逐行断电 · <a href="prompts/12-outro-neon-triple-marquee.md">📝 提示词模板</a></p>
    </td>
  </tr>
</table>

更多镜头（共 125 张卡）在 `gallery/` 画廊浏览，样片文件与逐卡说明见
[samples/README.md](samples/README.md)。

## 三种完整宣传片模式

1. **直接使用模板**：读 `template/TEMPLATE.md`，按镜头结构替换目标产品的截图、文案和品牌信息。
2. **自主自由创作**：读 `references/pipeline.md`，Agent 自主决定视觉方向、分镜、素材和音频，连续推进到成片。
3. **共同创作**：读 `references/guided-free-creation.md`，用户依次确认产品简报、视觉方向、镜头映射和最终分镜。

另有**单镜头/单动效**用法：从 `references/shots/`（125 张配方卡）选卡，
读卡全文并按「参考实现」定位 demo 源码，适配到目标素材。

## 目录结构

| 目录 | 内容 |
|------|------|
| `SKILL.md` | 技能入口：触发条件、核心理念、工作流、资产使用方式 |
| `references/` | 方法论：流水线、审美准则、卡点同步、声音设计、125 张镜头配方卡 |
| `demos/` | 每张镜头卡的自包含 Remotion demo 源码 |
| `samples/` | 12 支 5 秒风格样片（mp4 + 封面图），即上方的展示网格 |
| `prompts/` | 每支样片风格的快捷提示词模板（复制填空即可下单制作） |
| `template/` | 已验收的完整宣传片可渲染工程（Ink Press） |
| `assets/lib/` | 可复用组件：PageCam、ClipCard、DigitRoll 等 |
| `assets/scripts/` | 页面截图、Freesound SFX 选材等脚本 |
| `assets/audio/bgm/` | 5 首 BGM 备选（授权见 `assets/audio/ATTRIBUTION.md`） |
| `workbench/` | 动效工作台：成片按镜头/转场/字幕/音效拆轨可视化调整 |
| `gallery/` | 静态画廊：在线浏览动态样片、挑选镜头 |
| `jianying-export/` | 导出剪映工程文件 |
| `publish/` | 社交平台发布脚本（Upload-Post API） |

## 快速开始

```bash
# 渲染模板宣传片
cd template && npm install && npx remotion render src/index.ts AiflPromo out/promo.mp4

# 渲染单张镜头卡 demo（入口文件注册对应 Composition 后）
cd template && npx remotion render src/render-root.tsx <CompositionId> out.mp4

# 本地浏览镜头画廊（样片需先拉取）
gallery/fetch-media.sh && cd gallery && python3 -m http.server 4178
```

详细工作流、核心理念与各资产用法见 [SKILL.md](SKILL.md)。
