> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F1 · 百度（BaiduAdapterService / Mapauto）侧的日夜模式

## 1. 结论
**代码完整、链路断开。** 百度适配层自己算出了 `isDayMode()`，并通过 `VideoSetupListener.onIlluminateStatusChanged(dayMode)` 回调发出，但 **`addListener()` 在整个 APK 里没有任何调用者** —— 回调空转，Mapauto 侧也没有接收方。

## 2. 计算链（`com.hkmc.setup.VideoSetupManager.AutoLight`）

> 公开版省略原文的代码或命令示例。

枚举（`已确认`）：`AutoLightSensorType{OFF 0,NIGHT 1,RESERVED 2,INVALID 3}`、`AutoLightType{DEFAULT 0,DEACTIVATED 1,ACTIVATE 2,INVALID 3}`

## 3. 断点

> 公开版省略原文的代码或命令示例。
另外 `VideoSetupManager` 也监听 `DISPLAY_MODE_TYPE`（设置项），但同样只用于内部计算。

## 4. Mapauto 侧
只有内部偏好写入器：`com.baidu.mapauto.common.f.b.h(boolean)` → `putBoolean("day_night_mode", z)`，**全工程未见调用**。
⇒ 百度地图的日夜由用户在地图 App 内或手机侧设定。

## 5. 若要打通
1. 在 `MapautoAdapterService` 里 `VideoSetupManager.addListener(...)`，把 `onIlluminateStatusChanged` 转成对 Mapauto 的调用（`h(boolean)` 或它自己的 intent）；
2. 或直接按 `DISPLAY_MODE_TYPE` / `557862913` 在 Mapauto 侧实现主题切换。
