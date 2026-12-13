# Sinan Wang's websites

The original Carrd designs, migrated to GitHub Pages. The homepage, Gallery,
HamWave, OGPP, VPFM, and EVM retain their original content, CSS, responsive
breakpoints, images, backgrounds, animations, and YouTube embeds.

| Website | GitHub Pages preview | Existing domain |
| --- | --- | --- |
| Homepage | https://swang3081.github.io/ | https://sinanw.com/ |
| Gallery | https://swang3081.github.io/#gallery | https://sinanw.com/#gallery |
| HamWave | https://swang3081.github.io/hamwave/ | https://hamwave.sinanw.com/ |
| OGPP | https://swang3081.github.io/ogpp/ | https://ogpp.sinanw.com/ |
| VPFM | https://swang3081.github.io/vpfm/ | https://vpfm.sinanw.com/ |
| EVM | https://swang3081.github.io/evm/ | https://evm.sinanw.com/ |

## 日常更新

只需要 Python 3.10+，无第三方构建依赖。无需 Carrd 或 Node.js。

```sh
python scripts/build.py
python scripts/check.py
python -m http.server 4173 --bind 127.0.0.1 --directory dist
```

打开 http://127.0.0.1:4173/ 预览。提交到 `main` 后，GitHub Actions 自动构建并发布。
Pull request 只构建、检查，不部署。

- `src/data/home.json`：主页介绍、Gallery 说明和论文数据。
- `src/data/{hamwave,ogpp,vpfm,evm}.json`：对应项目页的标题、作者、摘要、BibTeX。
- `src/pages/*.html`：页面结构、项目页按钮与视频地址。
- `src/components/publication.html`：主页论文共用的排版组件。
- `public/styles/*.css`：保留的原站 CSS。
- `public/scripts/*.js`：保留的原站响应式、Gallery 和动画运行代码。
- `public/assets/`、`public/<project>/assets/`：全部本地图片和背景。
- `migration/original/`：2026-12-13 的原始 HTML 快照，用于追溯和对比。
- `migration/assets.json`：33 个原站资源的来源、大小和 SHA-256。

`texts` 中的键对应原站元素 ID；字段值允许 HTML，以保留原来的链接、加粗和换行。
例如，主页 `text17` 是个人简介，`text02` 是姓名标题。
项目页 `text06` 是标题、`text05` 是作者、`text07` 是摘要、`text01` 是 BibTeX。

### 添加论文

在 `src/data/home.json` 的 `publications` 开头加入一条数据即可，`layout` 可以省略：

```json
{
  "title_html": "Paper title",
  "authors_html": "<strong>Sinan Wang</strong>, Other Author",
  "venue_html": "<em>Conference 2027</em>",
  "thumbnail": "assets/images/new-paper.jpg",
  "thumbnail_alt": "Paper teaser",
  "links": [
    { "label": "webpage", "url": "https://example.com/" },
    { "label": "paper", "url": "https://example.com/paper.pdf" }
  ]
}
```

图片放到 `public/assets/images/`。原有论文的 `layout` 保存旧元素 ID，用于精确保留旧样式；
新论文不需要手动分配这些 ID。新增内容后运行构建和检查，并在桌面/手机宽度预览。

### 给 Codex / Claude 的示例指令

> 帮我把这篇论文添加到主页 Selected Publications 最上方。修改 home.json，
> 保存 teaser，使用现有 publication 组件，保持样式不变。构建并检查桌面和手机端。

## 迁移范围与域名

这次只发布 GitHub Pages 默认域名，未修改 Squarespace DNS 或 Carrd 站点。
页面标题保持原样，canonical 仍指向现有自定义域名，避免预览副本竞争搜索收录。
站内项目链接指向新的 `/hamwave/` 等路径；分享缩略图也使用 GitHub Pages 本地资源。
Google Fonts 和 YouTube 继续使用原来的外部服务，页面图片、背景与运行代码不依赖 Carrd。

后续切换 `sinanw.com` 时，先在 GitHub Pages 配置并验证自定义域名，再修改 DNS。
**同一个 GitHub Pages 站点不能分别绑定这四个独立项目子域名。** 如果要让各子域名继续
独立访问，应为四个项目分别建立 Pages 仓库并配置各自的 CNAME；也可配置域名跳转到
主页仓库下的项目路径。当前阶段保留现有子域名服务。

这次修复了原站 Email 链接（由错误的 HTTPS 地址改为 `mailto:`）；可见文字和布局未改变。

## 验证迁移

```sh
python scripts/build.py
python scripts/check.py --fidelity
```

`--fidelity` 对照迁移快照验证五个页面的完整 body DOM（允许站内链接和 Email 修复）、
原始 CSS、原始 JavaScript、以及所有资源 SHA-256。以后有意更新内容后，此历史一致性
检查可以失败；日常 CI 使用不带 `--fidelity` 的资源和结构检查。

`scripts/import_carrd.py` 仅供迁移追溯，依赖 requests 和 beautifulsoup4，**日常不要运行**，
否则会覆盖已经编辑的内容。

Copyright © Sinan Wang. Existing content and media retain their original rights.
