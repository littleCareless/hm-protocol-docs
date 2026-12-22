> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F5 · Mapauto → 仪表 帧结构目录（IL / STD / TP）

## 0. 先说清楚实现位置（重要）

Mapauto 调用的 `com.hkmc.cluster.NavigationCluster` **不在 Mapauto 的安装包内**——
`解析工具 --single-class` 报 `Input class not found`，5 个安装包的代码定义全部不含它，但安装包里有它的**引用**。

它定义在 **开机类路径**：`system/framework/boot 字节码容器`
（019 版字节码容器，内含压缩字节码，容器内字符串可检出 `Lcom/hkmc/cluster/NavigationCluster;`、`AutoTunnelController$*` 等全部内部类）。

⇒ 这是 HUMAX 提供给所有 App 的**平台级仪表 API**；Mapauto 只是调用方。
⇒ 也因此**隧道联动能生效**：平台类内部会 new `AutoTunnelController`（不是 App 里那份死副本）。

**限制**：字节码容器格式 无法用 解析工具/常规接口解析器离线还原 ⇒ 帧的**字节偏移**不在本目录（见 §4 的抓包方案）；
本目录给出**帧目录 + 全部枚举 + 已知定长载荷**，够你写发送端。

---

## 1. 信号/帧总表

| 信号 | 十进制 / Hex | 生产 API（Mapauto 侧） | 平台方法 | 目标通道 | 载荷 |
|---|---|---|---|---|---|
| TBT 主干 | `0x115` / 277 | `makeILSignal115(type[,dir])` | ❌ 无 `updateTBTInfo`（f215） | `VENDOR_CANTX_CLU_TBT_*` 或 STD 帧 | 转向类型 + 距离 + 尺度 |
| TBT 子信息 / 摄像头距离 | `0x11E` / 286 | `makeILSignal11E(dist)` | ❌ 无 `updateTBTCamDistanceInfo`（f215） | 同上 | 距离拆分 |
| **隧道** | `0x1CB` / 459 | `makeILSignal1CB(isTunnel, dist, roadClass)` | ❌ 无 `updateSTD_NAVI_PE_00_Info`（f215；隧道走 `updateTunnelInfo`） | STD NAVI `PE_00` | 距离(0→**1022** 哨兵) + 道路等级 + 布尔 |
| 测速/区间 | `0x1E5` / 485 | `makeILSignal1E5(...)` | ❌ 无 `updateTBTTrapInfoNew`（f215） | 同上 | 摄像头类型 + 限速 |
| **ETA/剩余** | `0x1E7` / 487 | `makeILSignal1E7(idx, dist, wHour, wMin, eHour, eMin, is24, isETA)` | ❌ 无 `updateTBTSubInfo`（f215；ETA 走 `updateRouteInfo` 9 参） | 同上 | 距离 + 时间 + 制式 |
| 目的地名 | — | `makeTPDestinationName(type, name)` | ❌ 无 `updateTPFlexibleDestinationName`（f215；走 `updateRouteInfo` 内 `sendTpMessageToCluster(12,name,wptIdx)`） | **TP（文本）** | `type 0 目的地 / 1-3 途经点` + 字符串 |
| 清空目的地 | — | `makeTPDestinationClear()` | 同上（name = `{0,0}`） | TP | 2 字节零 |
| 罗盘 | — | `updateCompass(f, f2)` | `updateCompass` | CLU 属性 | 7.5° 量化 |

> ⚠️ **f215 更正（CONFIRMED）**：`boot.vdex` 的 `com.hkmc.cluster.NavigationCluster` 全 30 方法实测，**`updateTBTInfo` / `updateTBTSubInfo` / `updateTBTCamDistanceInfo` / `updateTBTTrapInfoNew` / `updateSTD_NAVI_PE_00_Info` / `updateNaviWarnDist` / `updateTPFlexibleDestinationName` 均不存在**；Mapauto 真正调的是 `updateRouteInfo`(9参)/`updateTurnInfo`/`updateTunnelInfo`/`updateCompass`/`updateAssistInfo`/`updateNaviCamSettingStatus`/`sendClusterADASParser`。见 `f215_baidu_cluster_verify/百度仪表映射冲突复核_方法清单与SIDE_STREET.md`。

## 2. STD NAVI 帧（平台内部 → ADAS 属性）

| 帧 ID | 常量 | 目标属性 |
|---|---|---|
| 202 | `HU_NAVI_STD_SEG_E` | `VENDOR_CANTX_ADAS_SEGMENT` |
| 203 | `HU_NAVI_STD_STUB_E` | `VENDOR_CANTX_ADAS_STUB` |
| 204 | `HU_NAVI_STD_PROSHORT_E` | `VENDOR_CANTX_ADAS_PROFILE_SHORT` |
| 205 | `HU_NAVI_STD_PROLONG_E` | `VENDOR_CANTX_ADAS_PROFILE_LONG` |
| 206 | `HU_NAVI_STD_META_E` | `VENDOR_CANTX_ADAS_META` |
| 207 | `HU_NAVI_STD_PROSHORT_E_01` | `VENDOR_CANTX_ADAS_PROFILE_SHORT_01` |
| 458 | `HU_NAVI_STD_POS_PE` | `VENDOR_CANTX_ADAS_POSITION` |

**已知定长载荷（`已确认`）**：`META` 默认值 = `D4 9C C1 FF FF FF 13 40`（8 字节，`NavigationCluster.mLastMeta`），收到 206 帧会覆盖它。

## 3. 值域编码（全部来自源码，`已确认`）

### 3.1 距离拆分（`DistanceInfo`）
> 公开版省略原文的代码或命令示例。

### 3.2 尺度/单位（`MCAN_TBT_SCALE_*`）
`0 METER / 1 KILOMETER / 2 MILE / 3 YARD / 4 FEET / 15 INVALID`

### 3.3 道路等级（`SEG_FunctionalRoadClass`）
`0 UNKNOWN / 1 FREEWAY / 2 ARTERIAL(CITY FREEWAY) / 3 COUNTRY / 4 COLLECTOR / 5 LOCAL / 6 ETC(FERRY,UNPAVED) / 7 INVALID`

### 3.4 隧道道路等级映射（Mapauto `convertRoadClass`，`已确认`）
`1→1 / 2→2 / 3,4,5→3 / 6→4 / 7→5 / 8,9,10→…`

### 3.5 转向显示类型（Mapauto `convertMapAutoTypeToDisplayType`，抽样）
`1→65 / 2→66 / 3→67 / 4→68 / 5→72 / 6→69 / 7→70 / 8→71 / 9→204 / 10→…`（对应 `mcan_turn_codes.csv` 的 188 个 MCAN 码）

### 3.6 隧道距离哨兵
`dist == 0` → 写成 **1022**，且 roadClass 强制 `0`（见 `makeILSignal1CB`）。

## 4. 字节偏移：目前不可离线恢复，但可上车 10 分钟拿到

**原因**：帧在平台类（平台侧字节码容器）里拼装，常规解析工具不支持该类容器。

**方案**（`CAPTURE.md` 有完整步骤 + 脚本）：
1. `adb logcat -s MapAutoToNaviService` 抓**输入值**（`NaviConfig.printClusterLog` 每帧都打印全部参数）；
2. 同时 `adb shell dumpsys` 或 CAN 抓包拿**帧字节**；
3. 用 `parse_cluster_log.py` 把 `参数行 ↔ hex 行` 配对，自动推出每个字段的字节位置。

## 4.5 已解决：字节码容器格式 接口解析（本轮）

见 `平台接口格式解析工具链.md`：**字节码提取工具（自编）+ 内置 `--dis`** 已成功把 `boot 字节码容器` 里的
平台类 `NavigationCluster`（30 方法）与 `AutoTunnelController`（1884 行）方法清单导出出来，产物在 `artifacts/`。
并已从中提取平台类**实际写入的 30 个属性**（`properties_platform.csv`）。

## 5. 未知清单
| # | 未知 | 状态 |
|---|---|---|
| 1 | 0x115/0x11E/0x1CB/0x1E5/0x1E7 的字节布局 | 需上车抓包 |
| 2 | STD 202/203/204/205/207/458 的位域宽度 | 同上 |
| 3 | ~~`updateTBTSubInfo` 10 个参数的完整语义~~ → 该方法不存在（f215） | 已裁定 |
| 4 | `PE_00` 是否就是 `CANTX_NAVI_TUNNEL_*` 属性组的另一种编码 | 推测 |
