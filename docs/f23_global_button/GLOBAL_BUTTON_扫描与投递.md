> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# GLOBAL_BUTTON 扫描与投递（CarMainService 实测）

> 结论：`GLOBAL_BUTTON` 不是系统广播，而是 **CarMainService 自建的"按键分发协议"**：
> 用 `PackageManager` 扫描声明了该 action 的广播接收者，按 XML 元数据建表，
> 再逐个 `sendBroadcastAsUser(...setComponent(...))` **定向投递** KeyEvent。

## 一、整条链路（三级优先级）

> 公开版省略原文的代码或命令示例。

三级的消费语义：**前一级返回 true，后面全部跳过**（`zBroadcastGlobalKey |= ...` 串起来）。

## 二、键码白名单（`KeyConstraints`）

> 公开版省略原文的代码或命令示例。
即：`VOLUME_MUTE(164)`、`VOLUME_UP(24)`、`VOLUME_DOWN(25)`、`POWER(26)`、`HOME(3)`、
`CALL(5)`、`ENDCALL(6)`、`MUTE(91)`、以及 274/275/166/167/110/231/165 这批车厂自定义键
（媒体/语音类，具体名称随 HMI 定义）。

`isAllowedKeyToSystem()` 把 **26(POWER)、110、5(CALL)、6(ENDCALL)** 排除在"注入系统"之外
——即这 4 个键不会被透传给系统，只走前两级。

## 三、扫描机制（`GlobalKeyBroadcater`）

### 3.1 什么时候扫

> 公开版省略原文的代码或命令示例。
收到广播后**不是无条件重建**，而是先比对接收者数量：

> 公开版省略原文的代码或命令示例。
只有数量变了才把 `mReceiverInfos = null`（懒重建）。

### 3.2 怎么扫

> 公开版省略原文的代码或命令示例。

### 3.3 元数据 XML 格式

接收者需在自己的 `<receiver>` 上声明：

> 公开版省略原文的代码或命令示例。

`res/xml/global_keys.xml`：

> 公开版省略原文的代码或命令示例。

| 属性 | 默认 | 含义 |
|---|---|---|
| `keyCode` | — | 字符串键名，`KeyEvent.keyCodeFromString()` 解析 |
| `priority` | 0 | 越大越先收到（排序反转实现） |
| `stopPropagationSince` | false | 命中后**停止后续接收者** |
| `skipDefaultAction` | false | 让本机不再执行默认动作（返回值聚合） |
| `detectLongPress` | **true** | false 时**丢弃长按事件** |
| `consumingActivities` | 空 | 逗号分隔（实际分隔符 `//;`），声明"我自己会处理"的前台页 |
| `version` | 必须 = 1 | 不是 1 直接跳过整个文件 |

> 实测样例：`HmxSystemUI` 的 `res/xml/global_keys.xml` 里注册了
> `KEYCODE_VOLUME_DOWN` 与 `KEYCODE_VOLUME_UP` 两个键（字符串池可证）。

## 四、投递机制（`broadcastGlobalKey`）

> 公开版省略原文的代码或命令示例。

要点：
1. **定向投递**：`setComponent()` 决定只发给这一个 receiver，其他应用收不到；
2. **extra 名**：`android.intent.extra.KEY_EVENT`，值是完整 `KeyEvent`（Parcelable）；
3. **flag 0x10000000**：`FLAG_RECEIVER_FOREGROUND`，提高优先级；
4. **用户维度**：`UserHandle.CURRENT`；
5. **状态机**：`mLastKeyDown` 保证"前台自消费页"不会收到重复的 UP。

## 五、采样与去抖（`KeyEventSampler`，300 ms）

> 公开版省略原文的代码或命令示例。
规则（`doSampling`）：
- 两次 DOWN 间隔 < 300 ms → `mShortRepeats++`，一旦 ≥ `mReadyCount`（构造默认 0）→ 进入 `mInSkipping`；
- skipping 期间**丢弃事件**，直到距 `mSkipStartTime` ≥ 300 ms；
- `isLongPress()` 会**清除** skipping（长按不被吞）；
- UP 且曾长按 → 复位。

⇒ 效果：**连击被抑制在 300 ms 一档，长按正常透出**。

## 六、已知缺陷（改造时会踩）

| 问题 | 说明 |
|---|---|
| `repeatKeyDown` 永远 false | `KeyReceiverFilterInfo.parseElement()` 里有 `mRepeatKeyDown = false;` 硬编码，**XML 的 repeatKeyDown 属性根本没读**（ATTR_REPEAT_KEY_DOWN 定义了却没用） |
| `consumingActivities` 分隔符怪异 | 用 `"//;"` 而不是逗号 |
| 每次按键都可能查包管理器 | `ensureReceiverQueried()` 只在 null 时重建，但 `checkIfReceiversChanged()` 在广播里会调 `queryBroadcastReceivers` |
| `mReadyCount` 默认 0 | 2 参构造把 readyCount 设为 0，导致**第二次 DOWN 就进入 skipping**，行为比预期更激进 |
| 无 `version` 兼容 | 只认 `version == 1` |

## 七、如何让自己的 App 接入（可操作）

1. `AndroidManifest.xml` 声明：

> 公开版省略原文的代码或命令示例。

2. 写 `res/xml/global_keys.xml`（`version="1"`，键名用 `KEYCODE_*` 字符串）；
3. receiver 里取事件：

> 公开版省略原文的代码或命令示例。
4. 想抢在别家前面 → 把 `priority` 调高；想独占 → `stopPropagationSince="true"`。

> 注意：只有**白名单内的 15 个键码**才会进入这条链，其它键根本到不了 CarMainService。

## 八、验证命令

> 公开版省略原文的代码或命令示例。

## 九、与既有文档的关系

- 按键与 SWC 绑定矩阵：`f2_swc_siri/`
- 车身联动（方向盘键→车身）：`50_body_linkage/`
