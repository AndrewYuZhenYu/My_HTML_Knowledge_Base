# 知栈｜个人知识库

> 将课程笔记和实用手册导入本地网页；源文件保存在 `sources/`，阅读页由构建器生成。

## 当前收录

- 大学物理：第 12 章气体动理论、第 13 章热力学基础、第 14 章振动、第 15 章波动、第 17 章波动光学。
- 离散数学：命题逻辑第 1–5 讲、推理综合复习、一阶逻辑及集合专题。
- 数据结构：第 2–7、9 章。
- 面向对象 C++：第 5–11 讲。
- 社会科学与认知拓展：世界法学、政治学、经济学、金融学、股票投资、会计学、管理学、心理学，共 8 篇完整体系笔记。
- 微积分、线性代数、概率论：各有一篇完整知识体系总笔记，作为独立课程。
- 计算机命令与快捷键手册：Git、Windows CMD、macOS 终端与快捷键、iPadOS、Microsoft 365、命名规范和 Linux 系统管理，共 8 篇。
- 编程知识：C++ STL 上机考试速查大全，从 TeX 转换为 Markdown，保留公式的 LaTeX 表达及代码块。

编程知识栏目可通过 `python tools/import_programming_tex.py` 从 `sources/programming/_original/cpp-stl-reference.tex` 重新生成 Markdown；转换清单见 `docs/programming-import-report.json`。

2026-12-04 追加 Linux 命令与系统管理手册，原始 Markdown 完整复制到 `sources/computer-handbook/`；生成页将章节索引的 Obsidian 页内链接转换为可点击锚点。

2026-12-04 收录用户指定的九份 ZIP：微积分、线性代数、概率论，数据结构第 10 章，离散数学关系专题三篇，大学物理光的偏振，以及计算机命令与快捷键手册。导入记录见 `docs/requested-import-report.json`。部分概念图在阅读页用原生 HTML/SVG 表达，原图仍留在 `sources/`。

2026-11-25 社会科学批次导入 8 份 ZIP、682 个正文图位。原始素材为 680 张 SVG 和 2 张 JPG；网站将矢量图按原始几何和文字重新绘制为统一风格的 SVG，43 个知识点另有直接嵌入的参数交互或步骤交互。原素材仍保留在 `sources/` 供核对，2 张交易软件截图的原件也保留在源目录。详见 [社会科学导入与绘图记录](docs/社会科学_认知拓展_导入与重绘记录.md)。

2026-12-01 新增 C++ 第 9–11 讲和大学物理第 17 章，共 234 个正文图位。导入时优先使用已有 SVG；11 幅关键流程图与函数图在阅读页改为网页原生 HTML/SVG，正文加入阅读路线。原素材及摘要见 `docs/new-chapters-import-report.json`。

股票投资与证券交易章节已进一步改为网页原生图形：88 张内联 SVG、3 个行情面板、2 张 HTML 数据表，另有 6 个原位交互图。两张手机截图只保留在源素材中，阅读页展示可复制的截图数据面板。详见 [股票投资网页原生化试点](docs/股票投资_网页原生化试点.md)。

2026-11-24 批次从 28 个 ZIP 中遴选 21 篇导入并保留 1321 个被正文引用的原始图片文件；四份物理 ZIP 与现有章节正文一致，无需再次导入。详见 [ZIP 更新记录](docs/ZIP_知识库更新记录_2026-11-24.md)及 `docs/archive-import-report.json`。

每篇笔记都有双侧思维导图，节点可直接跳转到正文；导图根据当前 Markdown 标题层级生成。大学物理第 12～15 章分别含 40、28、42、35 张 ZIP 原配图，并保留第 12～14 章已有的 10 个参数交互图与麦克斯韦速率分布实验室。新版数据结构、离散数学和 C++ 讲义以所选 ZIP 的专题插图为主；原有数据结构算法步骤组件和命题逻辑交互真值表仍可使用。

直接打开根目录的 `index.html`，即可从首页进入所有课程页面。新版第 14 章的图片已随 ZIP 导入；详情见 `docs/conversion-report.json`。

## 直接体验（不需要安装依赖）

1. 解压完整 ZIP，保持目录结构。
2. 用 Safari、Chrome 或 Edge 双击根目录 `index.html`。
3. 点击首页任一课程方框，进入该课程总览，再选择具体笔记；在大学物理中可打开**第12章 气体动理论**检查正文、公式和彩色 Callout。
4. 在任意讲义中点击**本章思维导图**：知识节点可点击跳转到对应原文；点击主分支标题折叠。
5. 顶部两个侧栏按钮可收起或展开课程导航与本页目录；`Aa` 可调整字号、行距、阅读宽度，也可切换深色模式。全屏按钮会请求浏览器全屏；当前窗口不支持时切换为专注阅读布局。
6. 大学物理讲义中可拖动滑块观察等温线、自由程、绝热线、卡诺效率、振动与共振等曲线；数据结构讲义可逐步查看插入、循环队列、BF 匹配和稀疏矩阵转置；离散数学讲义可切换赋值并定位真值表行。
7. 代码块使用离线语法配色和较大的等宽字体；点击顶部「复制代码」可保留原始缩进与换行。

不需要安装 Mermaid、Markmap，也不需要联网加载公式字体库。导图即使 JavaScript 不运行，也能显示全部节点与链接；交互图会保留对应静态 SVG。

## 首次准备构建环境

macOS 终端，在解压目录下执行：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install
python tools/build.py --check
```

Windows PowerShell（已经安装 Python / Node.js）：

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
npm install
python tools/build.py --check
```

> 若 PowerShell 拒绝激活脚本，可使用 `.venv\Scripts\python.exe -m pip install -r requirements.txt` 和 `.venv\Scripts\python.exe tools\build.py --check`，无需更改全局执行策略。

## 后续如何批量导入

将原始 Markdown 放在对应课程文件夹：

```text
sources/physics/13 热力学基础｜知识体系重构版.md
sources/physics/14 振动 扩充版.md
sources/physics/15 波动.md
sources/discrete-math/01 命题逻辑.md
sources/data-structures/02 线性表.md
```

接着在项目根目录运行：

```bash
python tools/build.py --check
```

构建器会自动生成独立 HTML、分级课程导航、搜索索引、公式 SVG、Callout 语义色样式，并输出迁移报告到 `docs/conversion-report.json`。后续可重复执行；不会修改 `sources/` 原文，但会**覆盖自动生成的 HTML**。

若需重新导入第 12～15 章的四个权威 ZIP，运行 `python tools/import_physics_zips.py "ZIP 所在文件夹"`，再重新构建。其他课程的已遴选 ZIP 使用 `python tools/import_archive_zips.py "ZIP 存档根目录"`。后者会先核验全部 21 份 ZIP，再把正文和所引用的图片写入 `sources/`，不导入附属代码、重复 PNG/SVG 副本或说明文件。选目清单位于 `tools/import_archive_zips.py`，新增课程或改选版本时先审查该清单和 `config/courses.json`。

社会科学 8 份 ZIP 使用 `python tools/import_social_zips.py "ZIP 存档根目录"`；随后运行 `python tools/build.py --check`。导入器优先选择 SVG，并把旧 Obsidian HTML 演示链接指向页面内的重绘组件。原始 ZIP 素材保留在 `sources/social-sciences/_assets/`，发布图由构建器输出到 `assets/social-redrawn/`。

2026-12-01 的四份新资料可运行 `python tools/import_new_chapters.py` 重新导入；该脚本读取用户本机存档路径，校验 ZIP，转换图片引用并添加阅读路线。随后运行构建器；`tools/archive_native.py` 定义替换原图的 11 幅网页图示。

2026-12-04 的九份资料可运行 `python tools/import_requested_zips.py "ZIP 存档根目录"` 重新导入，再运行构建器。手册中的七篇 Markdown 会分别生成讲义页面。

需要增加一个课程文件夹时，先在 `config/courses.json` 中添加该课程的 `id`、`name` 和 `order`。

## Netlify 手动部署

不要把整个开发项目文件夹拖到 Netlify：其中的 `node_modules/`、`.build-deps/`、构建脚本和配置文件都不是网站发布内容。完成本地构建后运行：

```bash
python tools/prepare_netlify.py
```

这会生成 `netlify-upload/`，其中 `index.html` 位于根目录，课程页面及所需的样式、脚本、原始 Markdown 链接和预览页面都已包含。把 **`netlify-upload` 文件夹**拖到 [Netlify Drop](https://app.netlify.com/drop)。每次更新笔记后，先运行 `python tools/build.py --check`，再运行准备脚本并重新上传。准备脚本会检查发布目录内的本地链接。

## GitHub Pages 发布前检查

页面、图片、CSS 和脚本使用相对于当前 HTML 页面的路径；不要在站内资源前写 `/assets/`、`file://`、本机绝对路径或 `localhost`。这样既能直接打开本地 `index.html`，也适用于 GitHub Pages 的 `/My_HTML_Knowledge_Base/` 项目路径。构建器用源文件在仓库内的相对路径为导入图片命名，换电脑重建不会改变图片 URL。根目录的 `.nojekyll` 让原始 Markdown 附件所在的 `_assets` 目录也能作为静态文件发布；它不改变 Pages 的发布来源。

每次增加或修改笔记后，在项目根目录执行：

```bash
python tools/build.py --check
python tests/smoke.py
python tests/code_blocks.py
python tests/test_site_integrity.py
python tools/check_site_integrity.py --require-tracked
git status -sb
```

`--check` 会运行资源与页面链接完整性检查；独立检查器还扫描 `srcset`、CSS `url(...)`、SVG 外部引用与搜索索引，报告来源页面、引用地址和错误类型。`--require-tracked` 要求所有生成页面和所引用的静态文件都已加入 Git 索引。新增图片和 HTML 必须与源码及生成的搜索索引一起提交，否则本地正常而 Pages 会 404。若需要对比当前工作区与最近一次获取的远程树，可运行 `python tools/check_site_integrity.py --git-ref origin/main`；该结果取决于本机的 `origin/main` 是否已刷新。

`.github/workflows/validate-site.yml` 只验证构建、测试、链接和生成产物是否随提交同步，**不部署网站，也不更改 Pages 发布方式**。

## 技术结构

- `sources/`：Markdown 权威源文件。
- `subjects/`：生成的完整 HTML 课程笔记。
- `assets/style.css`：统一版式和多色 Callout 主题。
- `assets/app.js`：字号、行距、搜索、主题、页内目录。
- `assets/mindmap.js`：导图增强；内容主体不依赖此脚本。
- `assets/lab.js`：实时函数图绘制。
- `assets/physics-widgets.js`：大学物理第 12～14 章正文的 10 幅可调参数曲线。
- `assets/learning-widgets.js`：数据结构的算法步骤演示和离散数学的赋值交互真值表。
- `assets/trace-widgets.js`：将算法状态序列变为逐步操作图。
- `assets/concept-interactions.js`：概率分布、复杂度、前缀函数、地址映射与真值格的参数交互。
- `assets/code-copy.js`：代码块复制按钮，兼容本地文件浏览时的复制回退。
- `tools/code_blocks.py`：构建时为 C++、Shell 代码生成离线语法配色和工具栏。
- `tools/visual_catalog.py`：逐章审核过的专题图解配置；构建时校验标题匹配和每篇至少 15 幅。
- `tools/upgrade_diagrams.py`：以定量函数图与结构图替换早期文字框图。
- `tools/build.py`：Python 批量构建。
- `tools/import_archive_zips.py`：经遴选的 Obsidian ZIP 批量导入、图片引用转换与安全校验。
- `tools/import_new_chapters.py`、`tools/archive_native.py`：新四章导入与网页原生图示。
- `tools/import_social_zips.py`、`tools/redraw_social_vectors.py`、`tools/social_widgets.py`：社会科学 ZIP 导入、矢量重建和独立交互图配置。
- `assets/social-widgets.js`：社会科学交互图的本地绘制和参数计算。
- `tools/archive_visuals.py`：原 ZIP 配图较少的一阶逻辑章节的真值表、关系矩阵与推理规则图。
- `tools/prepare_netlify.py`：生成并检查轻量的手动上传目录。
- `tools/check_site_integrity.py`：递归检查生成页面、静态资源和可选 Git 发布树。
- `tools/render_math.js`：MathJax 构建阶段转换 LaTeX 为 SVG。
- `config/courses.json`：课程导航配置。

**依赖**：Python 3.11+、Mistune、BeautifulSoup4、Node.js（LTS）、MathJax 3。只是重建页面时需要这些依赖，阅读 HTML 无需依赖构建环境。

## 当前边界

- 支持常见 Markdown 标题、正文、列表、表格、代码、`$...$` 和 `$$...$$`、标准 Obsidian Callout，以及普通相对图片/附件链接。
- 不保证支持 Obsidian 所有插件私有语法，尤其是 `[[双链]]` 和 `![[附件]]`；建议批量迁移前检查。
- 第 12 章保留麦克斯韦交互函数图；各章导图均依据 Markdown 标题层级生成。ZIP 原配图与网页原生静态图并用，参数交互图仍由 `tools/physics_widgets.py` 配置。其他课程的补充图解仍由 `tools/visuals.py` 等文件配置。
- 直接双击 HTML 可以阅读和使用当前内置搜索。完整跨站部署或更复杂的浏览器接口可能需要本地 HTTP 服务。

完整设计与限制见包外的《HTML知识库_V3_整体规范与技术说明.md》。
