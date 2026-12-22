> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F3 · 播放音乐时仪表盘显示音乐信息 —— 三端对照

## 结论一句话
**通道存在、但被固件主动关闭**：`sendTPTitle()` 里有一行守卫 `if (type != 12) return;`，导致**除导航名外任何媒体标题都发不到仪表**；而且全固件**没有任何歌曲/歌手/专辑属性**，三端都只能给仪表"音源"，给不了"歌名"。

## 三点对照表

| 环节 | CarPlay | 百度地图 / 百度音乐 | CarLife |
|---|---|---|---|
| 设计上的 CAN TP ID | **1266** `ID_TX_CLU_CARPLAY` | **1260** `ID_TX_CLU_BAIDU_MUSIC` | **1264** `ID_TX_CLU_CARLIFE` |
| 是否调用发送 | ❌ 无宿主 | ⚠️ 有 `sendTPTitle(0,…)` 的能力但无调用点 | ⚠️ 调 `sendTpMessageToCluster(2, "")`，**空串** |
| 是否真能到仪表 | ❌ | ❌（被守卫拦） | ❌（被守卫拦 + 空串） |
| 实际到达仪表的信息 | 无 | 仅**音源** `VENDOR_CANTX_HU_OPERATION_MODE=125` | 仅**音源** `=91` |

## 关键守卫（`CarServiceExtension/CarTPMessageService.sendTPTitle`）

> 公开版省略原文的代码或命令示例。

⇒ 下方那张 type→CAN ID 的映射表**在本 build 里不会被执行到**，只对 `type=12`（导航）生效。

## CAN TP ID 全表（`VendorCanTpId`，`已确认`）

| type | 常量 | CAN TP ID |
|---|---|---|
| 0 | `ID_TX_CLU_BAIDU_MUSIC` | 1260 |
| 1 | `ID_TX_CLU_BT_SONG` | 1270 |
| 2 | `ID_TX_CLU_CARLIFE` | 1264 |
| 3 | `ID_TX_CLU_CARPLAY` | 1266 |
| 4–6 | `ID_TX_CLU_FM` | 1256 |
| 7 | `ID_TX_CLU_HFNAME` | 1272 |
| 8 | `ID_TX_CLU_HFNO` | 1157 |
| 9 | `ID_TX_CLU_IBOX` | 1262 |
| 10 | `ID_TX_CLU_IPOD` | 1167 |
| 12 | `ID_TX_CLU_NAVI` | **1179（唯一可用）** |
| 13 | `ID_TX_CLU_QQ_MUSIC` | 1252 |
| 14–17 | `ID_TX_CLU_USB` | 1168 |
| 20 | `ID_TX_CLU_WEATHER` | 1278 |
| 23 | `ID_TX_CLU_HIMALAYA` | 1247 |

## 属性侧：没有"歌名"可用
`VehicleProperty` 里与媒体相关的只有 `VENDOR_CANTX_HU_TRACK_NUMBER`(557869079)、`VENDOR_CANTX_HU_FREQUENCY`、`VENDOR_CANTX_HU_RADIO_INFO`，
**没有 SONG/TITLE/ARTIST/ALBUM** 任何字段 ⇒ 媒体元数据只能走 TP 字符串，而 TP 被关。
另外 `sendTPCmdData(type,int)` 只支持 `type 20 天气`、`type 22 GPS`，其余 `Log.e("Send TP Data Invalid Tp Type")`。

## 若要打开（实现清单）
1. 摘掉 `sendTPTitle` 的 `type != 12` 守卫（改系统 APK）；
2. 由播放器在切歌时调 `CarTpMessageManager.sendTpMessageToCluster(type, title, area)`（BT=1/USB=16/CarPlay=3/CarLife=2/百度音乐=0）；
3. 仪表 `ID 1260/1264/1266/1270/1168` 是否解析需要实测（仪表固件不在发布物内）；
4. 清空旧标题：`sendClearTpSignal(type)` → `{0,0}`。

## 依据索引
`CARPLAY.md` / `BAIDU.md` / `CARLIFE.md` / `protocol.csv`
