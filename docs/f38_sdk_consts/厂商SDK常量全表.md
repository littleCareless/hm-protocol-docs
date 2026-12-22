> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 厂商 SDK 常量全表（739 条，带取值）

> 关键突破：`HumaxCarlife.apk` 内打包了**可反编译的完整厂商 SDK**
> （`android/extension/car/*.java`，19 个类、2387 行），
> 因此 `boot-android.extension.car.vdex` 里"只有名字没有值"的常量，这里**全部有值**。

## 一、来源与验证

| 项 | 值 |
|---|---|
| 源码位置 | `HumaxCarlife.apk` → `android/extension/car/`（19 个 java） |
| 与 framework 关系 | 同包同名类（`android.extension.car.*`），可直接对照 |
| 交叉验证 | `AUD_MODE_*`、`CLU_SERVICE_*`、`CARLIFE_*` 与既有文档一致 |

## 二、常量分布（739 条）

| 类 | 常量数 | 领域 |
|---|---|---|
| **`CarTMSManager`** | **194** | 车云事件（详见 `f37_tms`） |
| **`CarUSMManager`** | **128** | 用户设置记忆（USM 域接口） |
| **`CarBLEManager`** | **82** | BLE 数字钥匙 |
| `CarSystemManager` | 64 | 系统（电源/显示/升级） |
| `CarTpMessageManager` | 60 | TP 通道 |
| `CarCameraManager` | 47 | 摄像头/全景 |
| `CarClusterManager` | 42 | 仪表 |
| `CarAudioManagerEx` | 37 | 音频 |
| `CarHvacManagerEx` | 31 | 空调 |
| `CarCabinManagerEx` | 23 | 座舱（座椅/方向盘加热） |
| `CarNaviManagerEx` | 13 | 导航 |
| `CarEx` | 9 | 入口 |
| `CarSensorManagerEx` | 3 | 传感器 |
| **`CarDiagManager`** | **3** | 诊断 |
| `CarInfoManagerEx` | 1 | 车辆信息 |
| `ICarTPMessage` / `ICarAudioEx` | 2 | 接口常量 |

## 三、三个此前完全空白的域，现在有值了

### 3.1 `CarUSMManager`（128 条）—— USM 域的接口

USM 域此前只有 133 个属性清单（`f11_dictionary`），**没有任何接口说明**。
现在有了 128 个常量，说明 USM 是"按功能模块分组"的设置记忆（座椅/后视镜/空调/驾驶模式…）。

### 3.2 `CarBLEManager`（82 条）—— 数字钥匙

命令 + 事件 ID 全有值，可对应 `CMD_BLE_REQ_*` / `EVT_BLE_*`。

### 3.3 `CarDiagManager`（3 条）—— 诊断入口

只有 3 个常量，说明它是个**薄封装**（真正的诊断走 `f34` 的属性或 TMS 的 DTC 事件）。

## 四、与 `f36`（502 条字符串）的关系

| 来源 | 有无取值 | 用途 |
|---|---|---|
| `f36`（framework vdex 字符串） | ❌ 只有名字 | 确认"存在哪些常量" |
| **本文件（CarLife 内 SDK 源码）** | ✅ **有值** | 建立"名字 ↔ 数值"映射 |

⇒ 两者互补：`f36` 覆盖面更广（含 framework 私有常量），本文件**有值**。

## 五、完整清单

`sdk_constants.csv`：类 / 常量 / 值（739 行）。

## 六、下一步

| 优先 | 目标 |
|---|---|
| **P0** | `CarUSMManager` 128 条 → 补 USM 域接口文档 |
| **P0** | `CarBLEManager` 82 条 → 数字钥匙协议 |
| P1 | `CarCameraManager` 47 条 → 全景标定流程（配合 `f36` 的 CAM_CAL） |
| P1 | `CarClusterManager` 42 条 → 与 `f22` 仪表推送交叉验证 |
| P2 | `CarSystemManager` 64 条 → 电源/显示/升级 |
