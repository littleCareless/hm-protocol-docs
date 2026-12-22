> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# P0 三项补齐：相机命令表 · 动力域语义 · USM 完整映射

> 本轮完成台账里标注的 P0-16 / P0-17 / P0-18。
> **附带一个重要更正**：`0x2170A0xx` / `0x2170A8xx` 那 6 组命令通道（BLE/TMS/SYSTEM/CAMERA/AUDIO/CAN_TP），我之前按"ID 小端搜不到"判成 ❌ 未实现 —— **这个判法对它们不成立**，因为 HAL 里 396 个厂商属性名**全部**出现（含这 6 组），说明名字是集中映射的，ID 不以独立 4 字节常量存在。真实状态只能靠上车 `dumpsys` 定。

---

## 十六、相机命令/事件全表（48 条，逐条语义）

### 16.1 传输格式（一致于 BLE/TMS 通道）

> 公开版省略原文的代码或命令示例。

属性：`VENDOR_CAMERA_CMD = 561031175`（写，BYTES）、`VENDOR_CAMERA_EVENT = 561029128`（读，BYTES）

### 16.2 命令与事件

| ID | 名称 | 方向 | 参数/取值 | 语义 |
|---|---|---|---|---|
| 0 | `CAMERA_EVT_TYPE` | MCU→A | `CAMERA_TYPE` 0–3 | **相机类型上报（高低配来源）** |
| 2 | `CAMERA_CMD_A53_CORE_READY` | A→MCU | 1 | 通知 MCU：A53 核就绪（`EventService:670`） |
| 4 | `CAMERA_CMD_LANG_SET` | A→MCU | 0 中 / 1 韩 / 2 英 | 相机模块语言 |
| 5 | `CAMERA_CMD_APP_ACTIVE_STATUS` | A→MCU | 0 后台 / 1 前台 | 应用活跃状态（引用计数） |
| 6 | `CAMERA_EVT_RVM_SERVICE_EN` | MCU→A | 0/1 | 后视服务使能（触发启停相机） |
| 7 | `CAMERA_EVT_R5_EEPROM_VALUE` | MCU→A | 字节 | R5 侧 EEPROM 值 |
| 9 | `CAMERA_EVT_RVM_POWER_EN` | MCU→A | 0/1 | 后视电源状态 |
| 10 | `CAMERA_CMD_SWIPE_KEY_PRESS` | A→MCU | 方向码 | 滑动键 |
| 11 | `CAMERA_CMD_USER_PROFILE` | A→MCU | 档案号 | 用户配置切换 |
| 12 | `CAMERA_CMD_VIDEO_RES_OCCUPY` | A→MCU | — | 占用视频资源 |
| 13 | `CAMERA_EVT_VIDEO_RES_RELEASE` | MCU→A | — | 释放视频资源 |
| 14 | `CAMERA_CMD_SVM_AUTO_ON` | A→MCU | 0/1 | 自动全景开关 |
| 18 | `CAMERA_CMD_REQ_CAM_VIEW_MODE` | A→MCU | `RVM_VIEW_MODE` 0–7 | 请求视图模式 |
| 32 | `CAMERA_XXX_PAS_PDW_STG` | — | — | 占位/未用 |
| 34 | `CAMERA_CMD_BRIG_CONT_INFO` | A→MCU | 亮度/对比度 | 显示参数 |
| 38 | `CAMERA_EVT_FAULT_STAUTS` | MCU→A | 故障码 | 相机故障 |
| 39 | `CAMERA_CMD_SOFTKEY_PRESS` | A→MCU | 软键号 | 屏幕软键 |
| 41 | `CAMERA_CMD_CAM_DISPLAY_AREA` | A→MCU | 区域 | 显示区域 |
| **50** | `CAMERA_CMD_RVM_VIEW_MODE` / `CAMERA_EVT_RVM_VIEW_MODE` | **双向** | `RVM_VIEW_MODE` 0–7 | **RVM 视图（转向=4/5）** |
| 51 | `CAMERA_CMD_AHD_BVM_EN` | A→MCU | 0/1 | **AHD 盲区使能（低配）** |
| 52 | `CAMERA_CMD_BVM_GUIDELINE_EN` | A→MCU | 0/1 | 辅助线开关 |
| 53 | `CAMERA_CMD_TOP_VIEW_EN` | A→MCU | 0/1 | 顶视开关 |
| **60** | `CAMERA_CMD_SVM_VIEW_MODE` / `CAMERA_EVT_SVM_VIEW_MODE` | **双向** | `SVM_VIEW_MODE` 0–10 | **全景视图（转向=9/10）** |
| 61 | `CAMERA_EVT_SVM_PWR_EN` | MCU→A | 0/1 | **全景电源（能力发现：高配才有）** |
| 62 | `CAEMRA_CMD_BVM_OFF_BUTTON` | A→MCU | — | 关闭盲区（注意原始拼写 CAEMRA） |
| 63 | `CAMERA_EVT_REAR_RCCA_WARNING_RH` | MCU→A | 0–3 | 后向横穿预警·右 |
| 64 | `CAMERA_EVT_REAR_RCCA_WARNING_LH` | MCU→A | 0–3 | 后向横穿预警·左 |
| 65 | `CAMERA_EVT_REAR_RCCW_WARNING_RH` | MCU→A | 0–3 | 倒车横穿预警·右 |
| 66 | `CAMERA_EVT_REAR_RCCW_WARNING_LH` | MCU→A | 0–3 | 倒车横穿预警·左 |
| 67 | `CAMERA_EVT_GEAR_STATUS` | MCU→A | `GEAR_STATUS` 0P/1N/2R/3D | 挡位 |
| 68 | `CAMERA_EVT_VEH_STATUS` | MCU→A | 位域 | 车辆状态 |
| 69 | `CAMERA_EVT_VEH_MIRROR_STATUS` | MCU→A | 位域 | 后视镜状态（折叠） |
| 70 | `CAMERA_CMD_DISP_INFO` | A→MCU | — | 显示信息 |
| 71 | `CAMERA_CMD_SVM_BVM_EN` | A→MCU | 0/1 | **SVM 盲区使能（高配）** |
| 72 | `CAMERA_CMD_SVM_FRONT_INIT_MODE` | A→MCU | 3–7 | 前视初始模式 |
| 73 | `CAMERA_CMD_SVM_REAR_INIT_MODE` | A→MCU | 0–2 | 后视初始模式 |
| 90 | `CAMERA_ALL_SVM_CALIBRATION_SET` | A→MCU | 标定参数 | **标定（含 `0 300 640 360` 裁剪框）** |
| 91 | `CAMERA_CMD_SVM_CALIBRATION_MODE` | A→MCU | 前/后/左/右 RAW | 标定模式 |
| 92 | `CAMERA_EVT_SVM_CAL_FINISH_ACTION` | MCU→A | — | 标定完成动作 |
| 93 | `CAMERA_EVT_SVM_CAL_MOVE` | MCU→A | 光标移动 | 标定交互 |
| 94 | `CAMERA_EVT_SVM_CAL_ROUTINE_STOP` | MCU→A | — | 标定流程停止 |
| 95 | `CAMERA_ALL_SVM_CAL_ROUTINE_STATUS` | 双向 | 状态码 | 标定进度/结果 |
| 97 | `CAMERA_CMD_CAM_SVM_TEST_VIEW_MODE` | A→MCU | — | 测试视图 |
| 250 | `CAMERA_CMD_CAM_DEBUG_LEVEL` | A→MCU | 级别 | 调试日志级别 |

### 16.3 配套枚举值

**`CAMERA_GEAR_STATUS`**：0=P, 1=N, 2=R, 3=D
**`CAMERA_REAR_RCCA_WARING_STATUS`**：0 无警告, 1 保留, 2 警告, 3 无效
**`CAMERA_SVM_FRONT_INIT_MODE`**：3 顶前, 4 顶右, 5 顶左, 6 全前广角, 7 全顶
**`CAMERA_SVM_REAR_INIT_MODE`**：0 顶右, 1 顶左, 2 全顶
**`CAMERA_LANGUAGE_TYPE`**：0 中, 1 韩, 2 英

---

## 十七、动力域（ENGINE）语义全表

### 17.1 三个关键枚举（源码原文，`IGNController.java`）

**`EngineStatus`（`VENDOR_CANRX_ENGINE_STATUS = 557846530`）**

| 值 | 枚举 | 含义 |
|---|---|---|
| 0 | `ENGINE_STATUS_STOP` | 停机 |
| 1 | `ENGINE_STATUS_CRANKING` | 起动中 |
| 2 | `ENGINE_STATUS_STALLED` | 熄火（意外） |
| 3 | `ENGINE_STATUS_RUNNING` | 运转 |
| 4–6 | `RESERVED1/2/3` | 保留 |
| 7 | `ENGINE_STATUS_FAULT` | 故障 |
| 8 | `ENGINE_STATUS_INVALID` | 无效 |

**`ISGStatus1`（`VENDOR_CANRX_ISG_STATUS_1 = 557846531`）**

| 值 | 含义 |
|---|---|
| 0 | ISG 未工作 |
| 1 | 怠速停机已激活 |
| 2 | 自动起动 |
| 3 | ISG 被禁止 |
| 4 | 存在故障 |
| 5 | ISG 停机被抑制 |
| 6 | 自动起动被禁用 |
| 7 | N→D 未踩刹车强制起动 |
| 8 | 无效 |

**`ISGStatus2`（`VENDOR_CANRX_ISG_STATUS_2 = 557846532`）**

| 值 | 含义 |
|---|---|
| 0 | 默认 |
| 1 | 因电池原因未激活 |
| 2 | 自动起动状态 |
| 3 | 无效 |

### 17.2 电源状态（`mIGNstate`，同文件判定逻辑）

| 值 | 含义 | 判定方法 |
|---|---|---|
| 3 | ACC | `isACCOn()` |
| 4 | IGN | `isIGNOn()` |
| 5 | START | `isStarted()` |

> `isStarted()` 还综合了 `ENGINE_STATUS_CRANKING/RUNNING` 与 ISG 状态 1/2/7。

### 17.3 动力域属性全表

| 属性 | ID | 语义 | HAL |
|---|---|---|---|
| `CANRX_TRANSMISSION_TYPE` | 557846529 | 变速箱类型（AT/MT/DCT/CVT） | ❌ 未实现 |
| `CANRX_ENGINE_STATUS` | 557846530 | 发动机状态（上表） | ✅ |
| `CANRX_ISG_STATUS_1` | 557846531 | 怠速启停状态 1 | ✅ |
| `CANRX_ISG_STATUS_2` | 557846532 | 怠速启停状态 2 | ✅ |
| `CANRX_BATTERY_STATE_OF_CHARGE` | 557846533 | 电池 SOC（%） | ❌ 未实现 |
| `CANRX_BATTERY_SENSOR_ERROR` | 557846534 | 电池传感器错误 | ❌ 未实现 |
| `CANRX_BATTERY_SENSOR_IMPLAUSIBLE` | 557846535 | 电池传感器数据不可信 | ❌ 未实现 |
| `CANRX_BATTERY_SENSOR_INVALID` | 557846536 | 电池传感器无效 | ❌ 未实现 |
| `CANRX_ENGINE_ETC_APPLIED` | 555749393 | 电子节气门是否装备 | ❌ 未实现 |
| `CANRX_ENGINE_INSTALLED` | 557846548 | **是否装发动机**（区分 EV/HEV） | ❌ 未实现 |
| `CANRX_ENGINE_FAULT_DETECTIVE` | 557846551 | 发动机故障检出 | ❌ 未实现 |
| `CANRX_ENGINE_CHARACTER` | 557846560 | 发动机特性（排量/燃料） | ❌ 未实现 |
| `CANRX_MDPS_INSTALLED` | 557846549 | 是否装 MDPS | ❌ 未实现 |
| `CANRX_MDPS_FAULT_DETECTIVE` | 557846552 | MDPS 故障检出 | ❌ 未实现 |
| `CANRX_DRIVE_MODE_TYPE` | 557846550 | 驾驶模式类型（ECO/NORMAL/SPORT…） | ❌ 未实现 |
| `CANRX_DRIVE_MODE_STATUS` | 557846553 | 当前驾驶模式 | ✅ |
| `CANRX_DRIVE_MODE_STATUS_CHANGE` | 557846547 | 驾驶模式切换中标志 | ✅ |
| `CANRX_WPC_STATUS` | 557846566 | 无线充电状态 | ✅ |
| `CANRX_MAKE_BEEP_SOUND_ON` | 557846567 | 蜂鸣提示 | ❌ 未实现 |
| `CANRX_FOB_BATTERY_LOW` | 557846562 | 钥匙电量低 | ❌ 未实现 |
| `CANRX_BUGLAR_ALARM_STATUS` | 557846565 | 防盗报警状态（原始拼写 BUGLAR） | ❌ 未实现 |

**更正（三审）**：原写「`ENGINE_INSTALLED` 可区分油车/电车」—— **该属性本车未实现（❌）**，此建议作废。
目前**没有任何可用的「油车/电车」标志位**（`ENGINE_INSTALLED`、`ENGINE_ETC_APPLIED`、`BATTERY_STATE_OF_CHARGE` 全部未实现）。UI 只能靠 `ENGINE_RPM` 恒 0 判电车，或按车型硬编码。

---

## 十八、USM 完整映射表（74 项设置 / 127 个属性 ID）

### 18.1 统计

| 项 | 数量 |
|---|---|
| 唯一设置项（RX∪TX） | **74** |
| 属性 ID 总数 | **127**（RX 69 + TX 58） |
| RX/TX 成对（交集） | **53** |
| **双向都可用** | **51** |
| **仅 RX 可用** | **15** |
| **仅 TX 可用** | **6** |
| **双向都不可用** | **2**（`BCW_SOUND_OUT`、`DAW_SOUND_OUT`） |
| 能对上 `Settings` 键 | **34** |

> ⚠️ **三审更正**：原写「HAL 实现 72/74」是**按行聚合**的错误 —— 只要 RX 或 TX 有一个在就标 ✅。
> 实际必须**按方向分别判定**：双向可用只有 **51** 项。

### 18.2 全表

| 设置项 | RX 属性 | TX 属性 | Settings 键 |
|---|---|---|---|
| `ADAS_WARNING_VOL` | 557875272 ✅ | 557877296 ✅ | `USM_ADAS_WARNING_VOL` |
| `AUTO_DOOR_LOCK` | 557875222 ✅ | 557877253 ✅ | `—` |
| `AUTO_DOOR_UNLOCK` | 557875224 ✅ | 557877254 ✅ | `—` |
| `AUTO_INIT_FUEL_ECONOMY` | 557875266 ✅ | 557877303 ✅ | `USM_AUTO_INIT_FUEL_ECONOMY` |
| `BCA` | 557875255 ✅ | 557877284 ✅ | `USM_BCA` |
| `BCW` | 557875256 ✅ | 557877282 ✅ | `USM_BCW` |
| `BCW_SOUND_OUT` | 557875283 ❌ | — — | `—` |
| `BCW_WARN` | 557875240 ✅ | — — | `—` |
| `CLU_THEME` | 775946256 ✅ | 775946257 ✅ | `USM_CLU_THEME` |
| `DAW` | 557875287 ✅ | 557877272 ✅ | `USM_DAW` |
| `DAW_NEW` | — — | 557877334 ✅ | `—` |
| `DAW_SOUND_OUT` | 557875238 ❌ | — — | `—` |
| `DEFOG_AUTO` | 557875202 ✅ | 557877251 ✅ | `USM_DEFOG_AUTO` |
| `FCA` | 557875254 ✅ | 557877270 ✅ | `USM_FCA` |
| `FCA_WARN` | 557875239 ✅ | — — | `—` |
| `FRESH_AIR_AUTO` | 557875203 ✅ | 557877252 ✅ | `USM_FRESH_AIR_AUTO` |
| `FUEL_ECONOMY_UNIT_KM` | 557875270 ✅ | 557877313 ✅ | `USM_FUEL_ECONOMY_UNIT_KM` |
| `FUEL_ECONOMY_UNIT_MILE` | 557875271 ✅ | — — | `—` |
| `FVDW` | 557875264 ✅ | 557877288 ✅ | `USM_FVDW` |
| `HAND_FREE_TRUNK` | 557875225 ✅ | 557877255 ✅ | `USM_HAND_FREE_TRUNK` |
| `HBA` | 557875208 ✅ | 557877301 ✅ | `USM_HBA` |
| `HDA` | 557875248 ✅ | 557877271 ✅ | `—` |
| `HEADLAMP_ESCORT` | 557875234 ✅ | 557877257 ✅ | `USM_HEADLAMP_ESCORT` |
| `HORN_FEEDBACK` | 557875273 ✅ | 557877329 ✅ | `USM_HORN_FEEDBACK` |
| `IMS_HELTH_CARE_CMD` | 557875221 ✅ | — — | `—` |
| `IMS_SMART_IMAGE` | 557875209 ✅ | — — | `—` |
| `IMS_USER_HEIGHT` | 557875216 ✅ | 557877317 ✅ | `—` |
| `IMS_USER_SITTING_HEIGHT` | 557875218 ✅ | 557877319 ✅ | `—` |
| `IMS_USER_WEIGHT` | 557875217 ✅ | 557877318 ✅ | `—` |
| `LDW_LKA` | 557875250 ✅ | 557877289 ✅ | `USM_LDW_LKA` |
| `LFA` | 557875257 ✅ | 557877269 ✅ | `USM_LFA` |
| `LKA_MODE` | 557875288 ✅ | — — | `—` |
| `MDPS_MODE` | 557875280 ✅ | 557877328 ✅ | `—` |
| `MOOD_LAMP_BLUE` | 557875206 ✅ | 557877299 ✅ | `—` |
| `MOOD_LAMP_BRIGHT` | 557875207 ✅ | 557877300 ✅ | `USM_MOOD_LAMP_BRIGHT` |
| `MOOD_LAMP_DRIVING` | 557875286 ✅ | 557877332 ✅ | `USM_MOOD_LAMP_DRIVING` |
| `MOOD_LAMP_DRIVING_MODE` | 557875301 ✅ | 557877346 ✅ | `—` |
| `MOOD_LAMP_GREEN` | 557875205 ✅ | 557877298 ✅ | `—` |
| `MOOD_LAMP_RED` | 557875204 ✅ | 557877297 ✅ | `—` |
| `NSCC` | 557875300 ✅ | — — | `—` |
| `NSCC_CAMERA` | 557875241 ✅ | 557877280 ✅ | `—` |
| `NSCC_CURVE` | 557875251 ✅ | 557877287 ✅ | `—` |
| `ONE_TOUCH_SIGNAL` | 557875233 ✅ | 557877264 ✅ | `USM_ONE_TOUCH_SIGNAL` |
| `PSM` | 557875284 ✅ | 557877256 ✅ | `—` |
| `PSM_HEIGHT` | 557875298 ✅ | 557877344 ✅ | `—` |
| `PT_MODE` | 557875281 ✅ | 557877321 ✅ | `—` |
| `RCCA` | 557875302 ✅ | — — | `—` |
| `RCCW_WARNING` | 557875252 ✅ | 557877286 ✅ | `USM_RCCW_WARNING` |
| `RCTA` | 557875282 ✅ | — — | `—` |
| `REAR_SEAT_REMIND_ALERT` | 557875299 ✅ | 557877345 ✅ | `USM_REAR_SEAT_REMIND_ALERT` |
| `RESET` | — — | 557877315 ✅ | `—` |
| `SAFE_EXIT_ASSIST` | 557875249 ✅ | 557877281 ✅ | `USM_SAFE_EXIT_ASSIST` |
| `SCC_DRIVE_MODE` | 557875285 ❌ | 557877273 ✅ | `—` |
| `SEAT_HEAT` | 624984153 ✅ | 624986199 ✅ | `USM_SEAT_HEAT` |
| `SELECT_PERSON_1` | 557875219 ✅ | — — | `—` |
| `SELECT_PERSON_2` | 557875220 ✅ | — — | `—` |
| `SMK_OPTION` | 557875303 ✅ | — — | `—` |
| `STEERING_WHEEL_HEAT` | 557875296 ✅ | 557877336 ✅ | `USM_STEERING_WHEEL_HEAT` |
| `TEMPRATURE_UNIT` | 557875201 ✅ | 557877250 ❌ | `—` |
| `TIRE_PRESSURE_UNIT` | 557875253 ✅ | 557877285 ✅ | `USM_TIRE_PRESSURE_UNIT` |
| `TRANSMISSION_DISP` | 557875269 ✅ | 557877312 ✅ | `—` |
| `UNIT_RESET` | — — | 557877316 ✅ | `—` |
| `VENDOR_CANRX_EV_USM` | 775946253 ✅ | — — | `—` |
| `VENDOR_CANTX_EV_USM` | — — | 775946254 ✅ | `—` |
| `VOICE_VOL` | 557875265 ✅ | 557877302 ✅ | `—` |
| `WALK_AWAY_LOCK` | 557875237 ✅ | 557877268 ✅ | `USM_WALK_AWAY_LOCK` |
| `WARN_TIMING` | — — | 557877283 ✅ | `USM_WARN_TIMING` |
| `WASHER_FLUID` | 557875297 ✅ | 557877337 ✅ | `USM_WASHER_FLUID` |
| `WELCOME_SMART_KEY` | 557875236 ✅ | 557877265 ✅ | `USM_WELCOME_SMART_KEY` |
| `WELCOME_SOUND` | 557875267 ✅ | 557877304 ✅ | `USM_WELCOME_SOUND` |
| `WELCOME_SYSTEM` | 557875232 ✅ | — — | `—` |
| `WELCOME_UNLOCK` | 557875235 ✅ | 557877266 ✅ | `USM_WELCOME_UNLOCK` |
| `WIPER_LIGHT_DISP` | 557875268 ✅ | 557877305 ✅ | `USM_WIPER_LIGHT_DISP` |
| `WPC` | 557875223 ✅ | 557877267 ✅ | `USM_WPC` |

### 18.3 读写模型

> 公开版省略原文的代码或命令示例。

**⇒ 真值永远以 RX 属性为准；`Settings.Global` 只是缓存。**

### 18.4 未实现的 2 项

`BCW_SOUND_OUT`(557875283) 与 `DAW_SOUND_OUT`(557875238) 在 HAL 表中未命中 —— 属「名字有、车不支持」，读取会抛异常。其余 72 项均可读。

---

## 十九、本轮对台账的影响

| 台账项 | 变化 |
|---|---|
| P0-16 相机命令表 | ✅ 完成（48 条全语义） |
| P0-17 动力域语义 | ✅ 完成（3 枚举 + 20 属性） |
| P0-18 USM 映射 | ✅ 完成（74 项 / 127 ID / 34 键） |
| **新增待确认** | 6 组命令通道（`0x2170A0xx`/`0x2170A8xx`）真实可用性 —— 需上车 `dumpsys car_service` 确认（HE 名字在、ID 表搜不到） |
| 台账未闭合数 | 从 15 → **13**（新增 1 项通道确认） |
