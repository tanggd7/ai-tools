# function-comment-spec

让 AI 写代码时，每个函数定义都带上「函数用途、入参描述、返回描述」三段注释。

## 解决的问题

AI 生成的代码经常是这样的：

```ts
/** 获取用户 */
function getUser(id) {}
```

函数名已经说明了「获取用户」，注释等于没写：不知道 `id` 从哪来、能不能为空、查不到时返回 `null` 还是抛错。这个 skill 把函数注释从「可有可无的礼貌」变成可检查的交付项。

装上之后，同样的函数会写成：

```ts
/**
 * 按 ID 读取用户基础信息，用于列表页二次校验；不存在的 ID 返回 null 而非抛错。
 *
 * @param id 用户唯一标识，来自列表项 data-id
 * @returns 用户基础信息；未找到时返回 null
 */
function getUser(id: string): User | null {}
```

## 三条硬性要求

每个**新增或修改**的函数定义，注释至少包含：

| 要素 | 判定标准 |
| --- | --- |
| 函数用途 | 做什么 + 为什么需要它 + 关键约束，不能只是复述函数名 |
| 入参描述 | 每个参数的含义、类型、是否必填、默认值、取值范围或来源 |
| 返回描述 | 返回类型与语义，以及 null / 空值 / 异常 / 失败分支的行为 |

在此之上按需补充副作用、`@throws`、`Promise` reject 条件、`@example`、`@deprecated`。

## 覆盖范围

| 语言 / 场景 | 注释格式 | 模板 |
| --- | --- | --- |
| TypeScript / JavaScript | JSDoc | `references/jsdoc-templates.md` |
| Vue3 SFC / composable | JSDoc | `references/jsdoc-templates.md` |
| React 组件 / 自定义 hook | JSDoc | `references/jsdoc-templates.md` |
| Python | Google 风格 docstring | `references/python-docstring.md` |
| Java | Javadoc | `references/java-javadoc.md` |
| C / C++（含 VC6 老工程） | Doxygen | `references/cpp-doxygen.md` |

Java 的 `void` 方法与构造方法不写 `@return`（javadoc 工具会告警），改为正文说明；受检异常必须写 `@throws`。

## 豁免

行内匿名回调、单表达式箭头函数、测试 mock、单行 getter/setter 与 `toString` 等模板代码、纯类型声明、第三方生成代码不强制三段式。

但**导出函数、公共工具、composable、hook、类方法、后端接口处理函数一律不豁免**。

## 安装

```bash
cp -R custom-skills/function-comment-spec ~/.workbuddy/skills/
```

需要整个团队共享时，放到项目的 `.workbuddy/skills/` 下。

## 使用

正常提需求即可，skill 会按描述自动触发：

- 「写一个查询用户档案的接口封装」
- 「给这几个函数补注释」
- 「检查一下函数注释是否规范」

也可以显式调用：

```bash
/skill function-comment-spec
```

## 自检脚本

```bash
python3 scripts/check_function_comments.py src
python3 scripts/check_function_comments.py src --strict   # 连单行函数一起报
python3 scripts/check_function_comments.py --staged       # 只查 git 暂存区
```

输出格式为 `文件:行号 函数名`，表示该函数定义前未找到文档注释；有检出时退出码为 1，可直接接入 CI 或 pre-commit：

```yaml
# .github/workflows/comment-check.yml 片段
- name: Check function comments
  run: python3 custom-skills/function-comment-spec/scripts/check_function_comments.py src
```

实现方式：Python 走 `ast`，TS/JS/Vue 与 Java 走正则启发式。它只判断「有没有注释块」，注释质量仍需按 SKILL.md 的规矩人工复核，不要把它当作质量门禁的唯一依据。

## 目录结构

```
function-comment-spec/
├── SKILL.md                          # 主规范：硬性要求、写作规矩、豁免、自检清单
├── README.md                         # 本文件
├── references/
│   ├── jsdoc-templates.md            # TS/JS、Vue3、React、类方法与反例
│   ├── python-docstring.md           # Google 风格 + reST 变体
│   ├── java-javadoc.md               # Javadoc：void、构造方法、接口契约、Spring
│   └── cpp-doxygen.md                # Doxygen + VC6 老工程行注释
└── scripts/
    └── check_function_comments.py    # 启发式扫描（--strict / --staged）
```

## 维护

仓库内 `custom-skills/` 是源，`~/.workbuddy/skills/` 是副本。改完源文件后同步一次：

```bash
rsync -a --delete custom-skills/function-comment-spec/ ~/.workbuddy/skills/function-comment-spec/
```
