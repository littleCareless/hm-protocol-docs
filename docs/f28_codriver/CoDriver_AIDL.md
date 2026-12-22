> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 百度 CoDriver AIDL 接口（BaiduAdapterService 侧）

> 接口名：`com.baidu.che.codriver.ICoDriverService`
> 定位：车机 ↔ 百度语音助手（DuerOS/CoDriver SDK）的**唯一通道**。

## 一、服务端方法（5 个）

| # | transact | 方法 | 参数 | 返回 | 用途 |
|---|---|---|---|---|---|
| 1 | 1 | `sendCommand` | `String pkg, String cmd, String arg1, String arg2` | `String` | 下发命令（4 段字符串） |
| 2 | 2 | `registerListener` | `String key, ICoDriverListener l` | — | 注册回调 |
| 3 | 3 | `unRegisterListener` | `ICoDriverListener l` | — | 注销回调 |
| 4 | 4 | `feedAudioBuffer` | `byte[] a, byte[] b` | — | 喂音频（双缓冲，推测 PCM+参考/回声） |
| 5 | 5 | `feedRawAudioBuffer` | `byte[] raw` | — | 喂原始音频 |

## 二、回调方法（1 个）

`com.baidu.che.codriver.ICoDriverListener`

| transact | 方法 | 参数 | 返回 |
|---|---|---|---|
| 1 | `onCommand` | `String a, String b, String c, String d` | `String` |

> 注意：**参数全是裸字符串**，没有 Parcelable/枚举，语义完全靠 4 个位置字符串约定。

## 三、调用方向与典型用途

> 公开版省略原文的代码或命令示例。

从 `BaiduAdapterService` 的配套类可推断其业务面：

| 类 | 作用 |
|---|---|
| `BaiduTtsService` | TTS 播报 |
| `DuerOSAdapterService` | 语音助手适配（唤醒/对话） |
| `MapautoAdapterService` | 地图/导航适配 |
| `KeyReceiver` | 方向盘 PTT（231）等按键注入语音 |
| `AuthorityManager` / `AuthorityItem` | 权限/授权项（首次使用同意） |

## 四、未解项

| 项 | 说明 |
|---|---|
| `sendCommand` 的 4 个字符串取值 | 由百度 SDK 内部构造，固件内未出现明文字面量；需抓 binder 或读 SDK |
| `feedAudioBuffer` 的两个数组语义 | 推测为「PCM + 参考信号（AEC）」，未证实 |
| 命令集合 | 只能从 `onCommand` 实参实测归纳 |

## 五、对我们有什么用

- 若要做"自家语音助手"，可**复用这个 AIDL 形状**（4 字符串命令 + 单回调），不必自创协议；
- 若要接管百度语音，只需实现 `ICoDriverService` 并注册同名服务；
- 音频喂入接口说明：**语音识别在手机/云端侧**，车机只负责送 PCM——这对本地唤醒方案是重要约束。
