> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# iAP2 导航（Route Guidance）协议段

来源：`libsimfapple.so`（md5 `e4280cfd88edd2663c2a9611dd986991`）、`libsimfsdk.so`（md5 `677ea932337165409d1be7448f95734e`）、
`HumaxCarlife.apk` → `AdmetaConstants.java`

## 1. 消息与命令（`已确认`，符号表）

| 符号 | 类型 |
|---|---|
| `kIAP2MsgRouteGuidanceUpdate` | 消息名 |
| `kIAP2MsgRouteGuidanceManeuverUpdate` | 消息名 |
| `CMD::START_ROUTE_GUIDANCE_UPDATE` / `CMD::STOP_ROUTE_GUIDANCE_UPDATE` | 内部命令 |
| `SimfApple::SimfIAP::StartRouteGuidanceUpdates` / `StopRouteGuidanceUpdates` | 订阅开关 |
| `kIAP2MsgDestinationInformation` | 消息名（f216 新发现：37 个 kIAP2Msg 中唯一的 Destination 类；与 RGD 目的地字段的关系、消息结构和参数编号均为 **UNKNOWN**） |

## 2. 回调（`已确认`，接口解析 = 空实现）

> 公开版省略原文的代码或命令示例。

⇒ 结构体 `SimfIAPRouteGuidanceUpdate` / `SimfIAPRouteGuidanceManeuverUpdate` 字段偏移**未暴露**。

## 3. 能力声明元名（`已确认`，`libsimfsdk.so`）

| 元名 | 语义 |
|---|---|
| `ADMETA_METANAME_IAP_RGD_COMPONENT_NAME` | 导航组件名 |
| `ADMETA_METANAME_IAP_RGD_MAX_CURRENT_ROAD_NAME_LENGTH` | 当前路名最大长度 |
| `ADMETA_METANAME_IAP_RGD_MAX_AFTER_MANEUVER_ROAD_NAME_LENGTH` | 机动后路名最大长度 |
| `ADMETA_METANAME_IAP_RGD_MAX_DESTINATION_NAME_LENGTH` | 目的地名最大长度 |
| `ADMETA_METANAME_IAP_RGD_MAX_MANEUVER_DESCRIPTION_LENGTH` | 机动描述最大长度 |
| `ADMETA_METANAME_IAP_RGD_MAX_GUIDANCE_MANEUVER_CAPACITY` | 机动序列容量 |

## 4. 机动类型表（54 项，`已确认`）

`AdmetaConstants.IAP_ROUTE_GUIDANCE_MANEUVER_TYPE_*`，0..53 → `40_iap2/iap2_maneuver_types.csv`
（含 `NO_TURN/LEFT_TURN/RIGHT_TURN/STRAIGHT_AHEAD/U_TURN/FOLLOW_ROAD/ENTER_ROUNDABOUT/EXIT_ROUNDABOUT/OFF_RAMP/ON_RAMP/ARRIVE_*/KEEP_LEFT/KEEP_RIGHT/*FERRY/*ROUNDABOUT_EXIT_1..12` 等）

## 5. 显示能力（`已确认`）

`ADMETA_CARPLAY_DISPLAYS` 为**单套**；配套键 `ADMETA_CARPLAY_DISPLAY_{EDID,FEATURES,WIDTH_PIXELS,HEIGHT_PIXELS,WIDTH_PHYSICAL,HEIGHT_PHYSICAL,MAXFPS,UUID,PRIMARY_INPUT_DEVICE}`；
`ADMETA_CARPLAY_HID_DISPLAY_UUID` 单一绑定。SIMF 全部库内 `cluster` 命中 **0**。
⇒ **无 CarPlay 第二屏/仪表画面通道**。

## 6. 需要宿主完成的翻译（当前缺失）

iAP2 54 种 maneuver →（宿主）→ 百度/车机 转向码 → MCAN 码。
固件中**不存在**这段代码；参考映射见 `90_tables/iap2_to_mcan_suggested.csv`（`待确认`，仅供实现参考）。
