> T3113C / DL3N 230717 自有车机研究。仅限驻车验证，刷机和签名操作未经公开环境验证，风险由使用者承担。

# f216 · DrivePlay v32 之后最值得调研的四项 —— 本轮结论

> [f218 复核](../f218_cluster_vhal/README.md) · 96 是 R12，200 是 L8。下文“无数字”和“数字出口”均未获实车验证，方位枚举不能确认显示样式。

> 输入：上一轮公开版 `driveplay-v32.md` 的 4 条「下一步最值得让 DSH 调研」。本轮逐条在固件/源码里找证据。
> 结论分级沿用 CONFIRMED（直接证据）/ DERIVED（推导）/ UNKNOWN（未定）。

---

## 1. KiaPlay 原始 iAP2 目的地字段编号

### 1.1 已见符号与待确认字段

- **CONFIRMED**：在已检查的 `libsimfapple.so` 中，37 个 `kIAP2Msg*` 名称中只有 `kIAP2MsgDestinationInformation` 含 Destination。另有能力声明 `ADMETA_METANAME_IAP_RGD_MAX_DESTINATION_NAME_LENGTH`。奥风实际读取盒子 JSON 的 `DestinationName`。
- **UNKNOWN**：符号和长度声明不能证明原始参数编号，也不能证明存在两条都可用的目的地通道。KiaPlay 的原始导航解析器尚未提取目的地名。

### 1.2 消息编号与参数编号

**CONFIRMED**：20993 = `0x5201`（路线更新），20994 = `0x5202`（机动点更新）。盒子 JSON 的 ID 与 KiaPlay 使用的 iAP2 消息编号数值一致。KiaPlay 的 `HudRouteState.forEachTlv` 在消息载荷内读两个大端 u16：总长度（含 4 字节头）、参数类型，随后读取长度减 4 的值。这里描述参数头，不是外层消息头。

**DERIVED**：JSON 键名没有携带原始 TLV 参数编号，不能用消息 ID 代替目的地字段号。

### 1.3 能在固件里怎么查（本轮已做/仍缺）

本轮做过的：
- `strings libsimfapple.so | grep -i destination` → 只有 `kIAP2MsgDestinationInformation` 一处。
- `nm -D libsimfapple.so | grep -i routeguidance` → 4 个符号：`Start/StopRouteGuidanceUpdates`、
  两个 `Callback_RouteGuidanceUpdate/ManeuverUpdate`。
- 两个回调**只写日志**（反汇编证实：`LOGGER::_log_debug("Callback_RouteGuidanceUpdate", "SimfIAP.cpp", 0x9fc, ...)`，
  不读结构 → 从它拿不到字段偏移）。`SimfIAPRouteGuidanceUpdate` 结构体内 **无消费点**。
- iAP2 消息分发表：`SimfApple::SimfIAP::DispatchCmdSub` 用 `tbh` 表（0x36b0..0x36f1 共 66 项，每项进一个日志分支，无字段解析）。
  分支大都是 `LOGGER::_log_debug` 之类；**没有** 见到对 RouteGuidance payload 的字段级读取。
- **没有** `SimfIAP2MessageRouteGuidance` 类（iAP2 message 类只有 Identification/Auth/Power/Eap 四个，都有 `SimfIAP2Message*` 前缀）。

**UNKNOWN**：上述检查范围未找到目的地参数的字段级解析。不能据此断定解析只发生在 iPhone 端。待用合法取得的协议定义或去标识样本核对字段编号、编码和缺失语义。

## 2. ETA 真正的清除机制

### 2.1 CONFIRMED · 固件与应用分层

`boot.dis` 中九参 `updateRouteInfo` 在 estHour 或 estMinute 为 −1 时跳至 0297 返回，七参重载传入 −1。该分支不写 ETA，也不能据此推断仪表会自行清空。正常路径写入的属性为 `0x21406831–35`、`0x21406837–39`，未直接写 `0x21406811/12`。目的地 TP 只在索引为 0 且名称变化时发送。

BaiduAdapterService 的 NAVI_STATUS（557869074）枚举为 0 BOOTING、1 NORMAL_OPERATION、2 NO_SD_CARD、3 INVALID。NAVI_APPLIED（557869073）为 0 NON_NAVI、1 NAVI。地图启动成功可写 1/1。盒子 RGState 1 和 6 都表示引导，不能直接赋给 NAVI_STATUS。

Mapauto 的 `business/guidance/b$3.onDestinationArrived` 调用 a(true,true)，算路对话框 a$2、a$4 的 onCancel 调用 a(false,true)。在发出 GUIDANCE_QUIT 的分支，首参经事件 11、Handler 消息 9 传给 HyundaiHUDController。到达调用 updateTurnInfo(4,0,0)，取消分支调用 updateTurnInfo(0,0,0)。两者均把百度类型 0 转成 MCAN 8，转向距离归零。此路径不写上述两个地图状态。只有到达分支在 3 秒后重读当时的转向字段，不重发 ETA 或 TP。这里的取消指已核对的算路回调，尚未覆盖所有退出入口。

### 2.2 DERIVED · 应用清理策略

奥风 v32.3 及此前测试包结束时写 0/0。v32.4 与 KiaPlay HUD r2 保留引导时的 1/1 写入，撤箭头时不改地图状态。KiaPlay 仅在本轮尝试写过 ETA 后才重置估算组，清理成功后不重复清 ETA，也不改时间制式。两款应用的空标题与补清是兼容策略，不能由百度七参调用推出。

v32.2 在结束时把距离单位、整数、小数、时、分和时间类型六项写 0。v32.3 测试包在本次引导已开始写入估算属性时采用下表，断线和结束走相同清理。时间制式 557869112 保持不变。

| 属性 | 写入值 |
|---|---|
| ESTIMATE_TYPE 557869113 | 0，主目的地 |
| UNIT / OVER / UNDER 557869107、106、105 | 15 / 65535 / 15，距离无效 |
| HOUR / MIN / TIME_TYPE 557869108、109、111 | 0 / 0 / 0，沿用旧版 |

正常引导时实际 0 米仍编码为 0 / 0 / 0。缺失时间或全程距离时跳过这次估算更新。结束清理中单项失败仍尝试其余字段，3 秒后补发一次，新引导取消待执行补清。

**UNKNOWN**：仪表是否撤下 ETA、显示 0 米、午夜或保留旧值，TIME_TYPE=0 的设备语义，以及其他进程是否在退出后改写地图状态仍需驻车核实。

## 3. 环岛出口与转向图标映射

### 3.1 平台类 `convertBaiduTurn2MCANTurn` 的**环岛出口数字码**确实被用到（CONFIRMED，smali 实测）

解码 `NavigationClusterTurnType.convertBaiduTurn2MCANTurn(I)I`（`BaiduAdapterService` 副本 --- 同时也叫这个名）——

| baidu turn | 名字 | MCAN 返回 |
|---:|---|---:|
| 70 | `BAIDU_TURN_RING_FRONT` | 0x60 (96) |
| 71 | `BAIDU_TURN_RING_RIGHT_FRONT` | 0x61 (97 → `MCAN_TURN_ROUNDABOUT_R1`) |
| 72 | `BAIDU_TURN_RING_RIGHT` | 0x63 (99 → R3) |
| 73 | `BAIDU_TURN_RING_RIGHT_BACK` | 0x64 (100 → R4) |
| 74 | `BAIDU_TURN_RING_BACK` | 0x66 (102 → R6) |
| 75 | `BAIDU_TURN_RING_LEFT_BACK` | 0x68 (104 → R8) |
| 76 | `BAIDU_TURN_RING_LEFT` | 0x69 (105 → R9) |
| 77 | `BAIDU_TURN_RING_LEFT_FRONT` | 0x6b (107 → R11) |
| 9/10 | `BAIDU_TURN_RING` / `RING_OUT` | **0x60 (96)** ∶ 无数字 |

⇒ **百度 71..77 这 7 个「按方位细分」的环岛转，才有数字出口（R1、R3、R4、R6、R8、R9、R11）**。
`baidu2mcan.csv` 里 rows 71-77 = 97,99,100,102,104,105,107 —— 与上面一致。
**修正**：f22 §八 的「9/10 → 96 环岛」表只列了 9/10，容易让人以为百度全部环岛都是 96。
实际：百度还有 71-77 的 7 个分支出 97-107（MCAN 的 R 系列）。**没找到 L 系列（193 起）的任何来源**。
`MCAN_TURN_ROUNDABOUT_L1..L12` 无对应 baidu turn → 可能由其它（CarPlay/自写）用。

### 3.2 平台写入的转向属性（CONFIRMED，platform 写点）

- `updateTurnInfo(III)` 写 4 个：`0x21406801 DISP_TYPE`、`0x21406804 OVER`、`0x21406807 UNDER`、`0x21406806 SCALE`。
- **`0x21406803 DIRECTION`**：由 `updateCompass` 写（即 `mTbtDirection`），并非 `updateTurnInfo` 的"转向方向"。
  boot.dis 的 updateTurnInfo 只写 4 个（不含 0x21406803）。
- `0x21406820 BAR_GRAPH` — 不在可写集（f215），该接口不支持写入。
- **iAP2 maneuver → MCAN 的对照**：v32 用简化表（1→0x46, 2→0x43, 4→0x48, 11→0x41, 29..46→0x60）。
  与 boot 的 `convertBaiduTurn2MCANTurn` 表（Baidu 是另外一套编码）**不能混**。

### 3.3 UNKNOWN（需实车）

- 仪表是否渲染 `MCAN_TURN_ROUNDABOUT_R1..R11` 与 `L1..L12` 的“出口数字”—— 无实车数据。
- 百度 71..77 真发出哪些、是否由百度侧提供出口编号 → 无 logcat 证据。

---

## 4. 导航目的地切换与断线重连（缓存与重发）

### 4.1 CONFIRMED · v32.3 测试包行为

- RGState 1/6 推送，3 不推，0/2 或匹配的 USB 拔出事件结束引导，清机动点、路名、实时距离与转向去重缓存。重连需要新的路线和机动点详情。宿主 TBT=0 暂撤显示并清实时距离，但保留机动点详情。静默与空列表不清缓存。
- `DestinationName` 缺失时保留前值。空串、未知位置、Unknown Location 都归一为空。仅当归一化结果不同于上次成功写入的名称时发 TP；初始空串不触发。结束时若曾有标题，主动请求清空，成功后同名可重新发送。清空失败时缓存可能保留。
- `NaviHook.resolve()` 等首项详情。首项为 11 且有后续项时才选第二项。目标详情缺失时撤下旧箭头，不跳到已缓存的后续动作。转向去重键为 `mcan|dist`，ETA 为 `unit/over/under/hour/minute`。
- **UNKNOWN**：仪表自行丢失缓存时，是否需额外刷新相同标题仍待验证。

## 5. 版本核对

KiaPlay 的目的地参数编号保留 UNKNOWN。奥风 v32.3 测试包仅改变 ETA 清理策略。v32.1 起已有奥风机动类型 0–53 映射，百度 71–77 不属于这个输入域。不可直接套用百度转向码。

## 6. 复核命令（公开版以占位代替本机路径）

```bash
# iAP2 消息名字符串
strings -a "$VENDOR_TREE/lib/libsimfapple.so" | grep -i Destination
# 两个回调只写日志（0x9fc）——同文档已记
# baidu 71..77 → MCAN（已可直接读 baidu2mcan.csv）
awk -F, '$1>=70 && $1<=77' docs/baidu2mcan.csv
```


---

## 7. 追加：环岛出口数字码的来源（给第 3 条补一条）

boot.dis 的 `convertBaiduTurn2MCANTurn` 只在 **baidu 71..77**（`BAIDU_TURN_RING_RIGHT_FRONT` … `RING_LEFT_FRONT` 7 个方位细分）
返回 **97/99/100/102/104/105/107**（`MCAN_TURN_ROUNDABOUT_R1..R11` 中的 7 个方位）。
`BAIDU_TURN_RING`(9)/`RING_OUT`(10) → 96（通用环岛码）。
⇒ **数字出口码是「方向细分」型 baidu turn 的结果，不是从「第几个出口」来的**。
iAP2 的 `ROUNDABOUT_EXIT_1..19`(28..46) 在现有 `iap2_to_mcan_suggested.csv` 都被映射到 96 一律（`待确认`）。
**DERIVED**：奥风对 28–46 按历史盒子偏移计算，类型减 28 后的 1、2、3、4 依次映射 0x63、0x60、0x69、0x66，其他回落 0x60。该算法近似四向环岛，不代表真实道路几何。**UNKNOWN（实车验证）**：复杂环岛与出口数字显示。
