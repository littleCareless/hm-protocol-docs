> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# ANDROID_AUTO_DEEP_ANALYSIS · Android Auto 深度业务研究 (Task F)

> Phase Next X · Task F。
> 对象：`ANDROIDAUTO1/androidauto.zip` 的 `classes.dex` 8,289,532 B（6,010 类）+ 2 lib。
> 反编译：`/tmp/aa_dec2/sources/com/humaxdigital/androidauto/`（1854 java）
> （本轮新做的解包；Phase VII 只做了构建）

---

## 0. 一句话

**Android Auto 是一个较完整的 AA 投影客户端（类似 Google Android Auto 的手机投影）：
`MainActivity` + `AndroidAutoService`（1593 行）。有 USB 传输（UsbHostSetup）、
多分辨率 ProjectionView（800x480/1280x720）、音频通道（AudioFocus/CarMusic/NativeMusic）、
导航/传感器（GPS/OBD2）、蓝牙（AndroidAutoBTManager/RFCOMM）、设置（SettingsActivity — SharedPreferences）。
** 与 CarPlay 结构相仿；**AA 对硬件的依赖（USB/Sensor/BT）+ 原厂 permission 全在 manifest 里。**

---

## 1. 类结构（按包）

| 包 | 类 |
|---|---|
| **ui** | MainActivity、ConnectionDialog、FirstRunDialog、Popup、PopupActivity、SystemUiHider、TestTools、IntentControllerBroadcastReceiver |
| **service** | AndroidAutoService（1593 行，核心）、YandexAutoNotificationListener |
| **settings** | Settings（236）、SettingsActivity（168）、SettingsBroadcastReceiver、SettingsUtils、DisplayModel/Resolution/Model（enum）、DeviceList、ProjectionViewInfo、StatusInfo、CarInfo/{CarInfoSystemSetting,CarInfoAvtovazSystemSetting}、CertKey/{DemoCertKey,XGA/XGD/XGF..CertKey} |
| **audio** | AudioFocusManager、AudioLatencyChecker、AudioPlayer、MicrophoneRecorder、NativeAudioPlayerBase、NativeGuidancePlayer、NativeMusicPlayer |
| **video** | ProjectionView、ProjectionView800By480、ProjectionView1280By720、ProjectionViewFactory、ProjectionRenderer、FrameCounter、DimensionUtils、VideoLatencyChecker |
| **sensors** | SensorManager、CarDataSensors、LocationSensors、FakeSensors、SimulatedLocationSensors、TabletSensors、ThreeAxisData*、SimpleObdSensor、TwilightCalculator… |
| **navigation** | NavigationFocusManager |
| **manager** | AndroidAutoBTManager、HWKeyInputManager |
| **rfcomm** | RfCommConnection、BluetoothExplorer、DeviceRegistry、DeviceLifecycleTracker、WiFiHostInfoLocator |
| **transport/usb** | UsbHostSetup |
| **broadcast** | AndroidAutoBroadcastAction/Manager/Receiver、NavigationNotificationDeletedReceiver、NavigationRouteReceiver |
| **debug/simulation** | LocationSimulator、RouteSimulator、WebSimulationRouteProvider… |
| top | GalIntegration、InstrumentClusterListener、LocalModeCallbacksImpl |

## 2. 入口与初始化

- **MainActivity**：`FragmentActivity implements AndroidAutoService.AndroidAutoUIRequestCallback`
  - `onCreate` → `startService(AndroidAutoService)`；`bindService`；`getSurfaceView()`；`mLayout.addView(mSurfaceView)`
  - `onServiceConnected` → `mAndroidAutoService.getSurfaceView()`（SurfaceView 由 service 提供）
- **AndroidAutoService**（1593 行）：`onCreate` → NotificationManager / WindowManager / AudioManager …
  - `USB_DEVICE_ATTACHED` / `USB_ACCESSORY_ATTACHED` / `USB_DEVICE_DETACHED` 广播监听
  - `BluetoothAdapter.getDefaultAdapter().getBondedDevices()` …
  - 超时常量：`AA_USB_SCAN_START_TIMEOUT=10000`

## 3. 配置能力（SharedPreferences，`PreferenceManager.getDefaultSharedPreferences`）

**`com.humaxdigital.androidauto.settings.Settings` 的 key 常量**（30+ 条）：

| 组 | key（示例）| 默认 |
|---|---|---|
| 屏 | `screen_width`(**"800"**)/`screen_height`("480")/`screen_dpi`("160")/`scale_checkbox`(true)/`framerate_restrict_to_30` | |
| 音频 | `use_aac_for_media_stream` / `use_aac_for_tts_stream` / `audio_focus_use_restricted_mode` | |
| 自动 | `auto_start_projection` / `auto_start_local_mode` | |
| WiFi | `car_wifi_ssid`/`car_wifi_password`/`car_wifi_security`(0)/`wifi_auto_start`(true) | |
| 蓝牙 | `car_bluetooth_address` / `car_supports_bluetooth_pin` / `car_supports_bluetooth_numeric_comparison` | |
| 输入 | `touch_screen_enabled` / `touchpad_navigation_enabled` / `rotary_controller_enabled` | |
| 传感器/GPS | `location_source_list`(gps default) / `use_obd2_enabled` / `obd2_device` / `use_tablet_compass_enabled` / `use_sun_calculator` | |
| 调试 | `debug_mode`/`listentcp_port`(**19191**) / `simulation` / `simulation_start`… | |
| 其它 | `generate_missing_sensors`、`GT` etc | |

**⇒ 配置非常丰富** (从 SharedPreferences，可改)。`SettingsActivity` 是配置 UI。

## 4. 硬件依赖

| 面 | 类/接口 | 说明 |
|---|---|---|
| **USB** | `transport/usb/UsbHostSetup`; manifest 的 USB_ACCESSORY/DEVICE intent | `UsbManager`；`MANAGE_USB` 权限; AA 是 USB host |
| **Bluetooth** | `manager/AndroidAutoBTManager`（**probe 的 L3 就崩在这** `getProfileProxy` NPE）; `rfcomm/*` | 需 BT adapter |
| **音频** | AudioFocusManager / AudioPlayer / NativeAudioPlayerBase | AudioManager/AudioTrack |
| **视频** | ProjectionView / ProjectionRenderer | SurfaceView |
| **传感器** | sensors/*、SimpleObdSensor、TabletSensors | |
| **导航** | NavigationFocusManager | |
| **WiFi** | WiFiHostInfoLocator / wifi config | |
| **NFC** | manifest 有 NFC 权限 | |
| **投影** | `com.humaxdigital.projected.database.devicelist.READ/WRITE_DATABASE` 权限 → 查 ProjectedDB | |

## 5. 无线 / 多型号

- `settings/Model`: `XGF=AIVI-N3000RV`、`XGA=AIVI-N3000RX`、`XGD=AIVI-N3000RG`（**证：AA 适配别家的 车机型号**）
- `XGA/XGD/XGF CertKey` + `DemoCertKey` → 证书（AA 的「证书」）|
- 无线：`WiFiHostInfoLocator` + `car_wifi_ssid` 等 → 有 wireless AA 支持（部分）

## 6. 异常/恢复

- `AndroidAutoService` 内多 `try/catch`、timeout（`AA_USB_SCAN_START_TIMEOUT`）
- `AndroidAutoBroadcastManager` / `AndroidAutoReceiver`
- `AudioLatencyChecker`/`VideoLatencyChecker`

## 7. 可二次开发点

| 可做 | 依据 |
|---|---|
| 改/加 `Settings` 的 key+默认 | SharedPreferences 全部可读 |
| `SettingsActivity` 加项 | — |
| 利用 `AndroidAutoService` intent / broadcast 接口 | AndroidAutoBroadcastAction/Manager |
| 加 `ProjectionView` 分辨率（已有 480/720）| ProjectionViewFactory |
| 用 `devicelist` provider 读投影状态 | ProjectedDB provider（READ/WRITE 权限）|

**限制**：需要 USB（AOAP）/BT/传感器 硬件；`AndroidAutoBTManager.getProfileProxy` 无 BT 就 NPE（已见）。

## 8. 证据等级

- 静态：**CONFIRMED**（本轮 jadx 1854 java）
- 运行：probe 的 L1-L2（前人）→ 非正式；**L3 崩 BT**
- 真车：**无**

## 9. 证据（绝对）

- `/tmp/aa_dec2/sources/com/humaxdigital/androidauto/**`（1854）
- `/tmp/aa_payload/{classes.dex,AndroidAuto.apk,libautoreceiver_jni.so,libnative-lib.so}`
- `out/fw-projection-integration/{ANDROID_AUTO_INTEGRATION,RUNTIME_TEST_RESULTS}.md`
