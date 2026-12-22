> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F2 · 长按语音键接管 Siri —— 完整实现骨架

## 1. 为什么能接管
- `CarInputService` 的短/长语音键 ProjectionListener **无人注册**（`CarProjectionService.updateCarInputServiceListeners()` 传 null）；
- 语音键在 `CarMainService` 走 `GlobalKeyBroadcater` 的**显式广播**，接收方由 **XML 元数据**声明 → 我们自己声明即可收到。

## 2. Manifest
> 公开版省略原文的代码或命令示例。

## 3. res/xml/global_keys.xml
> 公开版省略原文的代码或命令示例。
属性语义（`KeyReceiverFilterInfo`）：
| 属性 | 作用 |
|---|---|
| `keyCode` | 键名，`KeyEvent.keyCodeFromString` 解析 |
| `detectLongPress` | 必须 true 才会收到 800ms 合成长按事件 |
| `priority` | 越大越先投递 |
| `skipDefaultAction` | 吞键，不再走系统默认（=不弹百度 VR） |
| `stopPropagationSince` | 从这里截断后续接收者 |
| `consumingActivities` / `repeatKeyDown` | 指定消费界面 / 是否重复下发按下 |

## 4. 接收器
> 公开版省略原文的代码或命令示例。

## 5. SiriBridge：按你车上的 CarPlay 形态三选一
> 公开版省略原文的代码或命令示例。

## 6. 验证
> 公开版省略原文的代码或命令示例。

## 7. 坑
1. `CarMainService` 先给 Controllers（`KeyBlockProcess` 处理 231），再给 GlobalKey 接收器 → `priority` 要给高；
2. 长按阈值：主显示 800ms、投影语音键 1000ms，**取 800ms** 更稳；
3. `skipDefaultAction="true"` 会同时屏蔽百度 VR 的短按唤起；
4. CarLife 在投影态也会抢 231，建议仅在 CarPlay 投影态启用。
