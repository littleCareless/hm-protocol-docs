> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# CarLife · 仪表映射协议报告

组件：`HumaxCarlife.apk`（`com.humaxdigital.carlife` + 内嵌 `com.humaxdigital.automotive.phoneprojection`）
结论：**导航数据不进 CAN TBT 属性通道**；只走 TP 报文通道（`ID_TX_CLU_CARLIFE=1264`），发一段文本。
另：它是**发布物中唯一加载 SIMF 投影 SDK 的 APK**（`System.loadLibrary("simfplugin")`）。

---

## 1. 导航数据模型：CarLife 协议（protobuf）

`com.humaxdigital.automotive.carlife.protobuf.CarlifeNaviNextTurnInfo`
（由 `CarLifeEngine` 解析后回调 `onNavNextTurnInfo(updateType, guidingType, roadName, total, remain, turnIconData)`）

| 字段号 | 字段 | 类型 | 含义 |
|---|---|---|---|
| 1 | `action` | int32 | 更新动作：0 无效 / 1 显示 / 2 更新 / 3 隐藏（`CL_NAVI_UPDATE_TYPE_e`） |
| 2 | `nextTurn` | int32 | 转向类型（`CL_NAVI_GUIDING_TYPE_e` 序号，共 **76** 种） |
| 3 | `roadName` | string | 路名（UTF-8） |
| 4 | `totalDistance` | int32 | 全程距离（米） |
| 5 | `remainDistance` | int32 | 剩余距离（米） |
| 6 | `turnIconData` | bytes | 转向图标位图数据 |

表格：`20_carlife/carlife_navi_proto_fields.csv`、`20_carlife/carlife_guiding_types.csv`

## 2. 转向类型枚举（76 项）

`CarLifeTypes.CL_NAVI_GUIDING_TYPE_e`，序号 0..75，顺序为：FRONT / RIGHT_FRONT / RIGHT / RIGHT_BACK / BACK / LEFT_BACK / LEFT / LEFT_FRONT / RING / RINGOUT / LEFT_SIDE / RIGHT_SIDE / …_MAIN / START / DEST / VIA1..4 / INFERRY / OUTFERRY / TOLLGATE / 各种 BRANCH / 2BRANCH / 3BRANCH / RING_*。

**与百度表的关系**：按名称归一化比对，**74/76 一一对应**（见 `90_tables/alignment_turn_types.csv`）。
仅 2 项为 CarLife 独有：`eCL_TURN_KIND_RING_RINGTFRONT`(74)、`eCL_TURN_KIND_RING_TURNBACK`(75)。
⇒ 两家的转向语义**同源**（都源自百度导航 SDK 的转向定义），因此**可以共用同一张 MCAN 码表**。

## 3. 唯一的仪表出口：TP 报文

> 公开版省略原文的代码或命令示例。

调用者：`CarDataManager.sendTpMessageToCluster`、`CarLifeService:621`、`ModeChangeReceiver:33`。

帧格式（`android.extension.car.util.DataParser.CreateFullData`）：

> 公开版省略原文的代码或命令示例。

写入 `VENDOR_CAN_TP_CMD`（byte[]）。

## 4. 为什么判定「不用 CAN TBT 属性」

| 判据 | 结果 |
|---|---|
| `MCAN_TURN_*` 常量出现次数 | 0 |
| `setIntProperty(VENDOR_CANTX_CLU_TBT_*)` 调用 | 0（唯一 `setIntProperty` 是车身属性 557864963 等） |
| 是否含 `NavigationCluster` 类 | 无（只有 `com.hkmc.*` 在百度侧） |
| 转向数据去向 | 回调广播 + TP 报文（字符串） |

## 5. 与 SIMF（CarPlay SDK）的关系 —— 重要

`HumaxCarlife.apk` 内有 `com.humaxdigital.automotive.phoneprojection.*`：
`Admeta.java`、`AdmetaIAPAttributes.java`、`IAdmetaIAP.java`、`AdmetaConstants.java`（含 **54 个 iAP2 maneuver 常量**）等，
并 `System.loadLibrary("simfplugin")` 加载 JNI 桥。

但：
- `AdmetaIAPAttributes` 只有 `iap2_file_transfer_session_version`、`type` 两个字段 —— **无导航字段**；
- 全树无 `RouteGuidance` / `Maneuver` 的宿主回调实现；
⇒ 该模块只承接 **iAP2 会话/文件传输/显示与音频配置**，**不承接导航**。

## 6. 未解

| # | 未解 | 判别 |
|---|---|---|
| 1 | `turnIconData` 位图格式（尺寸/编码） | 抓一次导航会话的 protobuf，看字段 6 内容 |
| 2 | `CL_NAVI_UPDATE_TYPE_e` 与 TP 报文的联动（action=1/2/3 时是否切换源） | 接口解析 `CarLifeManager.onNavNextTurnInfo` 全下游 |
| 3 | 是否另有一条隐藏的 TBT 通道（例如通过 `CarClusterManager` 之外的 AIDL） | 抓 `VENDOR_CAN_TP_CMD` 与 `0x214068xx` 写入，实车对照 |
