> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 方向盘按键（SWC）协议 与「长按语音键唤 Siri」实现路径

结论：**方向盘按键在固件里是"显式广播 + XML 声明"机制，长按由系统合成（800 ms 起、每 100 ms 重复、带 FLAG_LONG_PRESS）**。
要长按唤 Siri，最干净的做法是：**自己注册一个 GLOBAL_BUTTON 接收器，声明 `KEYCODE_VOICE_ASSIST` + `detectLongPress="true"`，在长按事件里触发 Siri**；无需改系统、无需 root。

---

## 1. 完整链路（`已确认`）

> 公开版省略原文的代码或命令示例。

## 2. 键值表（`KeyConstraints.mAllKeyCodes`，`已确认`）

| keyCode | 常量 | 功能 | 现有处理方 |
|---|---|---|---|
| 231 | `KEYCODE_VOICE_ASSIST` | 语音助手 | 百度 `KeyReceiver`（短按/长按都调 DuerOS `clickVrButton()`） |
| 274 / 275 | `KEYCODE_MEDIA_STEP_FORWARD` / `_BACKWARD` | 下一曲 / 上一曲 | 媒体 App（GLOBAL_BUTTON） |
| 166 / 167 | `KEYCODE_MEDIA_PLAY_PAUSE` 类 | 播放/暂停 | 媒体 App |
| 5 / 6 | `KEYCODE_CALL` / `ENDCALL` | 接听 / 挂断 | `CarInputService.handleCallKey` + CarLife/Telecom |
| 24 / 25 | `KEYCODE_VOLUME_UP` / `DOWN` | 音量 | `HmxSystemUI.GlobalKeyReceiver`（写 Settings.Global） |
| 164 | `KEYCODE_VOLUME_MUTE` | 静音 | KeyBlockProcess |
| 26 | `KEYCODE_POWER` | 电源/息屏 | KeyBlockProcess |
| 110 | `KEYCODE_BUTTON_MODE` | 模式切换（SWRC mode） | KeyBlockProcess |
| 91 | `KEYCODE_MEDIA_REWIND` 类 | 快退 | 媒体 App |
| 165 | `KEYCODE_MEDIA_PREVIOUS` 类 | 上一首 | 媒体 App |
| 3 | `KEYCODE_HOME` | Home | KeyBlockProcess |

## 3. 长按的两套机制（都在固件里，`已确认`）

| 位置 | 参数 | 产物 |
|---|---|---|
| `CarInputService.KeyPressTimer` | `LONG_PRESS_TIME_MS = 1000` | 抬起时判定：≥1 s → `mLongVoiceAssistantKeyListener`，否则 `mVoiceAssistantKeyListener` |
| `CarMainService.KeyEventHandler` | `KEY_REPEAT_DETECT_TIME = 800`、`KEY_REPEAT_INTERVAL = 100`、`flags |= 128 (FLAG_LONG_PRESS)` | 800 ms 后生成带长按标志的重复 KeyEvent，每 100 ms 一次 |

⇒ **应用侧只要收到 `keyEvent.isLongPress() == true` 就知道是长按**；百度 `KeyReceiver` 正是这么用的（日志 `VR_PTT_LONG_PRESS_NUMBER`）。

## 4. 语音键当前的三条去向（关键）

| 路径 | 状态 | 说明 |
|---|---|---|
| ① Projection 短按 listener（filter=1） | **无人注册** | `CarProjectionService.updateCarInputServiceListeners()`：`zHasFilter` 为假 → 传 null |
| ② Projection 长按 listener（filter=2） | **无人注册** | 同上；`registerProjectionListener(cb, filter)` 的 bit1=短、bit2=长 |
| ③ 兜底 | 生效 | 两个 listener 为 null 时 → `startActivity(VOICE_SEARCH_HANDS_FREE)` |
| ④ GLOBAL_BUTTON 显式广播 | 生效 | 按接收方 XML 声明投递（媒体类 App 就是这样拿到 274/275 的） |

**这意味着长按语音键目前没有任何投影应用认领** —— 谁先声明 `GLOBAL_BUTTON` + `KEYCODE_VOICE_ASSIST`，谁就能拿到（并可选择吞掉，不传给百度）。

## 5. 实现方案（推荐 A）

### 方案 A：自建接收器（不改系统，最省）

`AndroidManifest.xml`：

> 公开版省略原文的代码或命令示例。

`res/xml/global_keys.xml`（schema 来自 `KeyReceiverFilterInfo`，`已确认`）：

> 公开版省略原文的代码或命令示例。

| 属性 | 作用 |
|---|---|
| `keyCode` | 键名（`KeyEvent.keyCodeFromString` 解析），此处 `KEYCODE_VOICE_ASSIST` |
| `detectLongPress` | **true 才会收到合成长按事件**（默认 true） |
| `priority` | 多接收器时的排序，越大越先 |
| `skipDefaultAction` | 吞掉该键，不让系统默认行为（即不弹百度 VR） |
| `stopPropagationSince` | 从该接收器起停止向后传递 |
| `consumingActivities` / `repeatKeyDown` | 指定哪些界面消费 / 是否重复下发按下 |

接收器骨架：

> 公开版省略原文的代码或命令示例。

### 方案 B：注册 Projection 长按 listener（最"正规"，但要系统权限）

> 公开版省略原文的代码或命令示例。

- 需要 `android.car.permission.CAR_PROJECTION`（system/priv-app 签名）；
- 好处：与 CarLife/CarPlay 官方同一套语义；坏处：要系统签名，且会与"无人注册"的现状冲突（注册后所有人都会收到，按 filter 分发）。

### 方案 C：改 `CarInputService`（最彻底，需刷机）

把 `mLongVoiceAssistantKeyListener` 直接指向 CarPlay 触发逻辑（或修改 `launchDefaultVoiceAssistantHandler()` 的 intent）。

## 6. 触发 Siri 的三个面（取决于你车上的 CarPlay 是什么形态）

| 形态 | 触发方式 | 依据/说明 |
|---|---|---|
| **iAP2 原生（SIMF 栈）** | 发 **HID Report**：Consumer Page `0x0C`，usage `0xCF`（Voice Command）按下/释放；SDK 侧对应 `SimfIAP::SendHIDReport` / `kIAP2MsgDeviceHIDReport` / `ADMETA_METANAME_IAP_HID_REPORT_DESCRIPTOR` | `libsimfapple.so` 符号 `SendHIDReport`、`StartNativeHID`；**注意**：SDK 里没有 `StartVoiceRecognition` 消息，Siri 就是走 HID |
| **CarLife 协议** | `TouchListenerManager.sendHardKeyCodeEvent(231, keyEvent)` —— 把键码透传给手机 | `HumaxCarlife.apk` 的 `HardKeyReceiver` 对 231 就是这么做的 |
| **第三方 CarPlay 模块/盒子** | 它自己通常监听某个 intent/broadcast 或 `/dev` 节点触发 Siri，需要按其文档对接 | 固件内无对应实现（CarPlay 宿主不在发布物里） |

> 若你的 CarPlay 是**第三方模块**：先抓它启动时注册了哪些 receiver/service（`dumpsys activity broadcasts`、`adb shell dumpsys package <pkg>`），找它的"触发 Siri"入口再对接，比梳理 iAP2 HID 快得多。

## 7. 验证步骤（上车/上机）

> 公开版省略原文的代码或命令示例。

**注意顺序坑**：`CarMainService` 先给 Controllers（含 `KeyBlockProcess`），再给 GlobalKey 接收器。若 `KeyBlockProcess` 已消费该键，广播可能不下发 —— 所以 XML 里 `priority` 要够高，必要时用 `stopPropagationSince="true"`。

## 8. 风险与未知

| 项 | 说明 |
|---|---|
| 与百度 VR 冲突 | 现在短按/长按都会唤 DuerOS；`skipDefaultAction="true"` 可屏蔽，但会让"短按唤百度"失效 |
| 签名/权限 | 方案 A 不需要特权；方案 B 需要 `CAR_PROJECTION` |
| 长按阈值 | 系统合成 800 ms（主显示），`CarInputService` 判定 1000 ms（语音键投影路径）；两者**不一致**，自己判定时建议取 800 ms |
| CarPlay 宿主形态未知 | 固件里无 CarPlay 宿主，触发面需按实际模块确认 |
