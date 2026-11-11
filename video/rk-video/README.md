# rk-video

电影感产品视频制作技能：用真实页面截图、124 张镜头配方卡、Ink Press 宣传片模板、
卡点同步与声音设计，把前端项目或网页制作成 Remotion 产品宣传片。

> **出处说明**：本技能蒸馏自 [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft)
> （Apache-2.0 License，见 [LICENSE](LICENSE)），保留全部功能资产，
> 移除了原作者推广内容、宣传/赞助素材、多语言 README 与 CI/SEO 配置。感谢原作者的开源贡献。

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

# 本地浏览镜头画廊（样片需先拉取）
gallery/fetch-media.sh && cd gallery && python3 -m http.server 4178
```

详细工作流、核心理念与各资产用法见 [SKILL.md](SKILL.md)。
