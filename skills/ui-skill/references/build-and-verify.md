# 构建与验收

本文件只处理实现后的可运行性和证据采集。设计结构、视觉方向和状态模型分别见 `design-spec.md` 与 `prompt-contract.md`。

## 1. 先让页面可真实运行

默认交付无依赖的静态站点：

```text
site/
├── index.html
├── styles.css
├── app.js
├── menu/
│   └── index.html
├── item/
│   └── index.html
├── visit/
│   └── index.html
├── book/
│   └── index.html
├── method/
│   └── index.html
└── journal/
    └── index.html
```

标准构建包含 6–8 个真实路由；只有用户明确要求精简版时才可用 4 页，并在 DesignSpec 中记录 `site_map.scale: "compact"` 与 `compact_evidence`。

路由数量与 `pages` 完全一致；每个路由都必须能直接打开和刷新。共享 CSS/JS 可以复用，页面内容不能互相复制。

本地服务：

```bash
python3 -m http.server 4173 --directory site
```

然后打开 `http://127.0.0.1:4173/`。不要用双击 `index.html` 的结果代替 HTTP 运行检查，因为相对资源、模块脚本和浏览器权限在 `file://` 下的行为不同。

如果用户明确要求框架或项目已有构建链：

1. 使用项目已有的包管理器和锁文件；
2. 实际执行构建，记录成功命令；
3. 确认构建产物中有可服务的入口；
4. 审计时把 `--site` 指向真实产物目录，例如 `site/dist`，不要指向源码目录并假装构建成功。

构建命令和产物路径必须在 `prompt.md` 与最终回复中保持事实一致。未执行的构建不能写成“构建通过”。

## 2. 先做交互与状态人工核验

在运行页面上逐项操作，不要只看首屏截图：

- 主任务从起点到完成是否连续，是否出现通用营销页替代真实对象；
- 所有适用状态是否可见：默认、悬停、焦点、按下、禁用、加载、空、错误、成功；
- 键盘 `Tab`、`Shift+Tab`、`Enter`、`Space`、`Escape` 是否覆盖主要操作；
- 焦点是否会移动到错误摘要、确认区或新出现的内容，且不会困在不可退出层；
- 无后端时，提交、预约、支付或“实时”状态是否明确标为本地/演示，不得伪造服务器成功；
- 390px 宽度下核心任务是否完整，移动端是否重新编排信息而不是缩小桌面稿；
- 开启“减少动态效果”后，内容和操作是否仍然完整；
- 状态是否不只依赖颜色，图表、倒计时和进度是否提供文本或数值等价信息。

人工核验结果要记录为 `pass`、`fail` 或 `pending`，并附操作说明。未操作过的项目保持 `pending`，不能因为页面“看起来正常”而自动写成通过。

## 3. 运行浏览器审计

在项目根目录执行：

```bash
python3 "$SKILL_DIR/scripts/audit_site.py" \
  --site site \
  --spec .ui-skill/design-spec.json \
  --out verification/report.json \
  --screenshots verification/screenshots
```

如果构建产物在 `site/dist`，将 `--site site` 改为 `--site site/dist`。

审计脚本会：

- 在本机启动临时 HTTP 服务；
- 默认英文；检查中文或双语界面是否得到用户原话或 `language_evidence` 的明确授权，也检查英文界面是否违背了明确的中文请求；
- 以 `1440×900` 和 `390×844` 两个视口逐页加载 `pages` 中的全部路由；
- 检查每页是否有 `main`、至少 4 个实质 section、足够正文深度；
- 检查每页主导航是否存在且覆盖全部路由；
- 探测所有约定路由和页面内发现的本地链接，报告断链；
- 检查横向溢出、交互控件可访问名称、键盘焦点和 `prefers-reduced-motion`；
- 收集控制台错误、页面异常和失败请求；
- 为每个路由生成桌面与移动截图，并把 DesignSpec 中的验收项映射为 `pass`、`fail` 或 `manual`。

优先使用 Python Playwright；若本机 Python 绑定不可用，脚本会尝试使用 Node Playwright。报告中的 `engine` 只说明执行引擎，不代表视觉质量。

## 4. 自动验证通过条件

只有以下条件同时成立，才能说“自动验证通过”：

1. 审计命令退出码为 `0`；
2. `verification/report.json` 中 `summary.failed == 0`；
3. `verification/report.json` 中 `checks.runtime_clean == true`；
4. `verification/report.json` 中 `checks.language_intent == true`；
5. `verification/screenshots/desktop.png` 与 `verification/screenshots/mobile.png` 都存在；
6. `checks.page_coverage`、`checks.page_content_depth`、`checks.shared_navigation`、`checks.no_broken_links` 全部为 `true`；
7. 每个路由都有对应的 `{route}-desktop.png` 与 `{route}-mobile.png`；
8. 验收矩阵中与自动检查对应的项没有失败；`manual` 项仍未自动转成通过。

任何 `console` error、页面异常、失败资源、横向溢出、不可访问名称、键盘焦点失败或未处理的 reduced-motion 状态都必须先修复并重跑审计。不要删除验收项、改成 `manual` 或降低阈值来换取通过。

## 5. 实际查看截图

自动审计只能证明可测的技术条件，不能证明设计成立。必须打开并实际查看：

```text
verification/screenshots/desktop.png
verification/screenshots/mobile.png
verification/screenshots/home-desktop.png
verification/screenshots/menu-desktop.png
verification/screenshots/item-desktop.png
verification/screenshots/visit-desktop.png
verification/screenshots/book-desktop.png
verification/screenshots/method-desktop.png
verification/screenshots/journal-desktop.png
# 标准构建的 6–8 个路由都有对应的 -mobile.png
```

至少检查：

- 首页之外的路由是否是真实独立页面，而不是同一个首页换标题；
- 目录页、详情页、任务页和解释页是否各自承担不同职责；
- 每页是否有足够内容，不能只有 hero、一句说明和页脚；
- 共享导航是否在每页都可用，深链刷新是否仍然成立；
- 首屏是否直接出现核心对象、任务或内容入口；
- 首屏是否有可辨认的 `silhouette`，而不是通用 header + hero + 等宽卡片；
- `anchor_object` 是否真实出现并与主任务发生关系，而不只是背景装饰；
- 至少一个真实内容对象是否跨栏、越界、裁切或叠压，并承载信息；
- 主任务是否仍由等宽卡片网格、普通表格或矩形 sidebar 承载；如果是，构图验收不通过；
- 信息层级、主阅读轴和下一步是否清楚；
- 是否出现文字重叠、裁切、空白塌陷、意外横向滚动或不可读的小字；
- 两个视口的布局是否体现了不同的信息优先级，而非同一版缩放；
- 视觉方向是否与 brief 和选定方向一致；
- 是否有模板复刻、通用 SaaS 首屏、等权卡片墙或装饰性数据；
- 是否只靠换色、圆角、阴影或渐变伪装非方正，而 DOM 仍是矩形卡片；
- 演示数据、禁用状态和成功/错误反馈是否诚实、可区分。

把视觉审阅结果写进验收报告或最终回复。`auto_check: visual_review` 永远是 `manual`；截图存在不等于视觉通过。无法查看截图时，明确写“视觉审阅待人工完成”，不要声称已完成。

## 6. 失败处理

- 先修实现或 DesignSpec，再重跑同一套检查；
- 不修改历史报告来掩盖失败；
- 若浏览器不可用，保留失败原因并停止“已验证”的表述；
- 若某条验收无法自动检查，补充人工证据或明确待办；
- 最终回复只引用实际执行过的命令、报告路径和已查看的截图。
