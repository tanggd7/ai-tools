# JSDoc 模板（TS / JS / Vue / React）

## 1. 基础函数（TS）

```ts
/**
 * 用途：一句话说明做什么 + 为什么需要它 + 关键约束。
 *
 * @param id 参数含义，必填，取值范围 / 来源
 * @param options 可选配置对象，不传时使用默认值
 * @param options.timeout 超时毫秒数，默认 5000
 * @returns 返回值的类型与含义；空值或失败分支的行为
 * @throws {BizError} 在什么条件下抛出
 */
```

- 签名已声明类型时可省略 `{type}`；纯 JS 项目必须写 `@param {string} id`。
- 可选参数：JSDoc 写法 `@param {number} [timeout=5000]`；TS 中若签名已是 `timeout?: number`，可在描述里说明默认值。
- 解构参数用点号路径 `@param options.signal`，让调用方知道字段名。

## 2. 带副作用与异步

```ts
/**
 * 提交问诊单并写入本地草稿，成功后清空草稿；重复提交会被后端以 409 拒绝。
 *
 * @param draft 待提交的问诊单草稿，字段校验由后端完成
 * @returns 服务端生成的问诊单号；失败时 reject
 * @throws {BizError} 网络异常、401 未登录、409 重复提交
 * @sideeffect 写入 localStorage `consult-draft`
 */
export async function submitConsult(draft: ConsultDraft): Promise<string> {}
```

`@sideeffect` 不是 JSDoc 官方标签，但可读性好；若工具链报未知标签，改写为正文说明「副作用：…」。

## 3. 返回对象的形状

```ts
/**
 * 解析接口返回的统一包裹结构。
 *
 * @param raw 后端原始响应体，可能是字符串或已解析对象
 * @returns 成功时 `{ ok: true, data }`；失败时 `{ ok: false, message }`，不回滚任何状态
 */
export function unwrap<T>(raw: unknown): { ok: true; data: T } | { ok: false; message: string } {}
```

优先在签名里写联合类型，注释只解释语义，避免注释与类型两处维护。

## 4. Vue3 composable

```ts
/**
 * 管理 AI 助手会话：负责消息列表、流式增量拼接与中断。
 * 组件卸载时自动中断未完成的请求，避免内存泄漏。
 *
 * @param options.sessionId 会话 ID，切换会话时需重新调用本函数
 * @param options.onError 可选，流式失败回调；不传时仅更新内部 error 状态
 * @returns messages 只读消息列表；send 发送并等待完成；stop 手动中断；loading 是否进行中
 */
export function useAiChat(options: { sessionId: string; onError?: (e: Error) => void }) {
  // ...
}
```

Vue SFC 中 `setup` 内定义的函数同样写 JSDoc；`defineProps` / `defineEmits` 用行内注释说明每个字段，不强制 JSDoc 块。

## 5. React 自定义 hook

```tsx
/**
 * 订阅窗口宽度断点，用于移动端与桌面端布局切换。
 * 使用 matchMedia 监听，SSR 首帧返回 `fallback`。
 *
 * @param query CSS 媒体查询串，如 `(max-width: 768px)`
 * @param fallback SSR 或无 matchMedia 环境下的初始值，默认 false
 * @returns 当前是否匹配该媒体查询
 */
export function useMediaQuery(query: string, fallback = false): boolean {}
```

## 6. React 组件

```tsx
/**
 * 展示单条 AI 回复，支持 Markdown 与流式光标。
 * 仅在 `streaming` 为 true 时渲染光标，结束后不再触发重渲染。
 *
 * @param props.content 回复正文，允许为空字符串
 * @param props.streaming 是否仍在流式输出
 * @param props.onRetry 可选，点击重试时回调；不传则不显示重试按钮
 * @returns 渲染后的消息气泡
 */
export function MessageBubble(props: MessageBubbleProps) {}
```

Props 类型建议直接注释 `interface` 字段；组件 JSDoc 只写用途与关键交互。

## 7. 类方法

```ts
class PacsClient {
  /**
   * 通过命名管道发送请求并等待响应。
   *
   * @param payload 已序列化的请求字符串，调用方负责拼接结束符
   * @param timeoutMs 读超时毫秒数，默认 3000
   * @returns 响应字符串；对端关闭管道时返回空字符串
   * @throws {PipeError} 管道不存在或写入失败
   */
  send(payload: string, timeoutMs = 3000): Promise<string> {}
}
```

## 8. 反例对照

```ts
// ✗ 复述函数名，参数无含义，返回无类型
/** 获取用户 */
function getUser(id) {}

// ✓
/**
 * 按 ID 读取用户基础信息，用于列表页二次校验；不存在的 ID 返回 null 而非抛错。
 *
 * @param id 用户唯一标识，来自列表项 data-id
 * @returns 用户基础信息；未找到时返回 null
 */
function getUser(id: string): User | null {}
```
