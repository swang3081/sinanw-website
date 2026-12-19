# Sinan Wang's websites

网站源代码统一维护在 [swang3081/sinanw-website](https://github.com/swang3081/sinanw-website)。
个人主页和 Gallery 保留原 Carrd 设计。LoCoSplat、HamWave、OGPP、VPFM、EVM 使用与
[EPIC](https://swang3081.github.io/EPIC/) 一致的字体、配色、导航和论文展示布局。

| 页面 | 主站内路径 | 独立项目页的目标规范地址 |
| --- | --- | --- |
| Homepage | https://sinanw.com/ | — |
| Gallery | https://sinanw.com/#gallery | — |
| LoCoSplat | https://sinanw.com/locosplat/ | — |
| HamWave | https://sinanw.com/hamwave/ | https://hamwave.sinanw.com/ |
| OGPP | https://sinanw.com/ogpp/ | https://ogpp.sinanw.com/ |
| VPFM | https://sinanw.com/vpfm/ | https://vpfm.sinanw.com/ |
| EVM | https://sinanw.com/evm/ | https://evm.sinanw.com/ |

LoCoSplat 仅通过主站的 `/locosplat/` 发布，推送到中央仓库 `main` 即可更新。
其余四个项目已于 2026 年 12 月 14 日完成改版和子域名迁移。原子域名均指向 GitHub Pages，
HTTPS 证书已签发并开启强制 HTTPS，页面和媒体访问已验证。个人主页和原 EPIC
分享地址保持正常。

## 日常修改与预览

需要 Python 3.10+，构建和检查不依赖第三方 Python 包，也不需要 Node.js。

```sh
python scripts/build.py
python scripts/check.py
python -m http.server 4173 --bind 127.0.0.1 --directory dist
```

打开 http://127.0.0.1:4173/ 预览。修改结构或媒体后，检查桌面与手机布局、导航、
图片原图链接、YouTube 播放器和 BibTeX 复制按钮。不要提交 `dist/`、验证截图、日志或凭据。

| 文件 | 用途 |
| --- | --- |
| `src/data/home.json` | 个人介绍、Gallery 和主页论文列表 |
| `src/components/publication.html` | 主页论文的共用组件 |
| `src/data/{locosplat,hamwave,ogpp,vpfm,evm}.json` | 项目页的文字与结构化内容 |
| `src/pages/project.html` | 五个项目共用的页面模板 |
| `src/components/project-video.html` | 仅在提供 YouTube 视频时显示 |
| `scripts/project_pages.py` | 将项目 JSON 渲染为页面内容 |
| `public/styles/project.css` | EPIC 风格的共用样式与响应式规则 |
| `public/scripts/project.js` | 项目导航、图片对比和 BibTeX 复制 |
| `public/<project>/figures/` | 论文图的无损 PNG 预览和原始 PDF |
| `scripts/export_project.py` | 导出单个项目供独立子域名部署 |
| `deployment/project-page.yml` | 独立项目仓库使用的 Actions 工作流模板 |

项目 JSON 的 `texts` 保留原标题（`text06`）、会议（`text02`）、摘要（`text07`）
和 BibTeX（`text01`）。新 `project` 对象包含 `authors`、`affiliations`、`links`、
`youtube`、`hero`、`stats`、`sections` 等字段。修改作者区时编辑 `project.authors`；
旧 `texts.text05` 仅保留迁移记录。新增结果图放入 `sections[].figures`，提供
`src`、`original`、`alt`、`caption`，可指定尺寸和 `layout: "narrow"`。

LoCoSplat 的 `source_url` 用作页面规范地址。模型链接在 `project.links.models`，
首屏滑块的成对图片在 `project.hero.comparisons`。评测表在 `sections` 的
`results.benchmark` 中，按 `views` 顺序填写每个方法的 PSNR、SSIM 和 LPIPS，
显存不足填 `null`，未报告填 `"unreported"`。效率和迁移实验在相应章节的 `tables`
中，列名末尾的 ↑ 或 ↓ 决定每列最优值的加粗方向。更新数据时对照修订稿与
[开源库结果](https://github.com/swang3081/LoCoSplat#results)，并同步核对摘要、图片说明和首屏数字。
论文列表的缩略图和链接另见 `src/data/home.json`。

论文图片从 arXiv 源文件提取，点击预览可打开原始 PDF。素材来源、尺寸和处理方式见
[项目媒体记录](docs/project-media.md)。YouTube 使用既有视频嵌入，未重新压缩视频。

### 添加主页论文

按论文署名顺序填写 `authors_html`，作者之间用英文逗号分隔。构建时自动识别
`Sinan Wang` 的署名位置，Selected Publications 默认只显示第一或第二作者的论文。
单篇论文可用 `"selected": true` 加入精选，或用 `"selected": false` 仅在完整列表显示。
目前第三作者的论文中，只有 Hermite-NGP 标记了 `"selected": true`。
All Publications 按 `publications` 数组顺序显示全部论文，两栏的数量会自动更新。

在 `src/data/home.json` 的 `author_urls` 里维护作者主页，姓名按论文里的拼写填写，
不含星号或 HTML 标签。构建时会为所有匹配的署名加上链接。没有对应网址的姓名保留为纯文本。

每篇论文用 `topics` 按显示顺序列出 2–3 个研究方向。标签在资源链接下方单独成行，
没有链接时显示在发表信息下方。流体和布料模拟类论文同时标注 `Physical Simulation`。
相同标签共用 `public/styles/publications.css` 里的配色，新标签默认显示为灰色。
构建时会根据该样式表的内容自动更新引用地址中的版本号。

在 `src/data/home.json` 的 `publications` 开头添加一项，沿用 publication 组件。
新论文可以省略 `layout`；已有论文的 `layout` 用于保持原来的排版。

```json
{
  "title_html": "Paper title",
  "topics": ["Physical Simulation", "Fluid Simulation", "Real-Time"],
  "authors_html": "<strong>Sinan Wang</strong>, Other Author",
  "venue_html": "<em>Conference 2027</em>",
  "thumbnail": "assets/images/new-paper.jpg",
  "thumbnail_alt": "Paper teaser",
  "links": [{ "label": "webpage", "url": "https://example.com/" }]
}
```

给 Codex / Claude 的示例指令：

> 修改 `swang3081/sinanw-website` 的 `src/data/hamwave.json`，更新项目介绍或结果图。
> 保持现有项目页风格，运行 build/check，检查桌面和手机布局，再发布相应项目。

## 发布与仓库分工

`sinanw-website` 是唯一内容源。推送到它的 `main` 会自动构建、检查并发布个人主页、
Gallery 和 `/hamwave/` 等主站内路径。Pull request 只构建和检查，不部署。

四个子域名各使用一个部署仓库：`hamwave-project-page`、`ogpp-project-page`、
`vpfm-project-page`、`evm-project-page`，均位于 `swang3081` 下。它们的 Actions
检出中央仓库的 `main`，构建后只导出对应项目；日常内容应修改中央仓库。

```sh
# 首次准备四个部署仓库、工作流和 Pages 设置
python scripts/publish_projects.py --setup

# 中央仓库的新版本进入 main 后，发布四个子域名
python scripts/publish_projects.py --publish

# 也可只发布或检查一个项目
python scripts/publish_projects.py --publish hamwave
python scripts/publish_projects.py --status

# 证书已就绪后开启 HTTPS 强制跳转
python scripts/publish_projects.py --enforce-https
```

发布脚本使用当前 Git 凭据进行 GitHub API 操作，不需要另存长期 token 或增加部署
secret。子仓库工作流通过 GitHub 自带的短期令牌发布；`--status` 用于检查实际状态。

Squarespace 中 `hamwave`、`ogpp`、`vpfm`、`evm` 的旧 Carrd A 记录已替换为
指向 `swang3081.github.io` 的 CNAME。后续日常内容更新无需修改 DNS 或域名绑定。
若新增其他子域名，应先准备对应 Pages 站点，再修改 DNS，并验证证书和 HTTPS 访问；
不要把“工作流成功”视为域名切换已完成。

[EPIC 的源仓库](https://github.com/swang3081/EPIC) 独立维护，本次改版不修改它。
中央仓库应继续命名为 `sinanw-website`：恢复为 `swang3081.github.io` 并绑定
`sinanw.com` 会让其他项目继承用户站点域名，再次改变 EPIC 的访问路径。

## 迁移基线与质量检查

原 Carrd 的 `public/styles/{home,hamwave,ogpp,vpfm,evm}.css`、对应旧脚本、
原始媒体和旧页面模板仍保留。项目新版使用独立的共用样式，不覆盖迁移基线。
`migration/original/` 不可修改；`migration/assets.json` 记录原媒体的来源和哈希。

日常必须运行 `python scripts/build.py` 和 `python scripts/check.py`。检查覆盖本地资源、
重复 ID、项目导航、可访问媒体、原图链接，以及摘要和 BibTeX 的完整性。
`python scripts/check.py --fidelity` 是历史迁移对照：本次主动改版后，项目页 DOM
与 Carrd 不同属于预期，不应据此撤销新版。不要为普通更新运行
`scripts/import_carrd.py`，它会覆盖源数据。

Copyright © Sinan Wang. Existing content and media retain their original rights.
