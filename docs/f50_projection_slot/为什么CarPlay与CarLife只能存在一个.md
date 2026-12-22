> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 为什么 CarPlay 与 CarLife 只能存在一个

> 结论：**不是某处写了一条"二选一"的判断，而是架构上只有一个投屏槽位**。
> 它同时被媒体源、显示面、AV 源、USB 会话、投屏中间件四层共同约束。

## 一、媒体源层：只有一个"手机投屏"条目（已确认）

`MediaModeChangeController` 的媒体源列表共 14 项，投屏只占**一项**：

> 公开版省略原文的代码或命令示例。

开关也只有一个：

> 公开版省略原文的代码或命令示例。

⇒ 平台侧模型里，"投屏"是**一个源**。谁接上就算谁，不存在"CarPlay 源"与"CarLife 源"两个并列条目。

## 二、投屏中间件层：同一套 Admeta / SIMF（已确认）

镜像里投屏由一套中间件承载，而不是每个协议各自为政：

| 组件 | 大小 | 作用 |
|---|---|---|
| `libsimfsdk.so` | 337 KB | 投屏 SDK（**193 处 CarPlay** 标识） |
| `libsimfengine.so` | 205 KB | 引擎（`SimfUSBHost`、`IsCarPlayDevice`） |
| `libsimfapple.so` | 154 KB | Apple 侧（iAP2） |
| `libsimfhal.so` | 62 KB | 设备接入（USB/BT） |
| `libsimfmedia.so` | 109 KB | 媒体通道 |
| `libsimfplugin.so` | 53 KB | 插件加载 |
| `android.humaxdigital.simfplugin.jar` | 27 KB | 插件配置（`IAP_OPEN_FOR_CARPLAY`、`IAP_NATIVE_EAP_SESSION_ONLINE`、`IAdmetaConfig_SetPluginDirectory`） |
| `SimfSDKTestDataPort` | — | SDK 测试端口工具 |

CarLife 的应用侧也带着同一套 JNI 封装：

> 公开版省略原文的代码或命令示例。

⇒ **CarPlay 走 iAP2、CarLife 走 AOAP，但两者都挂在同一个 Admeta 设备模型上**（VFS 虚拟文件系统 + 插件目录）。
这个模型是**单实例**的（引擎里 `Singleton<SimfTransport>`、`Singleton<SimfHal::SimfUSBHost>` 都是全局唯一）。

## 三、物理层：一条 USB 总线（已确认 + 推导）

| 证据 | 说明 |
|---|---|
| `SimfHal::SimfUSBHost` 是全局单例 | 同一时刻只有一个 USB host 会话 |
| 引擎字符串 `IsCarPlayDevice`、`NOTI::USB_REMOVE Carplay Device` | 设备插入/移除事件按"单设备"处理 |
| `VFS_SUBTYPE_AOAP / AOAP_READY` | CarLife 的 USB 会话类型 |
| `CARLIFE_CONNECTION_MODE_USB = 1 / WIFI = 2`（**单选**） | CarLife 自身也只允许一种接入方式 |

推导：两个投屏同时插上时，USB 数据通道只能服务其中一个会话；先建立的会话占住 host，后插入的设备无法同时进入投屏态。

## 四、音频层：抢同一个 AV 源（已确认）

| 项 | CarLife | CarPlay |
|---|---|---|
| LAS（逻辑音频源） | ✅ `CARLIFE_MEDIA`(8) / `CARLIFE_NAVI`(9) / `CARLIFE_TTS`(10) | ❌ **无 `LAS_CARPLAY_*`** |
| 音量通道 | `CARLIFE_MEDIA/NAVI/VR` | 6 个：`CARPLAY_MEDIA/NAVI/ALERT/PHONE/PHONE_RING/SIRI` |

⇒ 音频侧只有**一个当前 AV 源**。CarPlay 连"切换源"的 LAS 都没有，本身就无法与 CarLife 并存（详见 `f24`/`f42`）。

## 五、显示层：一块屏（推导）

投屏画面占用中控主屏；`CAMERA` 域也用 `VIDEO_RES_OCCUPY`(12) 表达"占用显示资源"的概念，说明显示资源在平台内是独占语义。
两个投屏同时上屏没有可呈现的落点。

## 六、本 build 的现实：只有 CarLife（已确认）

| 检查 | 结果 |
|---|---|
| `system/priv-app` 里的投屏应用 | 只有 **`HumaxCarlife`** |
| 是否有 CarPlay 宿主 APK | **无**（`vendor/app`、`vendor/priv-app` 均无 carplay/apple/projection 应用） |
| CarPlay 底层库 | ✅ 存在（SIMF/Admeta 全套） |

⇒ 这版 DL3N T3103C 是**CarLife-only**：CarPlay 的底层能力在，但没有上层宿主把它拉起来。
所以"只能存在一个"在当前固件上表现为**只有 CarLife 能用**。

## 七、一句话总结

| 层次 | 约束 |
|---|---|
| 媒体源 | 只有一个"手机投屏"槽位（`ADVANCED_PHONEPROJECTION = 14`） |
| 中间件 | 同一套 Admeta/SIMF，设备模型单实例 |
| USB | 一条总线，一个会话 |
| 音频 | 一个 AV 源（CarPlay 甚至无 LAS） |
| 显示 | 一块主屏 |

**四层叠加，天然互斥。**

## 八、可验证的推论

| 推论 | 验证方式（需实车） |
|---|---|
| CarLife 连接中切到 CarPlay | 预期插入 CarPlay 设备后 CarLife 会话被挂起或退出 |
| 两个设备同时插 | USB host 只认第一个成功枚举的 |
| 关闭 `ADVANCED_SWMB_PHONEPROJECTION` | MODE 键轮转里投屏项消失 |
| CarPlay 插件目录配置 | 读 `IAdmetaConfig_SetPluginDirectory` 指向的目录，看是否只装了 CarLife 插件 |

## 九、证据位置

| 项 | 位置 |
|---|---|
| 投屏槽位常量 | `CarMainService/MediaModeChangeController.java`（`ADVANCED_PHONEPROJECTION = 14`、第 441 行） |
| 投屏广播 | `CarMainService/CarExtraIntentAction.java`（`MEDIA_MODE_CHANGE_ACTION_PHONEPROJECTION`） |
| CarLife 接入方式 | `CarExtraSettings.System.CARLIFE_CONNECTION_MODE`（USB=1 / WIFI=2） |
| 投屏 JNI | `HumaxCarlife/com/humaxdigital/automotive/phoneprojection/*`（19 个类） |
| SIMF 库 | `vendor/lib/libsimf*.so`（6 个）、`vendor/framework/android.humaxdigital.simfplugin.jar` |
