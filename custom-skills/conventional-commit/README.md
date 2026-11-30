# conventional-commit

把工作区改动整理成一次规范的中文 Conventional Commits 提交，并在提交前跑完项目校验。

## 解决的问题

AI 或人手提交代码时的常见毛病：

- 提交信息写成「修改代码」「update」，看不出改了什么、为什么改。
- 一次提交里混进无关改动，回滚时只能整段回退。
- 校验没跑就提交，把 lint / 类型错误带进历史。
- `git add -A` 一把梭，把工作区里本来不想提交的改动也带上了。

这个 skill 固化成一条可重复的流程：读懂改动 → 判定类型 → 跑校验 → 精确暂存 → 规范提交 → 验证汇报。

## 使用

说「提交」「生成 git 提交信息」「提交并校验」就会触发，也可以显式调用：

```bash
/skill conventional-commit
```

## 流程

| 步骤 | 动作 | 关键点 |
| --- | --- | --- |
| 1. 核对改动 | `git status` + `git diff --cached`（无暂存则 `git diff`） | 区分已暂存 / 未暂存 / 未跟踪，逐文件读懂改动 |
| 2. 判定类型 | 选 `type` 与 `scope` | 一次提交聚焦一个主题，混入无关改动先提示拆分 |
| 3. 提交前校验 | `format` → `lint` → `type-check` | 按项目 `package.json` scripts 选择；error 必须修复 |
| 4. 精确暂存 | 逐个 `git add <路径>` | 禁止无脑 `git add -u` / `-A` |
| 5. 提交 | 中文 Conventional Commits | 主题行 ≤ 50 字，body 用 `- ` 逐条列改动 |
| 6. 验证汇报 | `git log --oneline` + `git status` | 汇报 hash、主题、文件数、增删行、校验结果、是否领先远端 |

注意：format / lint 会改写文件，校验后必须重新暂存，否则暂存区与工作区不一致。

## 类型速查

| type | 用在 |
| --- | --- |
| `feat` | 新功能 |
| `fix` | 修 bug / 对齐接口契约 |
| `refactor` | 重构，不改变外部行为 |
| `chore` | 配置、依赖、杂项 |
| `docs` | 文档 |
| `style` | 纯格式 |

`scope` 取改动模块，如 `api`、`ai-assistant`、`ui`。

## 提交信息示例

```
feat(ai-assistant): 新增会话中断与重试能力

- useAiChat 暴露 stop 方法，组件卸载时自动中断流式请求
- 消息气泡在失败态显示重试按钮，重试复用原 requestId
- 补充 chat 类型定义与错误码映射
```

多行 body 用多个 `-m`，git 会自动以空行分隔。

## 边界

- **不自动 `git push`**，除非明确要求。
- **不擅自 `amend` / `rebase`** 改写历史；确需拆分已提交内容时先说明风险并征得同意。
- 提交文件数多于预期时，用 `git show --stat <hash>` 核对，排查是否误纳。

## 安装

```bash
cp -R custom-skills/conventional-commit ~/.workbuddy/skills/
```

## 目录结构

```
conventional-commit/
├── SKILL.md    # 完整流程与判定规则（给 AI 执行）
└── README.md   # 本文件（给人看）
```

## 维护

源文件在仓库 `custom-skills/` 下，改动后同步到用户目录：

```bash
rsync -a --delete custom-skills/conventional-commit/ ~/.workbuddy/skills/conventional-commit/
```
