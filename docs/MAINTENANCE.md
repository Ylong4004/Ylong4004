# Setup and maintenance / 部署与维护

## Use this as your profile

将本项目文件放进公开仓库 **`Ylong4004/Ylong4004`**，提交到默认分支。
根目录的 `README.md` 会成为个人主页内容。当前只生成了本地文件，没有向
GitHub 推送或部署；Actions 会在文件推送后运行。

## What to edit

| File | Edit here |
| --- | --- |
| `profile.json` | 账号、名称、工作室、终端与卡片文案、配色；`artwork` 设置昼夜底图、Logo、手部帧路径和动画周期。README 正文仍需同步编辑。 |
| `README.md` | 简介、项目说明、协作项目、常用技术和公开链接。新增卡片时同步修改图片引用。 |
| `scripts/scene.py` | 房间的手部蒙版、窗玻璃蒙版、像素签名和循环动画。精细场景由 PNG 源图提供。 |
| `scripts/brand.py` | 原 Logo 字标的嵌入、alpha 蒙版、扫描光与独立品牌横幅。 |
| `assets/source/` | 原始 Logo、精细昼夜像素插画、两种敲键盘姿态、提示词与导出的局部贴片。 |
| `scripts/generate.py` | 终端、分割线、项目工作台版式，以及资源生成列表。 |
| `scripts/update_activity.py` | 贡献数据来源、验证、缓存与方块地形。 |
| `.github/workflows/update-profile.yml` | 定时更新时间及自动提交步骤。 |
| `docs/RESEARCH.md` | 内容来源和核实记录。修改“24 games”等数字前重新阅读源仓库。 |

`profile.json` 中的调色板驱动项目卡片、终端与分割线。房间像素画使用
`assets/source/pixel-workshop-night.png` 和 `pixel-workshop-day.png` 的原始像素配色。
`artwork` 中可调整 `typing_seconds`（默认 1.8）、`day_night_seconds`（默认 48）、
`playhead_seconds`（默认 8）和 `logo_seconds`（默认 12），然后重新运行生成器。
贡献花园有独立的深浅色对比度色阶，位于 `scripts/update_activity.py`。
需要调整长名称或长文案时，同时检查手机构图中的文字宽度。

所有 SVG 都是生成文件，手工修改会在下次生成时被覆盖。
新增项目卡片时，给 `profile.json` 的 `projects` 添加条目（`id/name/repo/kind/caption/tags`），
`kind` 使用 `animation`、`replay` 或 `model`，再在 README 添加对应的链接和 `<picture>`。

## Local commands

Requires **Python 3.9+**. 生成器和校验不需要第三方 Python 包。

```sh
python scripts/generate.py
python scripts/update_activity.py --offline
python scripts/generate.py --check
python scripts/update_activity.py --offline --check
python scripts/validate.py
python -m unittest discover -s tests
```

抓取真实的新贡献数据：

```sh
python scripts/update_activity.py
```

存在环境变量 `GITHUB_TOKEN` 或 `GH_TOKEN` 时，先查询 GitHub GraphQL；否则读取
官方公开贡献日历。没有 token 也能运行。不要将 token 写入配置或提交到仓库。
网络失败时保留原抓取时间并标记缓存；从未取得数据时显示等待状态，不能估算或随机填图。
离线校验只读取缓存，不访问网络，也不修改文件。

可选预览默认离线生成近似 Markdown HTML，再用浏览器打开输出路径：

```sh
python scripts/preview.py
```

生成到 `.preview/index.html`，目录被 Git 忽略。添加 `--github` 可选尝试 GitHub
Markdown API；仅该选项会将 README 文本发给 GitHub，接口不可用时退回本地渲染。
此命令不会发布网站。Markdown 与外层样式只是近似 GitHub README 容器。
SVG 也可以直接用浏览器打开。预览截图见 `docs/previews/`。

## Detailed artwork and animation

精细场景及两组手部姿态由内置 Imagegen 生成；完整提示词见
`assets/source/provenance.json`。这些 PNG 已保存在项目内，日常生成无需图片 API、
密钥或联网。`scripts/scene.py` 把静态像素画与手部贴片、窗景贴片、播放头和灯光组合成
可在图片模式下播放的 SVG。手部采用离散帧，窗外采用缓慢昼夜交替。

`fimel-studio-original.png` 是你提供的原文件。宽横幅使用其中心 FIMEL / STUDIO
字标裁切，保留原字形；完整画布和透明信息保留在原图中。
`assets/generated/fimel-original-dark.svg` 另外提供保留完整画布的正方形动态款，
也有浅色与静态版本。适配 README 的宽横幅则使用 `fimel-dark.svg` 等文件。
替换 Logo 或动作源图后，
才需要重新导出贴片。这个可选步骤需要 Node.js 和 Playwright：

```sh
npm ci
npm run sprites
python scripts/generate.py
npm run check:motion
```

Windows 默认使用已安装的 Edge。其他平台可先运行 `npx playwright install chromium`，
或用环境变量 `PIXEL_BROWSER_PATH` 指定浏览器可执行文件。`npm run sprites` 仅做无损
矩形裁切和 PNG 编码；不会重新绘图、改变配色或调用 AI。裁切坐标在
`scripts/export_sprites.cjs`。更换构图时还需同步 `scripts/scene.py` 的蒙版与定位。

导出的 `assets/source/sprites/` 需要一起提交。Actions 直接读取它们，不安装 Node
依赖，也不重复导出 PNG。大图使用 PNG 内嵌，所以单个动态房间约 3.8 MB；
浏览器只选择当前屏宽与主题对应的一份。Logo 横幅和房间均提供静态版本。

## Automation

- **Refresh profile assets**：每天 UTC **02:23**，即北京时间 **10:23**；也支持
  **Actions → Refresh profile assets → Run workflow**，以及相关源码推送触发。
- **Validate profile**：推送、Pull Request 和手动执行，离线检查生成一致性、图片引用、
  SVG 约束和贡献数据解析逻辑。
- 只提交 `assets/generated/` 和 `data/activity.json` 的变化，无需个人 PAT。
- 默认仅授予读取权限，只有刷新任务具有 `contents: write`。第三方 Actions 固定到
  已核实的官方版本提交 SHA；无第三方统计服务或额外包安装步骤。

如果刷新成功但无法提交，请检查 Actions 是否启用、组织是否允许写入，以及默认
分支保护规则。如果规则要求 PR，请把更新提交改到专用分支后走 PR。
`GITHUB_TOKEN` 产生的提交通常不会再次触发 push 工作流，所以刷新任务会在提交前
自行运行完整校验。若有 required status checks，按仓库保护规则调整机器人提交流程。
GitHub 的定时任务可能延迟；长期不活动的公开仓库也可能需要重新启用计划任务。

## Rendering and accessibility

- README 不执行页面脚本；SVG 作为独立图片加载。没有 React 运行时、JS、iframe、
  `foreignObject`、远程字体或悬浮交互依赖。
- `<picture>` 按屏幕宽度、浏览器颜色偏好选择资源。用户在 GitHub 手动选择的主题
  可能与浏览器偏好不同，两者无法由 SVG 图片可靠同步；默认图片为完整浅色版本。
- 桌面房间 `960×540`，手机房间 `480×295`，手机版使用更紧的焦点裁切；卡片和统计也有手机版本。
- SVG 的精细场景与 Logo 使用内嵌 PNG，没有外部图片依赖。PNG 是图像数据，
  不会引入页面脚本；校验器只允许符合签名的 base64 PNG。
- 减少动画偏好会优先选择 `*-static.svg`；动态 SVG 内部也有 `prefers-reduced-motion`
  规则。不同客户端可能停止 SVG 动画，所有资源都保留完整静态内容。
- 卡片点击跳转由外层 HTML 链接实现，正文里也保留可访问的项目文字链接与说明。
- README 重要信息不会只写在图片内；所有图片带替代文本，SVG 自身带 title/desc。
- GitHub 图片代理可能缓存资源。更新后先检查默认分支文件内容，再等待代理刷新。
  本地浏览器通过不等于已在 GitHub 登录态主页进行端到端验收。

## Repository structure

```text
README.md
profile.json
assets/generated/          # scene / brand / terminal / project / activity SVGs
assets/source/             # original PNGs, typing poses, prompts and sprite crops
data/activity.json         # verified, timestamped activity snapshot
scripts/
  scene.py                 # pixel-art composition and loop animation
  brand.py                 # supplied Fimel wordmark and scan animation
  export_sprites.cjs       # optional lossless crop export
  check_motion.cjs         # optional browser motion regression checks
  generate.py              # deterministic artwork generator
  update_activity.py       # official contribution sources + garden renderer
  validate.py              # README + SVG constraints
  preview.py               # optional GitHub Markdown API preview
tests/test_activity.py     # data integrity regression tests
.github/workflows/
  update-profile.yml
  validate-profile.yml
docs/
  DESIGN.md
  RESEARCH.md
  MAINTENANCE.md
  VALIDATION.md
  previews/
  skills/frontend-design/  # source skill + upstream license
```
