# custom-skills

存放自定义 WorkBuddy 技能的仓库目录。每个子目录是一个独立 skill，可单独安装到 `~/.workbuddy/skills/` 或项目的 `.workbuddy/skills/`。

## 技能清单

| 技能 | 一句话说明 | 触发场景 | 资源 |
| --- | --- | --- | --- |
| [conventional-commit](./conventional-commit/) | 把改动整理成规范的中文 Conventional Commits 提交，提交前跑完 format / lint / type-check | 「提交」「生成 git 提交信息」「提交并校验」 | SKILL.md |
| [function-comment-spec](./function-comment-spec/) | 强制每个新增或修改的函数写清「用途 / 入参 / 返回」三段注释 | 「写代码」「新增函数」「补注释」「检查注释规范」 | SKILL.md + 4 份语言模板 + 自检脚本 |

## 目录约定

每个 skill 保持同样的结构，便于查找和批量维护：

```
<skill-name>/
├── SKILL.md        # 必需：给 AI 执行的规范与流程（含 name / description / agent_created）
├── README.md       # 必需：给人看的说明（解决什么问题、怎么装、怎么用）
├── references/     # 可选：按需加载的详细资料，避免撑爆 SKILL.md
├── scripts/        # 可选：确定性执行的脚本
└── assets/         # 可选：产出物模板、图片等不加载进上下文的资源
```

分工原则：`SKILL.md` 只留触发条件、硬性规则和流程，细节放 `references/`；`README.md` 面向人，不复述规则细节，讲清价值和用法即可。

## 安装

安装全部：

```bash
for d in custom-skills/*/; do
  name=$(basename "$d")
  [ -f "$d/SKILL.md" ] && rsync -a --delete "$d" ~/.workbuddy/skills/"$name"/
done
```

注意目标目录必须带上 skill 名。若写成 `rsync "$d" ~/.workbuddy/skills/`，内容会被铺平到 skills 根目录，`--delete` 还会误删其他技能。

只装一个：

```bash
rsync -a --delete custom-skills/function-comment-spec/ ~/.workbuddy/skills/function-comment-spec/
```

需要团队共享时，把目标路径换成项目内的 `.workbuddy/skills/`。

安装后在工作区里用 `/skill <name>` 调用，或直接提需求让 skill 按 description 自动触发。

## 新增 skill

1. 用 `skill-creator` 的 `init_skill.py` 生成骨架，或复制现有 skill 的目录结构。
2. 写 `SKILL.md`：`description` 要写清**什么时候用**（列出触发词），正文用祈使句，别写第二人称教程。
3. 写 `README.md`：解决的问题、安装、使用、目录结构。
4. 跑校验：`package_skill.py <skill-dir>`，确认 `Skill is valid!`。
5. 同步到 `~/.workbuddy/skills/`，并在上面的清单表格里补一行。

## 维护

- 仓库内 `custom-skills/` 是**唯一源**，`~/.workbuddy/skills/` 只是部署副本；改完必须重新同步，否则本地仍跑旧版本。
- 同步用 `rsync -a --delete`，会删掉目标目录中源里已不存在的文件，避免残留旧模板。
- 修改已安装的市场技能时，记得在对应 meta 文件里标记 `userModified`，防止市场更新覆盖本地改动。
