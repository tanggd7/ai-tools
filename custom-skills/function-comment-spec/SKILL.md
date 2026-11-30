---
name: function-comment-spec
description: 规范 AI 生成开发代码时函数定义的注释，强制每个新增或修改的函数至少写清「函数用途、入参描述、返回描述」。当用户要求写代码、生成代码、新增函数 / 方法 / 工具函数 / API 封装 / composable / hook、重构函数、补充或检查 JSDoc / Javadoc / docstring 时使用。覆盖 TypeScript、JavaScript、Vue3、React、Python、Java、C++。
agent_created: true
---

# 函数注释规范（用途 / 入参 / 返回）

## 何时使用

在以下场景中，产出任何**函数定义**之前先读本规范，写完后再自检：

- 用户要求生成、补全、重构开发代码（组件、页面、工具函数、接口封装、composable、hook、后端接口、脚本）。
- 用户要求「补注释」「加文档注释」「检查函数注释是否规范」。
- 修改已有函数实现时，原注释缺失或与新逻辑不一致。

## 三条硬性要求

每个新增或修改的函数定义，注释中**至少**包含以下三项，缺一不可：

| 要素 | 必须写清 | 反例 |
| --- | --- | --- |
| 函数用途 | 做什么 + 为什么需要它（业务语义、使用场景、关键约束） | `获取用户`（复述函数名，无信息量） |
| 入参描述 | 每个参数的名称、类型、含义、是否必填、默认值、取值范围或来源 | `@param id`（无类型、无含义） |
| 返回描述 | 返回类型、返回值含义；空值 / 异常 / 失败分支如何处理 | `@returns 结果`（无类型、无分支说明） |

在此基础上按需补充：副作用（写缓存、发请求、改 DOM）、异常（`@throws`）、异步语义（`@returns {Promise<T>}`）、示例（`@example`）、废弃标记（`@deprecated`）。

## 注释格式：按语言选择

| 语言 / 场景 | 格式 | 模板 |
| --- | --- | --- |
| TypeScript / JavaScript | JSDoc `/** */` | `references/jsdoc-templates.md` |
| Vue3 SFC / composable | JSDoc，`setup` 内函数同 TS | `references/jsdoc-templates.md` |
| React 组件 / 自定义 hook | JSDoc，Props 另用 `@property` 或注释 interface | `references/jsdoc-templates.md` |
| Python | Google 风格 docstring | `references/python-docstring.md` |
| Java | Javadoc `/** */` + `@param` / `@return` / `@throws` | `references/java-javadoc.md` |
| C / C++（含 VC6 老工程） | Doxygen `/** */` 或 `///` | `references/cpp-doxygen.md` |

TypeScript 签名已完整声明类型时，JSDoc 可省略 `{type}`，但**必须保留参数含义与返回语义**；纯 JavaScript 项目必须写 `{type}`。

## 写作规矩

- **用途写「为什么」，不只写「做什么」**：补充触发条件、业务规则、与其他模块的关系。例如「按登录态拉取用户资料，供首页头部与权限判断复用；不做缓存」。
- **参数名与签名完全一致**，包括解构参数写 `options.timeout`、可选参数写 `[options]`、带默认值写 `[timeout=5000]`。
- **类型要具体**，禁止用 `any` / `Object` 敷衍；泛型写 `T` 并说明约束。
- **返回值必须覆盖边界**：`null` / 空数组 / `undefined` / 抛错 / `code !== 0` 时的行为都要交代。
- **异步函数写 `Promise<T>`**，并说明 reject 的触发条件。
- **Java 的 `void` 方法与构造方法不写 `@return`**（javadoc 工具会告警），改为在正文说明「无返回值，仅…」；受检异常必须写 `@throws`。
- **有副作用必须标注**：请求、写库、写缓存、改全局状态、操作 DOM。
- **注释用中文，标识符与类型保持英文**；不写「TODO 待补充」充当注释。
- **注释与实现同步**：改逻辑、改参数、改返回值，同一次改动内更新注释，不留过期注释。
- 不写装饰性空话（「此函数用于处理数据」「本方法功能强大」）。

## 可豁免的情形

以下情况不强制三段式注释（但代码本身要可读）：

- 行内匿名回调与单行箭头表达式：`list.map((item) => item.id)`、`onClick={() => setOpen(false)}`。
- 测试用例内部的临时函数、mock 实现。
- 单行 getter / setter、Lombok 生成的访问器、`toString` / `equals` / `hashCode` 模板代码，允许只写一句摘要。
- 纯类型声明（`interface` / `type` / `enum`），字段多时用行内注释说明含义即可。
- 第三方生成代码、`node_modules`、构建产物。

导出函数、公共工具、组件对外方法、hook / composable、类方法与后端接口处理函数**一律不豁免**。

## 标准示例

```ts
/**
 * 按登录态拉取用户档案，供首页头部与权限判断共用；结果不落缓存，每次调用都会请求。
 *
 * @param userId 用户唯一标识，取自登录态，不可为空
 * @param options.signal 可选，用于组件卸载时中断请求
 * @param options.timeout 可选，超时毫秒数，默认 5000
 * @returns 用户档案；用户不存在时返回 null，网络异常时抛出 BizError
 * @throws {BizError} 接口返回非 2xx，或响应体 code !== 0
 */
export async function fetchUserProfile(
  userId: string,
  options: { signal?: AbortSignal; timeout?: number } = {}
): Promise<UserProfile | null> {
  // ...
}
```

Python 与 C++ 的等价写法见 `references/` 下对应模板。

## 交付前自检

逐条核对本次改动涉及的每个函数定义：

1. 有注释块，且不是被注释掉的旧代码。
2. 用途能让人不看实现就判断「什么时候该调用它」。
3. 参数数量、名称、可选性、默认值与签名一一对应，无遗漏。
4. 返回类型正确，空值 / 异常 / 失败分支有交代。
5. 异步函数标明 `Promise` 及 reject 条件。
6. 注释描述与当前实现一致，没有残留旧逻辑。

需要机械扫描时可运行（启发式，仅作提示，不替代人工复核）：

```bash
python3 scripts/check_function_comments.py <文件或目录> [...]
```

输出 `文件:行号 函数名` 列表，表示该函数定义前未找到文档注释。默认跳过单行函数与明显豁免项；`--strict` 连单行函数一起报告。
