> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 仪表映射：三源对照（百度 / CarPlay / CarLife）

对象：HUMAX GEN5W（DL3N `dl3n_t3103c`）原厂发布包
方法：`解析工具` 接口解析 + 全树安装包字符串扫描 + `libsimf*` 符号/接口解析
标记：`已确认` 直接可见 / `推导` 推导 / `待确认` 推断

---

## 0. 结论表（先看这张）

仪表映射在固件里有**两条独立通道**，三个源各自接的位置不同：

| 源 | 通道 A：CAN 属性 `VENDOR_CANTX_CLU_TBT_*`（精细 TBT：箭头码/路名/距离/单位） | 通道 B：TP 报文 `VENDOR_CAN_TP_CMD`（粗粒度状态/文本） |
|---|---|---|
| **百度地图**（Mapauto + BaiduAdapterService） | ✅ **完整实现**：`com.hkmc.cluster.NavigationCluster` 写入 8 个属性 + 85 条转向码表 + 距离编码 | ✅ 用 type 12 → `ID_TX_CLU_NAVI(1179)`，发途经点名称 |
| **CarLife**（HumaxCarlife） | ❌ 无实现（只有常量副本，无码表、无 `setIntProperty` 调用） | type 2 更新音源模式 91，标题被过滤 |
| **CarPlay** | ❌ 无实现（**宿主 APK 不在发布物中**） | ⚠️ **协议槽位存在**：type 3 → `ID_TX_CLU_CARPLAY(1266)`，回读 `1267`；但**发布物中没有发送方** |

> 一句话：**百度两条都通；CarLife 仅更新音源状态；CarPlay 只在协议里预留了槽位，实现随宿主缺失。**

---

## 1. 通道 A：CAN 属性（精细 TBT）

### 1.1 属性表（`已确认`）

| 属性 | ID | Hex | 语义 |
|---|---|---|---|
| `VENDOR_CANTX_CLU_TBT_DISP_TYPE` | 557869057 | `0x21406801` | 仪表箭头/指令码 |
| `VENDOR_CANTX_CLU_TBT_SIDE_STREET` | 557869058 | `0x21406802` | INT32，**不可写**（f215）|
| `VENDOR_CANTX_CLU_TBT_DIRECTION` | 557869059 | `0x21406803` | 方向（取值域未确认） |
| `VENDOR_CANTX_CLU_TBT_DISTANCE_TURN_OVER_POINT` | 557869060 | `0x21406804` | 距离·整数位 |
| `VENDOR_CANTX_CLU_TBT_COMBINED_SIDE_STREET` | 557869061 | `0x21406805` | INT32，**不可写**（f215）|
| `VENDOR_CANTX_CLU_TBT_SCALE` | 557869062 | `0x21406806` | 距离单位（0米/1公里/2英里/3英尺/4码/15无效） |
| `VENDOR_CANTX_CLU_TBT_DISTANCE_TURN_UNDER_POINT` | 557869063 | `0x21406807` | 距离·小数位 |
| `VENDOR_CANTX_CLU_TBT_BAR_GRAPH` | 557869088 | `0x21406820` | 条图/进度 |

### 1.2 唯一的实现方（`已确认`）

`BaiduAdapterService.apk` → `com.hkmc.cluster.NavigationCluster`

> 公开版省略原文的代码或命令示例。

配套码表：`NavigationClusterTurnType`（Baidu 0..84 → MCAN 8/65/96/147/148/149…，全表见 `baidu2mcan.csv`）。 环岛类补注（f216）：Baidu 71..77 → 97/99/100/102/104/105/107（MCAN_TURN_ROUNDABOUT_R1..R11），9/10 → 96 无数字。
状态强制：`2(重算)`→码 10，`3(计算)`→码 9。

**CarLife 与 CarPlay 都没有这套实现**（见 §3、§4 的判据）。

---

## 2. 通道 B：TP 报文（`VENDOR_CAN_TP_CMD`）

### 2.1 帧格式（`已确认`：`android.extension.car.util.DataParser.CreateFullData`）

> 公开版省略原文的代码或命令示例。

写入方式：`CarPropertyService.setProperty(new CarPropertyValue(VENDOR_CAN_TP_CMD, 0, frame))`
（`CarTPMessageService.java:112/116`）

### 2.2 全量 ID 表（`已确认`：`VendorCanTpId.java`）

| 源 | TX（车机→仪表） | RX（仪表→车机） |
|---|---|---|
| 导航 | **1179** `ID_TX_CLU_NAVI` | 1164 |
| CarLife | **1264** `ID_TX_CLU_CARLIFE` | 1265 |
| CarPlay | **1266** `ID_TX_CLU_CARPLAY` | 1267 |
| 百度音乐 | 1260 | 1261 |
| 蓝牙歌曲 | 1270 | 1271 |
| FM | 1256 | 1257 |
| iBox | 1262 | 1263 |
| iPod | 1167 | 1178 |
| 考拉 | 1254 | 1255 |
| QQ 音乐 | 1252 | 1253 |
| 喜马拉雅 | 1247 | 1246 |
| USB | 1168 | 1175 |
| 免提名/号 | 1272 / 1157 | 1273 / 1156 |
| 天气 | 1278 | 1279 |
| 诊断 | 1928 / 1537 | 1920 / 1536 |

### 2.3 发送方用的「类型索引」（`已确认`：`CarTPMessageService.sendClearTpSignal`）

| type | 目标 ID | type | 目标 ID |
|---|---|---|---|
| 0 | 百度音乐 1260 | 9 | iBox 1262 |
| 1 | 蓝牙歌曲 1270 | 10 | iPod 1167 |
| **2** | **CarLife 1264** | 11 | 考拉 1254 |
| **3** | **CarPlay 1266** | **12** | **导航 1179** |
| 4/5/6 | FM 1256 | 13 | QQ 音乐 1252 |
| 7 | 免提名 1272 | 14–17 | USB 1168 |
| 8 | 免提号 1157 | 20 | 天气 1278 |
| | | 23 | 喜马拉雅 1247 |

两款应用清主标题使用 `F4 00 00 00`。原厂空串分支见 f218。

### 2.4 三个源在通道 B 的实际调用（`已确认`）

| 源 | 调用点 | 报文 |
|---|---|---|
| 百度 | `NavigationCluster.java:744` | `sendTpMessageToCluster(12, waypointName, index)` — 仅 index=0 时发送主目的地 |
| CarLife | `CarDataListener.java:556`（经 `CarDataManager`/`CarLifeService:621`） | `sendTpMessageToCluster(2, str)` — 音源状态请求，标题被过滤 |
| CarPlay | **无调用点**（全树扫描：仅常量副本） | — |

---

## 3. CarLife 的服务端过滤

| 判据 | 结果 |
|---|---|
| 是否有 MCAN 码表 | 无（`MCAN_TURN_*` 在 HumaxCarlife 内 0 处） |
| 是否有 `setIntProperty(VENDOR_CANTX_CLU_TBT_*)` | 无（唯一 `setIntProperty` 是 557864963 等车身属性） |
| 是否有 TP 发送 | type 2 调用存在，标题被服务端过滤 |
| 导航数据模型 | `CarLifeEngine.onNavNextTurnInfo(updateType, guidingType, roadName, total, remain, turnIconData)` + protobuf `CarlifeNaviNextTurnInfo`（`ROADNAME_FIELD_NUMBER=3`） |

⇒ CarLife 的导航数据**没有落到 CAN TBT 属性**，服务端只处理音源状态。

---

## 4. CarPlay 为什么判「无实现」

| 判据 | 结果 |
|---|---|
| 宿主 APK | 发布物中不存在（`com.humaxdigital.carplay` 仅第三方包里的 37 KB 空壳，空壳包（代码段 156 B）=156 B、`无代码定义`） |
| 谁加载 SIMF | 仅 `HumaxCarlife.apk`（`System.loadLibrary("simfplugin")`，包内 `com.humaxdigital.automotive.phoneprojection.*`） |
| 该模块的 iAP2 能力 | `AdmetaIAPAttributes` 只有 2 个字段：`iap2_file_transfer_session_version`、`type` —— **无导航字段** |
| iAP2 导航回调 | `libsimfapple.so` 里 `Callback_RouteGuidanceUpdate` / `…ManeuverUpdate` 是**空实现**（仅日志 `SimfIAP.cpp:0x9fc`），且无外部注册点 |
| TP 槽位 | `ID_TX_CLU_CARPLAY(1266)` / `1267` 只出现在常量表中，无发送方 |

⇒ CarPlay 的仪表显示**在协议上预留、在实现上缺失**。这与前面的结论一致：CarPlay 在这个固件里只有 SDK 与能力声明。

---

## 5. 两张表的关系（别混）

| | 通道 A（CAN 属性） | 通道 B（TP 报文） |
|---|---|---|
| 粒度 | 逐字段：箭头码、路名、距离整数/小数、单位、条图 | 整条状态：一个 ID + 一段文本 |
| 仪表侧能力 | 需要仪表支持 `CLU_TBT_*` 属性解析 | 需要仪表支持 TP 报文解析 |
| 冲突管理 | 无（谁写谁覆盖） | 有：`prevType` 切换时先发 opState 再发新源、并清旧源 |
| 本固件实现方 | 百度（唯一） | 百度主目的地（1179），CarLife type 2 标题被过滤 |

仪表显示是"**二选一还是叠加**"取决于仪表固件；主机侧两张表**互不同步**，所以会出现"导航箭头来自 A、当前媒体文本来自 B"的并存现象。`推导`

---

## 6. 未知与判别方法

| # | 未知 | 判别 |
|---|---|---|
| 1 | CarPlay 是否真的从不发 1266 | 实车 `adb logcat | grep -i "TP Cmd"`；或抓 `VENDOR_CAN_TP_CMD` 属性写入（`CarLibTest` 可读） |
| 2 | `VENDOR_CANTX_CLU_TBT_DIRECTION` 取值域 | 反推 `NavigationCluster.updateCompass()` 与 `VENDOR_CANTX_CLU_AZIMUTH` |
| 3 | 通道 A 与通道 B 在仪表侧如何仲裁 | 需仪表侧固件（不在本发布物） |
| 4 | CarLife 的 `CarlifeNaviNextTurnInfo` 是否另有一路进 TBT | 接口解析 `CarLifeManager.onNavNextTurnInfo` 全部下游（当前只见回调广播） |

---

## 7. 复现命令

> 公开版省略原文的代码或命令示例。

## 附：依据索引

| 依据 | 位置 |
|---|---|
| TP 帧格式 | `HumaxCarlife.apk` → `android/extension/car/util/DataParser.java:12-36` |
| TP ID 全表 | `CarServiceExtension.apk` → `android/hardware/automotive/vehicle/V2_0/VendorCanTpId.java:20-52` |
| type→ID 映射 | `CarServiceExtension.apk` → `com/humaxdigital/car/CarTPMessageService.java:128-205` |
| 属性写入点 | `BaiduAdapterService.apk` → `com/hkmc/cluster/NavigationCluster.java:744,846-865` |
| CarLife 发送 | `HumaxCarlife.apk` → `com/humaxdigital/carlife/vehicledata/CarDataListener.java:551-558` |
| CarPlay 空回调 | `vendor_tree/lib/libsimfapple.so`（md5 `e4280cfd88edd2663c2a9611dd986991`）Ghidra 接口解析 |
