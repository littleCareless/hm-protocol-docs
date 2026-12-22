> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# TMS 车云事件 ID 全表（186 条）

> **突破**：上一轮说"cdex 无法反编译、只有常量名无取值"——本轮发现
> `HumaxCarlife` 里打包了**可反编译的完整厂商 SDK**（`android.extension.car.*`，19 个类），
> 于是 186 个 TMS 事件的**数字 ID 全部拿到**。

## 一、传输载体（两个属性）

| 属性 | ID | 十六进制 | VHAL |
|---|---|---|---|
| `VENDOR_TMS_CMD` | 561031171 | `0x2170A803` | ❌ 未注册 |
| `VENDOR_TMS_EVENT` | 561029124 | `0x2170A004` | ❌ 未注册 |

> 两者 `in_vhal=no` ⇒ **不走 VHAL**，走 SDK 内部通道（`CarEx.getCarManager("_tms")`）。

## 二、调用方式

> 公开版省略原文的代码或命令示例。

## 三、事件 ID 分布（186 条，172 个唯一 ID，范围 0–400）

| 分类 | 条数 | 代表事件 |
|---|---|---|
| **升级/文件** | 35 | `MODEM_LOG`(206)、`FW_DOWNLOAD`、`FILE_SEND`、`SENDTOCAR_DOWNLOAD` |
| **呼叫** | 27 | `SOS_CALL_DISPLAY_CONTROL`、`VCC_CALL_END`、`NOTIFICATION_MO/MT`、`ACN_CALL_*` |
| **网络/Modem** | 26 | `MODEM_VERSION`、`MODEM_NETWORK_SIGNAL`(207)、`LTE_RESET`、`APN_GET/SET`、`SIM_SET` |
| **位置/导航** | 18 | `SET_DESTINATION_D2D`(142)、`SET_DESTINATION_LSC`(143)、`LOCATIONSHARING`(144)、`GROUP_DRIVING`(160) |
| 其它 | 16 | — |
| **全景影像** | 16 | `SVM_CAPTURE_DONE`、`SVR/SVS/SVI_DISPLAY` |
| **用户/授权** | 14 | `USER_PROFILE_ACCOUNT_*`、`PRIVACY_AUTH_*`、`BLE_REVOCATION_MO/MT` |
| **诊断** | 12 | `MDTC`、`DTC_RESULT`、`EXT_DIAG_DETECT`、`MIL_STATE`、`DTC_DESCRIPTION`(41) |
| **支付/订单** | 8 | `ORDER_ID`、`PAYMENT`、`PAYMENT_RESULT` |
| **电源/EV** | 6 | `SLEEP_INTERVAL`、`TARGET_SOC_SETTINGS`、`SCHEDULED_CHARGE_AND_CLIMATE_CONTROL` |
| **媒体/语音** | 4 | `QQMUSIC_AUTH`、`DATA_USAGE`(149) |
| **车辆/门锁** | 4 | `USER_PROFILE_REMOTE_DOOR_UNLOCK`、`DRIVER_INFO`(195) |

## 四、已实证的调用（来自工程模式代码）

| ID | 事件 | 载荷 | 含义 |
|---|---|---|---|
| **206** | `MODEM_LOG` | `{1}` / `{0}` | 开始/停止 Modem 日志 |
| **207** | `MODEM_NETWORK_SIGNAL` | `{1}` / `{0}` | 开始/停止网络信号上报 |
| **149** | `DATA_USAGE` | — | 流量查询 |
| **150** | （6 字节命令） | `{0,0,0,0,0,0}` | 待确认 |

## 五、REQ / RES 配对

| 类型 | 条数 |
|---|---|
| `REQ_*`（车机请求） | 62 |
| `RES_*`（云端响应） | 58 |
| 双向都有 | **50 组** |
| 仅 REQ | 12 组（如 `LTE_RESET`、`MODEM_VIN_SET`、`TEST_MODE_COMMAND`） |

## 六、完整清单

`tms_ids.csv`：分类 / 类型 / 事件基名 / 常量名 / ID（186 行）。

## 七、局限

| 项 | 说明 |
|---|---|
| `dataType` 参数含义 | 见过 1、6 两种，未穷举 |
| 载荷格式 | 每事件的 byte[] 结构未逐一确认 |
| `VENDOR_TMS_CMD/EVENT` 为何未注册 | 走 SDK 内部通道，不经 VHAL |
