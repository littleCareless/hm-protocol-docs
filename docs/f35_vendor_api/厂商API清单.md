> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 厂商 API 清单（framework 层，从 vdex 提取）

> 位置：`/system/framework/libhkmc.jar` 与 `android.extension.car.jar` **各只有 200 字节（桩）**，
> 真实实现在 **`boot-android.extension.car.vdex`（515 KB，cdex001 格式）**。

## 一、两个 framework vdex 的分工

| 文件 | 大小 | 内容 |
|---|---|---|
| `boot-android.extension.car.vdex` | 515 KB | **厂商扩展 API**（`android.extension.car.*`：20 个 Manager） |
| `boot.vdex` | — | **平台类**（含 `com.hkmc.cluster.NavigationCluster`） |

> 交叉验证：`updateTurnInfo/updateRouteInfo/updateTunnelInfo/updateCompass` 在本 vdex **0 命中**，
> 在 `boot.vdex` 命中 —— 与之前"仪表推送走平台类"的结论一致。

## 二、20 个 Manager 类（按字符串出现次数）

| 类 | 次数 | 领域 |
|---|---|---|
| `CarTMSManager` | 11 | 车联网/TMS |
| `CarPropertyManager` | 7 | 属性 |
| **`CarBLEManager`** | 7 | **BLE（新）** |
| `CarAudioManagerEx` | 6 | 音频 |
| `CarSensorManagerEx` | 5 | 传感器 |
| **`CarUSMManager`** | 4 | **用户设置记忆（新）** |
| `CarTpMessageManager` | 4 | TP 通道 |
| `CarSystemManager` | 4 | 系统 |
| `CarNaviManagerEx` | 4 | 导航 |
| `CarHvacManagerEx` | 4 | 空调 |
| **`CarDiagManager`** | 4 | **诊断（新）** |
| `CarClusterManager` | 4 | 仪表 |
| `CarCameraManager` | 4 | 摄像头 |
| `CarCabinManagerEx` | 4 | 座舱 |
| `CarInfoManagerEx` | 2 | 车辆信息 |
| `CarPowerManager` | 1 | 电源 |

## 三、重点方法（已提取）

### 3.1 MCU / Modem 控制（高价值）

> 公开版省略原文的代码或命令示例。

⇒ **`requestMicomReset` 是危险操作**（MCU 复位 = 整车网络可能瞬断）。

### 3.2 诊断

> 公开版省略原文的代码或命令示例。
配合 `CarDiagManager`（新类，方法未逐一取出）。

### 3.3 BLE / TMS

> 公开版省略原文的代码或命令示例。

### 3.4 音频（与 `f24` 交叉验证）

> 公开版省略原文的代码或命令示例。

### 3.5 夜间模式（与 `f1_daynight` 交叉验证）

> 公开版省略原文的代码或命令示例。

### 3.6 导航联动

> 公开版省略原文的代码或命令示例。

## 四、新发现的缺口（此前未成文）

| 缺口 | 说明 | 影响 |
|---|---|---|
| **`CarDiagManager`** | 独立诊断管理器（不止 HVAC） | 可能含整车 DTC 通道 |
| **`CarBLEManager`** | BLE 命令/事件 ID 体系 | 手机钥匙/BLE 设备接入 |
| **`CarUSMManager`** | 用户设置记忆（USM 域 133 个属性的读写入口） | USM 域此前只有属性清单，无接口说明 |
| **MCU/Modem 控制** | `requestMicomReset` / `requestModemReset` | 工程/恢复场景 |
| **夜间模式 API** | `getNightModeData` / `isNightMode` | 与光照联动 |

## 五、局限（本轮未突破）

| 项 | 原因 |
|---|---|
| **方法 ↔ 属性 ID 映射** | 该 vdex 是 **cdex001（CompactDex）**，jadx 1.5.6 反编译产出 0 个 java 文件 |
| 类成员完整列表 | 同上，只能靠字符串池枚举名称，无法建立类-方法归属 |

### 可行路线（下一轮）

1. 用支持 cdex 的工具（如较新 dexdump / baksmali 2.5+）转标准 dex；
2. 或按 CompactDex 规范自写解析器（header + string_ids + class_defs）；
3. 或从调用方反推（现有 46 条协议已覆盖大部分）。

## 六、与既有文档的关系

| 本文档 | 关联文档 |
|---|---|
| 音频方法 | `f24_audio_channels/声道与总线对照.md` |
| 夜间模式 | `f1_daynight/` |
| 导航联动 | `f22_cluster_push/仪表推送逻辑.md` |
| 诊断 | `f34_hvac_dtc/空调自诊断协议.md` |
| USM 属性 | `f11_dictionary/all_vendor_props.csv`（USM 133 条） |
