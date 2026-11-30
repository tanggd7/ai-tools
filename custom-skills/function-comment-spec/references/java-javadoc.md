# Java 注释模板（Javadoc）

## 结构

```java
/**
 * 按主键查询用户档案，供订单详情与权限校验共用；不做本地缓存，每次调用都查库。
 *
 * <p>查询走主库，读写分离场景下不要用它做列表批量查询，批量请用
 * {@link #listProfiles(Collection)} 避免 N+1。</p>
 *
 * @param userId 用户主键，不可为 null；非法 ID 视为不存在处理
 * @param withDeleted 是否包含已软删除用户，默认 false
 * @return 用户档案；不存在或已删除时返回 {@link Optional#empty()}，不返回 null
 * @throws IllegalArgumentException userId 为 null 或空白时抛出
 * @throws DataAccessException 数据库访问失败时由 Spring 转换抛出
 */
public Optional<UserProfile> findProfile(Long userId, boolean withDeleted) {
    // ...
}
```

三项强制内容对应：

| 要求 | 落点 |
| --- | --- |
| 函数用途 | 首行摘要句 + 空行后的 `<p>` 补充段（场景、约束、性能提示） |
| 入参描述 | 每个参数一条 `@param`，写含义、可空性、取值范围、默认值 |
| 返回描述 | `@return` 写类型语义与边界；无返回值时在正文写明「无返回值，仅…」 |

## 约定

- **首行摘要句**以句号结尾，Javadoc 会取首句做索引，不要把背景说明塞进第一句。
- **`void` 方法不写 `@return`**（javadoc 工具会告警），改为在正文补一句「无返回值，成功时无副作用 / 仅更新内部状态」。
- **构造方法不写 `@return`**，只写 `@param`；若会校验参数，补 `@throws`。
- **受检异常必须写 `@throws`**；非受检异常在影响调用方决策时也写（如 `IllegalArgumentException`）。
- **重载方法**每个重载都要独立注释，不要写「同上」；差异点在 `@param` 里说明。
- **泛型**用 `{@code T}` / `{@link Foo}` 标注，不要写「泛型参数」这种空话。
- **接口方法**的注释写契约（允许返回 null 吗、是否线程安全、是否幂等），实现类不重复粘一遍，除非实现有额外约束。
- **`@Deprecated`** 必须同时写 `@deprecated` 说明替代方案，例如「改用 {@link #findProfile(Long, boolean)}」。
- 中文注释，标识符与类型保持英文；`<p>` 分段，`{@code xxx}` 包裹代码片段，避免裸 `<` `>` 破坏 Javadoc 解析。

## 常见场景

### 无返回值 + 副作用

```java
/**
 * 把会话消息追加到 Redis 列表并刷新过期时间，供断线重连时回放。
 *
 * <p>无返回值；调用成功即表示已写入，失败抛异常，不会部分写入。</p>
 *
 * @param sessionId 会话 ID，不可为 null
 * @param message 消息体，序列化后单条不超过 64KB
 * @throws RedisConnectionFailureException Redis 不可用时抛出，调用方需降级为直接转发
 */
public void appendMessage(String sessionId, ChatMessage message) {}
```

### 构造方法

```java
/**
 * 创建命名管道客户端，只保存配置，不建立连接。
 *
 * @param pipeName 管道名，格式为 {@code \\.\pipe\name}，不可为空白
 * @param timeoutMs 读写超时毫秒数，必须大于 0
 * @throws IllegalArgumentException 参数越界时抛出
 */
public PacsClient(String pipeName, int timeoutMs) {}
```

### 接口契约

```java
/**
 * 语音识别结果回调，按帧顺序投递，单线程串行调用。
 *
 * @param frame 识别帧，非 null；帧序号单调递增但不保证连续
 * @return 返回 true 表示继续接收，false 表示调用方要求停止推送
 */
boolean onFrame(AsrFrame frame);
```

### Spring 接口方法

```java
/**
 * 分页查询待审核问诊单，仅返回当前登录医生所属院区的数据。
 *
 * @param query 查询条件，null 时按默认条件查询（近 7 天、待审核）
 * @return 分页结果；无数据时返回空页对象而非 null，{@code total} 为 0
 * @throws AccessDeniedException 当前账号无医生角色时抛出
 */
Page<ConsultOrderVO> pagePending(ConsultQuery query);
```

## 反例对照

```java
// ✗ 复述方法名，参数无含义，没交代 null 与异常
/** 获取用户 */
public User getUser(Long id) { ... }

// ✓
/**
 * 按主键读取用户，用于登录后初始化会话；查不到时返回 null，由调用方决定是否拦截。
 *
 * @param id 用户主键，不可为 null
 * @return 用户实体；不存在时返回 null
 */
public User getUser(Long id) { ... }
```
