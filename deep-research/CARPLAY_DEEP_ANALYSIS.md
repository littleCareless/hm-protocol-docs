> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# CARPLAY_DEEP_ANALYSIS · CarPlay 深度业务研究 (Task E)

> Phase Next X · Task E。
> 对象：**T3113CCarPlay / CarPlay-45**（dex 6,255,948 B，4,192 类；30 lib；14 组件）
> 反编译：`/tmp/cp45dec/out/sources/com/humaxdigital/carplay/`（85 java）+ `com/cinemo`（144）
> （上一轮全量 jadx 已做 → 本轮只做深读，不重做解包）

---

## 0. 一句话

**CarPlay 业务 = `com.humaxdigital.carplay.*`（85 类，HUMAX 写的门面）+ `com.cinemo.*`（144 类，Cinemo SDK 桥） + 30 lib。
** 页面=7 Activity（1 主 + 5 dialog + 1 receiver）；状态管理 = `CarPlayConnectionManager`；
连接 = USB（`CarPlayUsbDetectionMonitor`）+ 无线（`CarPlayWirelessMonitor`，WIFI）；
音频 = `CarPlayAudioManager`（+ AudioFocus）；视频 = `SurfaceView`（CarPlayActivity SurfaceHolder）；
触控输入 = `CarPlayHardKeyManager`（硬键）+ 触摸（Surface 内）。

## 1. 业务页面（7 Activity + 1 receiver）

| 组件 | 说明 |
|---|---|
| **CarPlayActivity**（304 行，主）| `FragmentActivity implements SurfaceHolder.Callback`；`setContentView` + `SurfaceView playerView`；`bindService(CarPlayService)`；`setVideoDisable(surface,w,h)` |
| CarPlayFirstConnectDialog | 首次连接对话框 |
| CarPlayRequestConnectDialog | 请求连接 |
| CarPlayUnsupportDialog | 不支持提示 |
| CarPlayModalDialog | 通用弹窗 |
| CarPlayHandoverActivity | 切换（handover）|
| CarPlayIntentReceiver | 广播接收 |
| （CarPlayService 1587 行）| 业务主体：连/断/音频/视频/回调 |

### CarPlayActivity 的关键
- `onCreate` → `mSurfaceView findViewById(R.id.playerView)`（id `playerView`）→ `getHolder().addCallback(this)`
- `surfaceCreated/Changed` → `mService.setVideoDisable(surface, w, h)`
- `bindService(new Intent(this, CarPlayService.class), mConnection, 0)`（第 142 行）
- 还会 `startActivity(new Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS"))`（148 行）—— 需要通知监听权限

## 2. 配置能力

| 类 | 内容 |
|---|---|
| `setting/CarPlayGlobalSetting` | `isCarPlayEnable()`（恒 true）`setCarPlayConnectionStatus/ mediaPlayableStatus/ setLastModeCarPlay`（恒 true）→ **本版为 stub 常量** |
| `setting/CarPlaySecureSetting` | 同上（Secure）|
| 配置存在哪 | 通过 `android.provider.Settings`（Global/Secure）+ maybe sysmodule lxm |

**⇒ CarPlay 自身"配置"= 极简（多为常量 stub，实际开关在 lxm 菜单/系统设置）。**

## 3. 有线 / 无线连接能力

| 类 | 说明 |
|---|---|
| `carplaylib/connection/CarPlayConnectionManager`（82 行）| 连接管理 |
| `CarPlayUsbDetectionMonitor`（58）| USB 检测（`ICarPlayDetectionListener`）|
| **CarPlayWirelessMonitor**（379）| **无线**（imports WifiManager/WifiConfiguration；BroadcastReceiver `ACTION_STATE_CHANGED`；超时 `cancelTimeOutEvent`）|
| `carplaylib/cinemo/CinemoUsbDetection` | Cinemo 侧 USB 检测 |
| `carplaylib/common/IAPComponent` / `CinemoIAP` | **iAP2（Apple 认证）** |

**⇒ 有线（USB+iAP2）与无线（WiFi）都在代码里（WirelessMonitor 379 行不是空壳）。**

## 4. 音频 / 视频 / 触控 / 屏幕

| 面 | 类 |
|---|---|
| 音频 | `audio/CarPlayAudioManager`（`CarPlayAudioFocusRequest`）→ AudioManager/AudioFocus；Cinemo audio（libNmeAudio*）|
| 视频 | `CarPlayActivity` `SurfaceView` → `setVideoDisable`（到 `CarPlayService`）|
| 触控 | `hardkey/CarPlayHardKeyManager`（方向盘硬键）；触摸 → SurfaceView |
| 传感器 | `sensor/CarPlaySensorDataManager` / `CarPlayPASCDSampler` |
| 蓝牙 | `bluetooth/CarPlayBluetoothManager` |
| 电话 | `notification/CarPlayCallConnectionService`/`CarPlayCallListener`/`CarPlayCallNotifier`/`CarPlayNotificationService` |
| 通信 | `carplaylib/communication/CarPlayCommunicationManager`（call state）|
| 导航 | `carplaylib/routeguidance/*` |
| lastmode / ownership | `carplaylib/lastmode/*`, `carplaylib/ownership/*` |
| 状态 | `carplaylib/status/*` |

## 5. 连接状态管理 / 异常恢复

- `CarPlayConnectionManager.is/...` + `ICarPlayConnectionState`（18 行接口）
- `ICarPlayDetectionListener` 回调
- `CarPlayWirelessMonitor` 的 `timeout`/`cancelTimeOutEvent`/`mEventHandler`
- `CarPlayBaseComponent` 基类（所有组件）
- `carplaylib/status`（状态）

## 6. 原厂车机交互

- `android.car.Car`（3 处 import）：`CarPlayEngine`、`CinemoCarPlayPlayer`、`CarPlayAudioManager`
  → 用车机 service（CarAudio/…）
- `com.humaxdigital.wrapperlib.WifiWrapper`
- `com.humaxdigital.automotive.*` / `com.humaxdigital.android.*` — (经 各系统连接)
- SIMF native 栈：`/vendor/lib/libsimf*.so`（6 个 原厂）
- `broadcast/`：`CarPlayBroadcastReceiver`（`com.humaxdigital.dn8c.ACTION_CARPLAY`）

## 7. 合法可扩展

| 可做 | 依据 |
|---|---|
| 加/改活动页（7 Activity）| 有 资源/layout |
| 改 `CarPlayGlobalSetting` 的「常量」| 目前全恒 true（stub）|
| 配置经 lxm sysmodule / Settings | — |
| 改 audio 参数 | AudioManager |
| 无线能力 | CarPlayWirelessMonitor（有）|
| 合法前提 | Cinemo SDK 授权（第三方商业）|

## 8. 证据等级

- 静态：**CONFIRMED**（反编译）
- 运行：仅 模拟器 `CarPlayActivity.onCreate` → `T3113C-CP45`（上一轮）→ **不是真车**
- 真车：**无**

## 9. 证据（绝对）

- `/tmp/cp45dec/out/sources/com/humaxdigital/carplay/**`（85 java）
- `/tmp/cp45dec/out/sources/com/cinemo/**`（144）
- `out/fw-functional-validation/FUNCTIONAL_ARCHITECTURE.md`
- `out/fw-functional-validation/NATIVE_LIBRARY_DEPENDENCIES.md`（30 lib）
