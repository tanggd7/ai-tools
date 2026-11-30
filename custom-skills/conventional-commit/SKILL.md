---
name: conventional-commit
description: 生成并提交符合 Conventional Commits 规范的中文 git 提交。当用户说「生成 git 提交信息」「提交」「git 提交」「提交并校验」时使用。流程：核对 git status/diff → 判定提交类型与作用域 → 跑项目校验（format/lint/type-check）→ 精确暂存 → 中文 Conventional Commits 提交 → 验证汇报。适用于任何使用 Conventional Commits 的前端 / Node 项目。
agent_created: true
---

# Conventional Commit（中文提交 + 提交前校验）

## 何时使用
用户要求「生成 git 提交信息」「提交」「git 提交」「提交并校验」等，需要把工作区改动整理成一次规范提交。

## 流程

### 1. 核对改动
- `git status`：区分「已暂存 / 未暂存 / 未跟踪」三类，注意是否有既有未暂存改动混入。
- `git diff --cached`（无暂存则 `git diff`）：逐文件读懂改动，理解改动性质，不要只看文件名就下结论。

### 2. 判定类型与作用域（Conventional Commits）
- `feat` 新功能；`fix` 修 bug / 对齐接口契约；`refactor` 重构不改外部行为；`chore` 杂项（配置、依赖）；`docs` 文档；`style` 纯格式。
- `scope` 取改动模块，如 `api`、`ai-assistant`、`ui`。
- **一次提交聚焦一个主题**。若发现混入无关改动，先提示用户是否需要拆分，不要默认打包。

### 3. 提交前校验（必做）
- 按项目 `package.json` 的 scripts 选择校验命令，典型三道：
  - `npm run format`（Prettier 写入）
  - `npm run lint`（ESLint，通常带 `--fix`）
  - `npm run type-check`（`vue-tsc --noEmit` / `tsc --noEmit`）
- 有 **error 必须修复后再提交**；warning 可保留但要向用户说明（如既有的 `vue/no-v-html`）。
- 注意：format/lint 会**改写文件**，校验后必须重新暂存，否则暂存区与工作区不一致。

### 4. 精确暂存
- 优先只 `git add <本次相关文件路径>`，逐条列出。
- 避免无脑 `git add -u` / `git add -A`——它会把工作区中无关的既有改动一并纳入（历史教训：`SidebarPanel.vue` 的分页参数改动曾被误纳）。

### 5. 提交
- 中文 Conventional Commits：
  - 主题行：`<type>(<scope>): <祈使、简短的中文描述>`（尽量 ≤ 50 字）。
  - 空行后为多行 body，逐条用 `- ` 列出关键改动。
- 多段 body 用多个 `-m`（每个 `-m` 之间 git 会自动空行分隔）。

### 6. 验证并汇报
- `git log --oneline -N` + `git status` 确认提交结果与工作树是否干净。
- 汇报要点：**commit hash、主题、文件数、增删行、校验结果、是否领先远端、遗留 TODO**。
- 若 commit 的文件数多于预期暂存数，用 `git show --stat <hash>` 核对，排查是否误纳。

## 边界
- **不要擅自 `git push`**，除非用户明确要求。
- **不要擅自 `amend` / `rebase` 改写历史**，除非用户明确要求；如确需拆分已提交内容，先说明风险并征得同意。
- Node 版本以项目 `engines` 为准；本机常用 WorkBuddy 托管 Node（如 22）。
