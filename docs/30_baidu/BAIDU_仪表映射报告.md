> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 百度地图 · 仪表映射报告

组件：`Mapauto.apk`（导航应用）+ `BaiduAdapterService.apk`（适配层，实际写仪表）
结论：**三家源里唯一实现"精细 TBT"（通道 A）的一方**，同时用通道 B 补充途经点名称。

---

## 1. 数据来源与链路

> 公开版省略原文的代码或命令示例。

## 2. 通道 A：写入的属性（`已确认`）

| 属性 | ID | 语义 |
|---|---|---|
| `VENDOR_CANTX_CLU_TBT_DISP_TYPE` | 557869057 | 箭头/指令码（MCAN 码，见 `90_tables/mcan_turn_codes.csv`，共 188 个，码值 0..255） |
| `VENDOR_CANTX_CLU_TBT_SIDE_STREET` | 557869058 | ⚠️ **f215：不存在写入点**（不在 CarClusterManager 可写集，`checkIfWritable`=false）；类型由 id 位得 INT32，非字符串 |
| `VENDOR_CANTX_CLU_TBT_DIRECTION` | 557869059 | 方向（取值域未确认） |
| `VENDOR_CANTX_CLU_TBT_DISTANCE_TURN_OVER_POINT` | 557869060 | 距离整数位 |
| `VENDOR_CANTX_CLU_TBT_COMBINED_SIDE_STREET` | 557869061 | ⚠️ **f215：不存在写入点**（同 557869058）|
| `VENDOR_CANTX_CLU_TBT_SCALE` | 557869062 | 单位（0米/1公里/2英里/3英尺/4码/15无效） |
| `VENDOR_CANTX_CLU_TBT_DISTANCE_TURN_UNDER_POINT` | 557869063 | 距离小数位 |
| `VENDOR_CANTX_CLU_TBT_BAR_GRAPH` | 557869088 | 条图（⚠️ f215：同样不在 Tx 可写集，从没写过）|

辅助簇（同族，全部 `已确认` 于 `VehicleProperty.java`）：限速 4 件套（`SPEED_LIMIT/_TYPE/_UNIT`、`OVER_SPEED_ALARM`）、测速 3 件套（`SPEED_INFO_TYPE`、`NON_SPEED_TRAP`、`NAVI_CAM_ALERT_STATUS`）、隧道 3 件套、预警区 3 个 + 预警距离 3 件套、以及 `AZIMUTH`/`CURVE_WARNING`/`DISPLAY_TOLLGATE`/`NON_SPEED_TRAP`。

## 3. 状态机与距离编码（`已确认`）

| 状态 | 值 | 输出 |
|---|---|---|
| `TBT_STATUS_NO_ROUTE` | 0 | 若转向码 0 → MCAN 8 |
| `TBT_STATUS_SET_ROUTE` | 1 | 查映射表 |
| `TBT_STATUS_RE_CALCULATING_ROUTE` | 2 | 强制 DISP_TYPE=10 |
| `TBT_STATUS_CALCULATING_ROUTE` | 3 | 强制 DISP_TYPE=9 |

距离：`d<1000m → (单位0, 整数=d, 小数=0)`；`d≥1000m → 单位1，"km.m" 拆分`；`km≥100 → 小数=0`。

## 4. 转向码映射表

- 百度侧常量：**85 个**（`BAIDU_TURN_*`，0..84）→ `30_baidu/baidu_turn_types.csv`
- 百度→MCAN：**85 条** → `30_baidu/baidu2mcan.csv`
- MCAN 目标码空间：**188 个**（`MCAN_TURN_*`，0..255）→ `90_tables/mcan_turn_codes.csv`

## 5. 通道 B

`NavigationCluster.java:744`：`sendTpMessageToCluster(12, waypointName, index)` — 即 `ID_TX_CLU_NAVI(1179)`，payload 为途经点名称串。除此之外 Baidu 不使用 TP 通道。

## 6. 未解

| # | 未解 | 判别 |
|---|---|---|
| 1 | `TBT_DIRECTION` 取值域 | 反推 `updateCompass()` / `CLU_AZIMUTH` |
| 2 | `BAR_GRAPH` 数值域 | 抓 `0x21406820` 写入值 |
| 3 | `updateAssistInfo` 5 个参数的语义 | 接口解析该方法全部分支 |


---

## ⚠️ f215 复核（2026-12-22）：上一节「写入的属性」清单有 3 项是错的

`boot.vdex` 的 `com.hkmc.cluster.NavigationCluster` 全 30 方法（`boot.dis`）里 **没有** `updateTBTInfo` 等 7 个方法；`CarClusterManager` 的可写集（36 个）里**没有** `557869058` / `557869061` / `557869088`。
⇒ §2 的 `SIDE_STREET` / `COMBINED_SIDE_STREET` / `BAR_GRAPH` 三行「写入的属性」不成立——**从未有人写，也写不进去**。
⇒ 其余 5 行（057、059、060、062、063）为真，写在 `updateTurnInfo(III)` 里。详见 `f215_baidu_cluster_verify/百度仪表映射冲突复核_方法清单与SIDE_STREET.md`。
