# Android 层非 `CarProperty` 旁路能力面全量审计（T3113C 230717 原厂基线）

> 本文档面向 `HKCar-Inspector v0.2.0` 与只读 SDK 升级，基于 T3113C 230717 原厂镜像已解文件系统（`_work/extracted`，123 个原厂 APK + 97 个 framework DEX/VDEX/JAR + SELinux CIL + 外设 HAL 配置）的结构分析与字节码核验，未修改任何固件基线，未进行实车写入操作。

## 产出清单

| 文件 | 记录数 | 说明 |
|---|---:|---|
| [car_extensions_auth.csv](car_extensions_auth.csv) | 46 | `CarEx` 连接入口、8 大扩展服务 + 6 个 Ex 扩展管理器 + 标准 `Car*Manager` 真实 Binder 实现与权限核查 |
| [vendor_broadcasts.csv](vendor_broadcasts.csv) | 567 | 覆盖 123 APK + framework 的 `com.humaxdigital.*`、`android.exten*`、`com.android.car.*`、`com.baidu.*`、`com.hkmc.*` 广播 Action（含 `protected-broadcast` 177 条、无接收权限限制可被动监听 325 条） |
| [vendor_settings_props.csv](vendor_settings_props.csv) | 580 | 363 条厂商 Settings 键（含 61 条 `CarUSMService` CAN RX 自动同步至 `Settings.System`）+ 217 条 `SystemProperties` 键（逐条经 `plat_property_contexts` / `vendor_property_contexts` + CIL SELinux 可读性核验） |
| [peripherals_and_keys.csv](peripherals_and_keys.csv) | 26 | 15 颗方向盘/中控物理键映射与 `GLOBAL_BUTTON` 监听机制、IMU 传感器 HAL 空壳结论、UM220 GNSS、Camera/EVS、音频总线与收音机 HAL 审计 |

---

## 一、核心架构与鉴权发现

### 1.1 `CarServiceExtension` 真实架构（推翻“8 个独立服务”直觉）

经对 `CarService.apk`、`CarServiceExtension.apk`（含 `classes.dex`）及 `boot-android.extension.car.vdex` 的字节码核验：

1. **客户端入口**：`/system/framework/android.extension.car.jar` 与 `/system/framework/android.car.jar` 均位于 `init.environ.rc` 的 **`BOOTCLASSPATH`** 中，普通第三方 App 无需声明 `<uses-library>` 即可直接反射或按 stub 调用 **`android.extension.car.CarEx.createCar(Context, ServiceConnection[, Handler])`**（`CarEx extends android.car.Car`）。
2. **服务端扩展**：`CarService.onCreate()` 加载 `CarServiceExtensionImpl`，实例化 `ICarImplEx extends ICarImpl`。`ICarImplEx.getCarService(String)` **实际仅新增 3 个 Binder 服务**：
   - `"extended_audio"` → `com.humaxdigital.car.CarAudioServiceEx`（`ICarAudioEx.Stub`）—— **`ICarImplEx` 与服务内部均无任何权限检查（零权限直调）！**
   - `"_usm"` → `com.humaxdigital.car.CarUSMService`（`ICarProperty.Stub`）—— 转发至 `CarPropertyService`（`CAR_VENDOR_EXTENSION`，`normal`）；**更关键的是其 `init()` 通过 `SettingSyncService` 将 61 个 CAN RX USM 属性实时镜像写入 `Settings.System`（`GROUP_SYSTEM = 3`）**，普通 App 零权限直读即可！
   - `"extended__tpmessage"` → `com.humaxdigital.car.CarTPMessageService`（`ICarTPMessage.Stub`）—— **无任何权限检查**，且其写仪表方法异步 `post` 到 `HandlerThread("tpMessage-thread")`（以 system UID 调 `CarPropertyService.setProperty`），属于高危无鉴权写通道；**只读 SDK 严禁调用**。
3. **其余 6 大扩展管理器是客户端包装类**：`CarSystemManager`（`"_system"`）、`CarTMSManager`（`"_tms"`）、`CarCameraManager`（`"_camera"`）、`CarClusterManager`（`"_cluster"`）、`CarDiagManager`（`"_diag"`）、`CarBLEManager`（`"_ble"`）以及 `CarNaviManagerEx`（`"car_navigation_service"`）在服务端**没有独立 Binder**。`CarEx.getCustomCarServiceOrNull()` 返回客户端本地占位 `NonServiceDefaultBinder`，直接将连接阶段缓存的 `CarPropertyManager` 注入各 Manager。

### 1.2 重点服务逐项核查结论

| 管理器 / 服务 | 服务名常量 | 真实实现与鉴权 | 只读可用性结论 |
|---|---|---|---|
| **`CarAudioManagerEx`**（重大额外发现） | `Car.AUDIO_SERVICE` (`"audio"` via `CarEx`) / `ICar("extended_audio")` | `CarAudioServiceEx`，**零权限检查** | **强烈推荐接入**：`getCurrentAudioMode()`（精确 0..21 音源枚举）、`getAudioMuteStatus(0..8)`、`getAudioMutePathStatus(0..3)`、`getPowerStatus()`、`getFactoryStatus()` |
| **`CarSystemManager`** | `CarEx.SYSTEM_SERVICE` (`"_system"`) | 客户端包装 `CarPropertyManager`；`getCurrentPowerState()` 读 `0x2140a020`、`getLastPowerState()` 读 `0x2140a021`（HAL 侧 `Oem_power` + `vendor.curPowerState`/`vendor.lastPowerState` 维护） | `getCurrentPowerState()`、`getLastPowerState()`、`getDAMPType()`、`getWirelessChargeStatus()`、`getICANVersionFromMicom/VHAL()`、`getMCANVersionFromMicom/VHAL()` 均仅需 `CAR_VENDOR_EXTENSION`（`normal`）；**`getEngineRPM()`（`0x11600305`）需 `CAR_ENGINE_DETAILED`（`signature\|privileged`）不可调**；`getSystemSN()`/`getSystemPINCode()` 属设备隐私不接入；`registerCallback` 需传 `CarPropertyFilter` 排除 `0x11600305` |
| **`CarTMSManager`** | `CarEx.TMS_SERVICE` (`"_tms"`) | 17 个状态 getter 直接读 `SystemProperties`（`vendor_default_prop`/`default_prop`，SELinux 对 `untrusted_app_28_0` 放行！）；`isUserSwitching()` 读 `Settings.Global`；`registerCallback` 订阅 `0x2170a004`（`CAR_VENDOR_EXTENSION` `normal`） | **重要踩坑**：`getNaviGPSValue()` 与 `getNaviDistTimeLeftValue()` **只返回进程内本地字段，不跨进程读取地图！** 跨进程读导航剩距/时间改监听广播 `com.hkmc.telematics.gis.action.NAVI_GPS_CHANGED` 或 `com.humaxdigital.automotive.bluelink.SET_DISTANCE`；`getNetworkStatus()` 需先 `registerCallback(CarTMSEventListener)` 等待 `APP_TMS_MODEM_LIVE_SIGNAL_1SEC` 推送。固件拼写坑：`vender.humax.bluelink.activate.force`（`vender`） |
| **`CarUSMManager`** | `CarEx.USM_SERVICE` (`"_usm"`) | `CarUSMService` → `CarPropertyService`（`normal`）+ 自动同步 61 项 CAN RX 到 `Settings.System` | 推荐零权限直读 `Settings.System` 的 61 项同步 USM 键（ADAS/氛围灯/驾驶模式/仪表主题/单位） |
| **`CarCameraManager`** / **`CarClusterManager`** / **`CarDiagManager`** / **`CarBLEManager`** | `"_camera"` / `"_cluster"` / `"_diag"` / `"_ble"` | 客户端包装 `CarPropertyManager`（均为 `0x2xxxxxxx` 厂商段） | 仅需 `CAR_VENDOR_EXTENSION`（`normal`）；只读 SDK 仅允许 `get*`/`registerCallback`，严禁调用命令发送方法 |
| **`CarDrivingStateManager`**（标准） | `Car.CAR_DRIVING_STATE_SERVICE` (`"drivingstate"`) | `ICarImpl` 查 `CAR_DRIVING_STATE`（**本固件为 `normal`**），服务内部无额外鉴权；服务以 system UID 订阅车速/挡位/手刹 | **强烈推荐接入**：只需 `normal` 权限，**无需 `CAR_SPEED` 运行时弹窗授权**即可直接获取 `PARKED(0)` / `IDLING(1)` / `MOVING(2)` |
| **`CarUxRestrictionsManager`**（标准） | `Car.CAR_UX_RESTRICTION_SERVICE` (`"uxrestriction"`) | `ICarImpl` 与服务内部**均无权限检查** | **强烈推荐接入**：零权限读取 `getCurrentUxRestrictions()`（行车防分心状态与位掩码）与注册监听 |
| **`CarAudioManager`**（标准） | `Car.AUDIO_SERVICE` (`"audio"`) | `CarAudioService`：音量组读写查 `CAR_CONTROL_AUDIO_VOLUME`（**本固件为 `normal`**）；`getExternalSources()`/`createAudioPatch()` 查 `CAR_CONTROL_AUDIO_SETTINGS`（`signature\|privileged`） | **推荐接入**：声明 `CAR_CONTROL_AUDIO_VOLUME`（`normal`）可读取全 15 个音量组实时音量并注册 `registerVolumeCallback` |
| **`CarInfoManager`**（标准） | `Car.INFO_SERVICE` (`"info"`) | 经 `CarPropertyService` 查 `CAR_INFO`（**本固件为 `normal`**）；`getVehicleId()` 硬编码返回 `""` | 可接入（需声明 `CAR_INFO`），但需兼容 HAL 未填充时返回 `null`/`0`；注意 `CarInfoManagerEx.getVIN()` 需 `CAR_IDENTIFICATION`（`signature\|privileged`）不可调且属隐私 |
| **`CarSensorManager`**（标准） | `Car.SENSOR_SERVICE` (`"sensor"`) | 经 `CarPropertyService` 按底层属性分别鉴权 | `normal` 可直读：挡位/手刹/点火/夜间/车外温度/油箱盖/充电口；`dangerous`：`CAR_SPEED`/`FUEL_LEVEL`/`EV_BATTERY_LEVEL`；`signature\|privileged` 不可调：RPM/里程/ABS/TCS/机油 |
| **`CarDiagnosticManager`**（补查） | `Car.DIAGNOSTIC_SERVICE` (`"diagnostic"`) | 需 `CAR_DIAGNOSTICS`（`signature\|privileged`），且 `VehicleHalEx` 已替换为 `FakeDiagnosticHalService` 空壳 | 不可接入 |

---

## 二、厂商私有广播审计（修复原 `广播逐方法.csv` 盲区）

全量扫描 123 个原厂 APK + framework（220 文件 / 251 DEX 单元 + 全部 Manifest）共检出 **567 条**厂商命名空间广播 Action（`com.humaxdigital.*` 399、`com.baidu.*` 83、`com.hkmc.*` 50、`android.extension.*` 28、`com.android.car.*` 7）。

> **关键权限机制**：`protected-broadcast`（共 177 条）**只限制非系统 App 发送（`sendBroadcast`），不限制被动接收（`registerReceiver`）**。只要发送方未传 `receiverPermission`，普通未授权第三方 App 即可零权限被动监听！共筛选出 **325 条**可被动监听广播，以下为最适合 `v0.2.0` 的高价值只读事件：

| 类别 | 广播 Action | 携带 Extra 键与语义 |
|---|---|---|
| **电源 / 关机** | `com.humaxdigital.automotive.ACTION_POWER_STATE` | `power_state` (`int`: `4=POWER_OFF`, `5=AV_OFF`, `6=NORMAL`, `7=DELAY`) |
| **倒车 / 全景摄像头** | `com.humaxdigital.automotive.camera.ACTION_CAM_STARTED` | `CAM_DISPLAY_MODE` |
| **倒车 / 全景摄像头** | `com.humaxdigital.automotive.camera.ACTION_CAM_STOPED` | 无（**注意固件拼写为单 P `STOPED`**） |
| **倒车 / 全景摄像头** | `com.humaxdigital.dn8c.ACTION_NOTIFY_SVM_CAMERA_GEAR_CHANGED` | SVM 全景倒车挡位变化通知 |
| **全媒体音源切换** | `com.humaxdigital.dn8c.ACTION_NOW_PLAYING_CHANGED` | `now_playing`（Radio/USB/MyMusic/BT/QQMusic/KaolaFM/Ximalaya 全部 7 个媒体源共同发送！） |
| **收音机频段/频率** | `com.humaxdigital.automotive.action.update_widget` | `extra_band`, `extra_frequency`, `status`（无需 `ACCESS_BROADCAST_RADIO` 权限即可被动读取收音机频率！） |
| **手机互联 CarLife** | `com.humaxdigital.automotive.carlife.CONNECTED` / `PROJECTED` / `ROUTED` | `isConnected`, `isProjected`, `status` |
| **语音助手 VR** | `com.humaxdigital.automotive.ACTION_VR_SHOWED` / `ACTION_VR_DISMISS` | 语音识别弹窗起止状态 |
| **用户档案切换** | `com.humaxdigital.automotive.app.USERPROFILE.CHANGE_USER_DB_FINISH_EVENT` | `android.intent.extra.user_handle` |
| **蓝牙通话状态** | `com.humaxdigital.automotive.btphone.response_call_status` / `com.android.car.dialer.call_disconnected` | `status` |
| **导航引导与剩距** | `com.humaxdigital.automotive.mapauto.ROUTED` / `com.humaxdigital.automotive.bluelink.SET_DISTANCE` / `com.hkmc.telematics.gis.action.NAVI_GPS_CHANGED` | `status`；`distance_left`/`distance_unit`/`time_left`/`time_unit`；`DestDistance`/`DestRemainTime`（**注意忽略经纬度 Extra 避免隐私采集**） |
| **天气与空气质量** | `com.hkmc.intent.action.weather_update` / `com.humaxdigital.automotive.baiduadapterservice.ACTION.weather_update` | `com.hkmc.extras.weather.{current_temperature,max_temperature,min_temperature,air_quality,air_quality_level}` |
| **屏幕与紧急呼叫** | `com.humaxdigital.dn8c.ACTION_DIM_STATUS_CHANGED` / `ACTION_SCREENSAVER_OFF` / `com.humaxdigital.automotive.bluelink.{call_start,call_end,sos_call_start,sos_call_end}` | 暗屏/屏保退出/Bluelink 与 SOS 呼叫状态 |

---

## 三、`Settings` 与 `SystemProperties` 厂商键审计（含 SELinux 核验与 v0.1.1 纠错）

### 3.1 `HKCar-Inspector v0.1.1` 已有 7 键的重大纠错

`v0.1.1` (`Reader.java`) 目前统一从 `Settings.Global` 读取 7 个键，静态复核发现其中 **2 个键的表名错误**：
- `android.extension.car.USM_CLU_THEME` → **实际在 `Settings.System`**（由 `CarUSMService` 经 `GROUP_SYSTEM=3` 写入）
- `com.humaxdigital.automotive.setup.USM_CLU_THEME` → **实际在 `Settings.System`**
- 其余 5 个键（`CAM_AHD_VIEWMODE`, `CAM_SVM_VIEWMODE`, `CAMERA_TYPE`, `RADIO_HAS_AUDIO_FOCUS`, `LAST_MEDIA_MODE`）确在 `Settings.Global`。

### 3.2 `SystemProperties` 的 SELinux 真实可读性边界（基于 `plat_sepolicy.cil` + `vendor_sepolicy.cil`）

- **`HKCar-Inspector` 必须维持 `targetSdkVersion = 28`**（归入 `untrusted_app_28_0` 域，获得完整的 `ioctl read getattr lock map open` 权限；`untrusted_app_27` 缺少 `map` 权限！）。
- **SELinux 允许 `untrusted_app_28_0` 直读的属性标签**：
  - `core_property_type`（含 `default_prop`, `system_prop`, `audio_prop`, `fingerprint_prop` 等，`plat_sepolicy.cil:5299`）
  - `exported_default_prop` / `exported2_default_prop` / `exported3_default_prop`（`plat_sepolicy.cil:5323-5353`）
  - **`vendor_default_prop`**（`vendor_sepolicy.cil:2103` → **放行全部 `vendor.humax.*`, `persist.vendor.humax.*`, `vendor.version.modem`, `vendor.bluetooth.fw.version`！**）
  - `tcc_prop`、`vendor_tcc_prop`（`vendor_sepolicy.cil:2101-2102`）
- **SELinux 拒绝 `untrusted_app_28_0` 直读的属性标签（切勿在 v0.2.0 中直接 `SystemProperties.get`）**：
  - **`vendor_vehicle_prop`**：`vendor.curPowerState`, `vendor.lastPowerState`, `vendor.damp.type`, `vendor.version.micom`, `vendor.version.micom.swType`, `vendor.version.hardware`, `vendor.version.a7s`, `vendor.lcd.power`, `vendor.vhal.*` → **替代方案**：电源态读 `Settings.Global["android.extension.car.POWER_STATE"]` 或 `CarAudioManagerEx.getPowerStatus()`；MCU 版本读 **`Settings.System["com.humaxdigital.automotive.setup.SW_MICOM_VERSION"]`**；功放类型读 `Settings.Global["com.humaxdigital.automotive.setup.SUPPORT_DAMP"]` 或 `CarSystemManager.getDAMPType()`！
  - `vendor_gps_prop`（`ro.kernel.android.gps`, `persist.sys.config.gps*`）、`vendor_modem_prop`（`persist.modem.*`）、`vendor_usb_prop`（`vendor.usb.*`）、`vendor_car_prop`、`vendor_display_prop`、`vendor_audio_prop`（仅 `untrusted_app_25/27` 有规则，`28_0` 无规则）。

---

## 四、硬件外设与物理按键布局审计

1. **方向盘与中控物理按键（15 颗硬键）**：
   - `/vendor/usr/keylayout/` 目录**不存在**；车规物理硬键不走 Linux evdev `.kl`，而是经 **MICOM → VHAL `HW_KEY_INPUT (0x11410a10)` → `CarInputService` → `CarMainService/GlobalKeyHandlingService` → `GlobalKeyBroadcater`**。
   - `KeyConstraints.mAllKeyCodes` 精确定义全部 **15 个物理 KeyCode**：`3(HOME)`, `5(CALL)`, `6(ENDCALL)`, `24(VOLUME_UP)`, `25(VOLUME_DOWN)`, `26(POWER)`, `91(MUTE)`, `110(BUTTON_MODE/SWMB)`, `164(VOLUME_MUTE)`, `165(INFO/自定义★键)`, `166(CHANNEL_UP)`, `167(CHANNEL_DOWN)`, `231(VOICE_ASSIST/VR)`, `274(MEDIA_STEP_FORWARD/TUNE顺时针)`, `275(MEDIA_STEP_BACKWARD/TUNE逆时针)`。
   - **普通 App 零权限被动监听方案**：在 Manifest 注册 `<receiver>` 监听 `android.intent.action.GLOBAL_BUTTON` 并附带 `<meta-data android:name="com.humaxdigital.metadata.GLOBAL_KEYS" android:resource="@xml/global_keys"/>`（`<global_keys version="1"><key keyCode="..." priority="0" skipDefaultAction="false" stopPropagationSince="false"/></global_keys>`），`GlobalKeyBroadcater.java:75` 发广播时 `receiverPermission == null`！
2. **硬件传感器（IMU / 陀螺仪 / 加速度计）为空壳**：
   - `/vendor/manifest.xml` **无 `android.hardware.sensors` HAL**，`/vendor/bin/hw/` 无 sensors 服务，`/vendor/lib/hw/` 无 `sensors.*.so`。
   - **踩坑预警**：`/vendor/etc/permissions/handheld_core_hardware.xml` 照搬 AOSP 手机模板声明了 `android.hardware.sensor.accelerometer` 和 `android.hardware.sensor.compass`，导致 `hasSystemFeature()` 返回 `true`，但实际 `SensorManager.getSensorList(TYPE_ALL)` **为空**。
3. **GNSS（和芯星通 Unicore UM220）**：
   - 真实部署 `android.hardware.gnss@1.0-service` + `gps.default.so`（串口 `/dev/ttyAMA2`），支持 GPS/BDS/NMEA/XTRA。
   - 普通 App 申请 `ACCESS_FINE_LOCATION`（`dangerous`）后，可通过标准 `LocationManager` + `GnssStatus.Callback` + `OnNmeaMessageListener` 只读卫星数、信噪比、定位态、海拔与速度（**只读信号台应脱敏，不展示/落盘精确经纬度**）。
4. **Camera 与 EVS**：
   - `/vendor/manifest.xml` **无 `android.hardware.automotive.evs` HAL**（仅 system 留有空壳 `evs.manager`）。
   - 部署 `android.hardware.camera.provider@2.4-service`（`legacy/0`）+ `camera.tcc803x.so`（`/dev/video0`，`cameraId=0`，1280×720@20fps）。
   - 普通 App **严禁 `openCamera`**（以免抢占倒车影像硬件），仅使用零权限 **`CameraManager.AvailabilityCallback`** 叠加 `Settings.Global[CAMERA_IS_REARCAMON/CAMERA_IS_STARTED]` 与 `ACTION_CAM_STARTED/STOPED` 广播被动监测摄像头占用态。

---

## 五、给 `HKCar-Inspector v0.2.0` 的精确只读接入清单（直接可编码）

### 5.1 Manifest 新增权限（全为 `normal` 安装即授，零新增弹窗；另可选 `ACCESS_FINE_LOCATION` 供 GNSS 健康度）

```xml
<!-- 原有 8 个 android.car.permission.* 保持不变，新增以下 5 个本固件 protectionLevel="normal" 的只读权限 -->
<uses-permission android:name="android.car.permission.CAR_DRIVING_STATE" />
<uses-permission android:name="android.car.permission.CAR_CONTROL_AUDIO_VOLUME" />
<uses-permission android:name="android.car.permission.CAR_INFO" />
<uses-permission android:name="android.car.permission.CAR_EXTERIOR_ENVIRONMENT" />
<uses-permission android:name="android.car.permission.CONTROL_CAR_CLIMATE" />
<!-- 可选：用于 GNSS 卫星数/定位态监控（dangerous，需运行时授权） -->
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
```

### 5.2 Car / CarEx 服务只读接入项（精确类名、服务常量与方法）

1. **连接切换**：优先通过 `android.extension.car.CarEx.createCar(ctx, conn)` 连接（失败时降级 `android.car.Car.createCar(ctx, conn)`）。
2. **`CarUxRestrictionsManager`**（`Car.CAR_UX_RESTRICTION_SERVICE = "uxrestriction"`，**零权限**）：
   - `getCurrentUxRestrictions()` → `isRequiresDistractionOptimization()`, `getActiveRestrictions()`
   - `registerListener(OnUxRestrictionsChangedListener)`
3. **`CarDrivingStateManager`**（`Car.CAR_DRIVING_STATE_SERVICE = "drivingstate"`，`CAR_DRIVING_STATE` `normal`）：
   - `getCurrentDrivingState()` → `eventValue` (`-1=UNKNOWN, 0=PARKED, 1=IDLING, 2=MOVING`)
   - `registerListener(CarDrivingStateEventListener)`
4. **`CarAudioManagerEx`**（`CarEx.getCarManager("audio")`，**零权限**）：
   - `getCurrentAudioMode()` → `0=UNKNOWN, 1=FM, 2=AM, 3=USB, 4=ONLINEMUSIC, 5=BT_AUDIO, 6=BT_RING, 7=BT_CALL, 8=CARLIFE_MEDIA, 9=CARLIFE_NAVI, 10=CARLIFE_TTS, 11=BAIDU_MEDIA, 12=BAIDU_ALERT, 13=BAIDU_VR_TTS, 14=BAIDU_NAVI, 15=EMERGENCY_CALL, 16=ADVISOR_CALL, 17=BEEP, 18=WELCOME_SOUND, 19=SETUP_GUIDE, 20=MIC_CALL, 21=MIC_VR`
   - `getAudioMuteStatus(int muteId)`（`0..8`: User/AV/TOD/Theft/Pwr/ModeChg/UserChg/ForcedMedia/Mic）
   - `getAudioMutePathStatus(int pathId)`（`0..3`: Media/Phone/Navi/Beep）
   - `getPowerStatus()`、`getFactoryStatus()`
5. **`CarAudioManager`**（`Car.AUDIO_SERVICE = "audio"`，`CAR_CONTROL_AUDIO_VOLUME` `normal`）：
   - `getVolumeGroupCount()`、`getGroupVolume(gid)`、`getGroupMinVolume(gid)`、`getGroupMaxVolume(gid)`、`registerVolumeCallback(...)`
6. **`CarSystemManager`**（`CarEx.SYSTEM_SERVICE = "_system"`，`CAR_VENDOR_EXTENSION` `normal`）：
   - `getCurrentPowerState()`、`getLastPowerState()`、`getDAMPType()`、`getWirelessChargeStatus()`
   - `getICANVersionFromVHAL()`、`getICANVersionFromMicom()`、`getMCANVersionFromVHAL()`、`getMCANVersionFromMicom()`
   - **禁止调用**：`getEngineRPM()`（无权限）、`getSystemSN()` / `getSystemPINCode()`（隐私）、所有 `set*`/`request*` 写方法。
7. **`CarInfoManager`**（`Car.INFO_SERVICE = "info"`，`CAR_INFO` `normal`）：
   - `getManufacturer()`、`getModel()`、`getModelYear()`、`getFuelCapacity()`、`getFuelTypes()`、`getEvBatteryCapacity()`、`getEvConnectorTypes()`（注意容错 `null`/`0`）。
8. **`CarTMSManager`**（`CarEx.TMS_SERVICE = "_tms"`，`CAR_VENDOR_EXTENSION` `normal` + SELinux 放行属性）：
   - `getActivationStatus()`、`getACNStatus()`、`getSOSStatus()`、`getPOIStatus()`、`getVCCStatus()`、`getImmobilizationStatus()`、`getSlowdownStatus()`、`getStolenrecoveryStatus()`、`isUserSwitching()`
   - 注册 `registerCallback(CarTMSEventListener)` 后调用 `getNetworkStatus()`。

### 5.3 `Settings.Global` + `Settings.System` 精准只读键（零权限 + `ContentObserver` 实时监听）

- **`Settings.Global`（核心 P0 键，20 项）**：
  - 保留 v0.1.1 有效的 5 键：`android.extension.car.CAMERA_TYPE`, `android.extension.car.CAM_AHD_VIEWMODE`, `android.extension.car.CAM_SVM_VIEWMODE`, `android.extension.car.LAST_MEDIA_MODE`, `android.extension.car.RADIO_HAS_AUDIO_FOCUS`
  - **新增 P0 实时状态键**：`android.extension.car.POWER_STATE`, `android.extension.car.AV_MODE`, `android.extension.car.DRIVING_RESTRICTION`, `android.extension.car.CAMERA_IS_REARCAMON`, `android.extension.car.CAMERA_IS_STARTED`, `android.extension.car.BT_CALL_STATE`, `android.extension.car.IS_SUPPORT_ADAS`, `android.extension.car.USERPROFILE_LAST_DRIVER`, `android.extension.car.USERPROFILE_USER_SWITCHING_START_FINISH`, `android.extension.car.FACTORY_STATUS`, `com.humaxdigital.automotive.setup.SUPPORT_DAMP`, `com.humaxdigital.automotive.systemui.statusbar.ClimateType`, `com.humaxdigital.userprofile.IGNITION_STATE_ALL`, `com.humaxdigital.dn8c.KEY_IS_HOME_SCREEN`, `android.car.VOLUME_GROUP/<0..14>`
- **`Settings.System`（修复 v0.1.1 表名错误 + 核心 P0 键）**：
  - **修复 v0.1.1 错表键**：`android.extension.car.USM_CLU_THEME`, `com.humaxdigital.automotive.setup.USM_CLU_THEME`
  - **新增高价值状态/版本键**：`com.humaxdigital.automotive.setup.SW_MICOM_VERSION`, `com.humaxdigital.automotive.setup.IGN_STATUS`, `com.humaxdigital.automotive.setup.USB_INSERT_STATE`, `com.humaxdigital.automotive.setup.DRIVE_MODE_STATUS`, `android.extension.car.CARLIFE_CONNECTION_STATUS_ON`, `android.extension.car.CARLIFE_CONNECTION_MODE`, `android.extension.car.DISPLAY_MODE_TYPE`, `android.extension.car.DISPLAY_BRIGHTNESS_DAYLIGHT`, `android.extension.car.DISPLAY_BRIGHTNESS_NIGHT`, `android.extension.car.SOUND_DAMP_TYPE`, `android.extension.car.SOUND_QUIET_MODE_ON`
  - **61 项 `CarUSMService` CAN RX 同步键**（全表见 [vendor_settings_props.csv](vendor_settings_props.csv)），重点包括：`USM_LFA`, `USM_HIGHWAY_DRIVING_ASSIST`, `USM_FCA`, `USM_LDW_LKA`, `USM_BCW`, `USM_BCA`, `USM_DAW`, `USM_SCC_RESPONSIVENESS`, `USM_DRIVE_MODE_POWERTRAIN`, `USM_DRIVE_MODE_STEERING`, `USM_MOOD_LAMP_BRIGHT`, `USM_AMBIENT_LIGHT_COLOR_{RED,GREEN,BLUE}`, `USM_WPC`, `USM_RHEOSTAT_LEVEL`, `USM_WASHER_FLUID`, `USM_TEMPERATURE_UNIT`, `USM_FUEL_ECONOMY_UNIT_KM`, `USM_TIRE_PRESSURE_UNIT`, `USM_EV_*`

### 5.4 `SystemProperties` 精准只读键（全部经 SELinux `untrusted_app_28_0` 放行，非隐私）

- **机型/版本/U03 配置分支识别**：`ro.boot.system_id`（`android.extension.car.util.SystemProperties` 格式化为 `XXXX.XXXX`）、`ro.product.model`、`ro.product.vendor.device`、`ro.product.device`、`ro.product.brand`、`ro.board.platform`、`ro.build.display.id`、`ro.build.version.incremental`、`ro.build.date`、`ro.build.type`、`vendor.humax.car.name`、`vendor.version.modem`、`vendor.bluetooth.fw.version`、`boot.car_service_created`
- **音频与静音实时状态**：`audio.current.source`、`audio.loss.source`、`audio.mute.muteIdStatus`、`audio.mute.mutePathStatus`
- **Bluelink / 车联网安全态**：`persist.vendor.humax.bluelink.activate.status`、`persist.vendor.humax.bluelink.activate.last`、`vender.humax.bluelink.activate.force`（注意拼写 `vender`）、`vendor.humax.modem.reg.state`、`vendor.humax.bluelink.modem.{acn,sos,poi,vcc}`、`persist.vendor.humax.bluelink.modem.{immobilization,slowdown,stolenrecovery}`、`persist.vendor.humax.debug`

### 5.5 被动广播监听集（零权限 `registerReceiver`）

- **P0 必接（13 条）**：
  - `com.humaxdigital.automotive.ACTION_POWER_STATE` (`power_state`)
  - `com.humaxdigital.automotive.camera.ACTION_CAM_STARTED` (`CAM_DISPLAY_MODE`) / `com.humaxdigital.automotive.camera.ACTION_CAM_STOPED`
  - `com.humaxdigital.dn8c.ACTION_NOTIFY_SVM_CAMERA_GEAR_CHANGED`
  - `com.humaxdigital.dn8c.ACTION_NOW_PLAYING_CHANGED` (`now_playing`)
  - `com.humaxdigital.automotive.action.update_widget` (`extra_band`, `extra_frequency`, `status`)
  - `com.humaxdigital.automotive.carlife.CONNECTED` (`isConnected`) / `PROJECTED` (`isProjected`)
  - `com.humaxdigital.automotive.ACTION_VR_SHOWED` / `ACTION_VR_DISMISS`
  - `com.humaxdigital.automotive.app.USERPROFILE.CHANGE_USER_DB_FINISH_EVENT` (`android.intent.extra.user_handle`)
  - `com.humaxdigital.automotive.btphone.response_call_status` (`status`)
  - `com.humaxdigital.automotive.mapauto.ROUTED` (`status`)
- **P1 推荐（按需，含脱敏）**：`com.humaxdigital.automotive.bluelink.SET_DISTANCE`、`com.hkmc.intent.action.weather_update`、`com.hkmc.telematics.gis.action.NAVI_GPS_CHANGED`（仅取剩距/剩时，丢弃经纬度）、`com.humaxdigital.dn8c.ACTION_DIM_STATUS_CHANGED`、`com.humaxdigital.dn8c.ACTION_SCREENSAVER_OFF`、`com.humaxdigital.automotive.bluelink.{call_start,call_end,sos_call_start,sos_call_end}`
- **物理硬键可选监听**：静态 `<receiver>` 监听 `android.intent.action.GLOBAL_BUTTON` + `com.humaxdigital.metadata.GLOBAL_KEYS`（`skipDefaultAction="false"`，被动计数不拦截原车功能）。

---

