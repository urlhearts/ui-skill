# UI Skill 1.1.0

把一句话需求变成有依据、可构建、可验收的界面。它不是模板复刻器：运行时从蒸馏后的结构模式、设计原则、风格胶囊和 303 张模板视觉指纹中检索组合，再生成结构化设计契约、可运行的多页网站和浏览器验证证据。

## 安装

### 跨 Agent 安装（推荐）

```bash
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
```

安装到指定 Agent：

```bash
npx skills add urlhearts/ui-skill \
  --skill ui-skill \
  --agent codex claude-code cursor gemini-cli opencode \
  -g -y
```

### 离线压缩包安装

把压缩包解到 Codex 的技能目录：

```bash
unzip ui-skill-1.1.0.zip -d "$HOME/.codex/skills"
```

安装后的目录应为：

```text
$HOME/.codex/skills/ui-skill/
├── SKILL.md
├── knowledge/
├── references/
├── scripts/
└── tests/
```

也可以在支持 `$CODEX_HOME` 的环境中解到 `$CODEX_HOME/skills`。安装后新开一个任务，让 Codex 使用 `$ui-skill`。

## 依赖

- **Python 3.10+**：核心准备、检索、契约渲染和审计入口只使用标准库。
- **pytest**：仅在运行技能自测时需要。
- **Playwright**：浏览器审计需要 Python 版 Playwright，或可用的 Node 版 Playwright 回退。Playwright 和浏览器运行时不属于技能包，请按本机环境安装。
  - Python：`python3 -m pip install playwright && python3 -m playwright install firefox`
  - Node：在 `NODE_PATH` 或当前目录的 `node_modules` 中提供 `playwright`，并安装 Firefox 或 WebKit。

没有浏览器运行时时，仍可完成需求解析、候选方向、DesignSpec、`DESIGN.md` 和 `prompt.md`；但不能声称浏览器验证已完成。

## 三分钟冒烟测试

```bash
export SKILL_DIR="$HOME/.codex/skills/ui-skill"
python3 -m pytest "$SKILL_DIR/tests" -q
```

准备一个 brief。字段说明见 `references/brief-spec.md`：

```json
{
  "request": "Build a seafood restaurant site for local dinner guests with a menu and table booking, warm and editorial.",
  "language": "en",
  "subject": {"value": "Seafood restaurant", "status": "explicit", "evidence": "seafood restaurant"},
  "product_form": {"value": "Restaurant website", "status": "explicit", "evidence": "site"},
  "audience": {"value": "Local dinner guests", "status": "explicit", "evidence": "local dinner guests"},
  "primary_job": {"value": "Browse the menu and book a table", "status": "explicit", "evidence": "menu and table booking"},
  "core_objects": {"value": ["Menu", "Booking slot"], "status": "inferred", "evidence": "menu and booking"},
  "state_model": {"value": "Local booking confirmation", "status": "inferred", "evidence": "booking"},
  "constraints": {"value": ["warm", "editorial"], "status": "explicit", "evidence": "warm and editorial"},
  "tone": ["warm", "editorial"],
  "job_tags": ["book", "browse", "order"],
  "scenario_tags": ["restaurant", "local", "hospitality"],
  "content_shapes": ["menu", "booking", "story"],
  "avoid": ["dark", "generic hero cards"],
  "unknowns": [],
  "contradictions": [],
  "assumptions": ["No account system; a booking is confirmed locally for the demo."]
}
```

创建目录并保存为 `.ui-skill/brief.json` 后运行：

```bash
mkdir -p .ui-skill
```

```bash
python3 "$SKILL_DIR/scripts/prepare.py" \
  --brief .ui-skill/brief.json \
  --out-dir .ui-skill
```

`mode=build` 时继续合成 `.ui-skill/design-spec.json`，再运行：

```bash
python3 "$SKILL_DIR/scripts/render_artifacts.py" \
  --spec .ui-skill/design-spec.json
```

这会生成 `DESIGN.md`、`prompt.md` 和 `direction-selection.md`。`mode=candidates` 时只输出候选方向，不得硬套模板继续构建。

## 工作流

1. **解析需求**：把一句话拆成主体、产品形态、受众、主任务、内容对象、状态模型和约束；记录证据、推断、假设和未知项。
2. **置信度与检索**：低置信度输出 2–3 个方向候选；高/中置信度最多组合 3–5 张模式卡、2–3 张原则卡、1 个风格胶囊、1 个负向模式和每方向最多 3 张指纹。
3. **合成 DesignSpec**：确定 anchor pattern、信息架构、页面角色、空间构图、视觉系统、组件状态、交互、响应式和验收矩阵。
4. **生成契约**：渲染 `DESIGN.md` 与 `prompt.md`；缺字段或验收类别时拒绝生成。
5. **实现并自检**：按契约构建 6–8 个真实路由、每页至少 4 个实质 section 的网站，用浏览器审计和交互测试留下证据。
6. **人工视觉审阅**：自动检查不能替代截图审阅；未看截图时不得声称视觉验收通过。

## 默认约定

- **界面语言默认英文**。只有用户明确说“中文 / 中文版 / 用中文 / Chinese”才生成中文；只有明确说“中英双语 / bilingual”才生成双语。
- **标准网站默认 6–8 个真实页面**，每页承担不同职责，至少 4 个实质 section；只有用户明确要求精简版时才允许 4 页紧凑模式。
- **低置信度不硬套模板**：给出候选方向、取舍和待确认问题，而不是直接生成网页。
- **303 份模板知识保留在包内**，但以 303 张视觉指纹参与检索；模板正文、品牌、图片、代码和原始 prompt 不进入运行时，也不塞进上下文。
- 运行时不要搜索原始 `templates/` 目录；`provenance/` 只用于开发期来源追踪和覆盖审计。

## 知识包

| 文件 | 内容 |
| --- | --- |
| `knowledge/patterns.json` | 39 张结构模式卡 |
| `knowledge/principles.json` | 12 张设计原则卡 |
| `knowledge/styles.json` | 14 个风格胶囊 |
| `knowledge/negative-patterns.json` | 12 个负向模式 |
| `knowledge/template-fingerprints.json` | 303 张模板视觉指纹 |
| `provenance/` | 开发期来源映射，不参与生成 |

许可和来源说明见 `NOTICE.md`。指纹是独立撰写的空间与视觉抽象，不是模板正文的副本。

## 验证命令

先校验包内文件完整性：

```bash
cd "$SKILL_DIR" && shasum -a 256 -c SHA256SUMS
```

结构校验（需要 Codex 自带的 skill-creator 脚本）：

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  "$SKILL_DIR"
```

预期输出：`Skill is valid!`

完整自测：

```bash
python3 -m pytest "$SKILL_DIR/tests" -q
```

本版本预期：`119 passed`。

端到端准备冒烟测试：

```bash
python3 "$SKILL_DIR/scripts/prepare.py" \
  --brief .ui-skill/brief.json \
  --out-dir .ui-skill
```

预期生成 `.ui-skill/confidence.json` 和 `.ui-skill/directions.json`。低置信度 brief 还会生成 `.ui-skill/candidate-directions.md`。

## 包边界

包内不包含：`templates/` 原始模板、`DESIGN.md` 模板正文、模板 prompt、品牌资产、图片、字体、浏览器缓存、`node_modules`、`__pycache__`、`.pytest_cache` 或本机绝对路径。`tests/` 与 `provenance/` 随包分发，分别用于自测和开发期来源追踪。

版本记录见 `CHANGELOG.md`，包清单见 `PACKAGE_MANIFEST.json`。
