> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# CarLife 是否写仪表映射 / 是否推导航数据 —— 核查结论

**结论：两个都没有。**
CarLife 全 APK **零处**写 `VENDOR_CANTX_CLU_TBT_*`；导航数据虽然**收得到**，但回调里**只打日志、参数全丢**。
它写仪表的唯一动作是：把"当前音源"告诉仪表（`VENDOR_CANTX_HU_OPERATION_MODE = 91`）。

---

## 1. 写仪表映射：0 处

> 公开版省略原文的代码或命令示例。
对照：同样条件下 `BaiduAdapterService` 有 5 个 TBT 属性写入（DISP_TYPE / DIST_OVER / DIST_UNDER / SCALE / DIRECTION）。
CarLife 连"声明了但没实现"都算不上——**代码里根本没有**。

## 2. 推导航数据：收到就丢

`CarLifeService.java`（`ICarLifeCallbacks` 实现）：

> 公开版省略原文的代码或命令示例。
即：手机侧**确实推了**（订阅流程在 `CarLifeEngine:184-196` `sendNavSubscribe` 里有处理），车机侧**主动丢弃**。

## 3. 唯一的"仪表写入"：音源状态

调用链（全部 `已确认`）：

> 公开版省略原文的代码或命令示例。

**`BuildConfig.FLAVOR = ""`（空串）** —— 所以传进去的标题是空的。

`CarTPMessageService.sendTPTitle()` 第一件事就拦：

> 公开版省略原文的代码或命令示例。
⇒ **TP 通道里 CarLife 什么都不会发**（只有 type 12 导航才支持标题）。

最终真正发到总线上的只有：

| 动作 | 属性 | ID | 值 |
|---|---|---|---|
| 音源切换 | `VENDOR_CANTX_HU_OPERATION_MODE` | 557869075（`0x21406813`） | **91** = `OP_STATE_CARPLIFE` |

对照值：`OP_STATE_BAIDU = 125`、`OP_STATE_CARPLAY = 110`、`OP_STATE_FM = 18`、`OP_STATE_BT_AUDUIO = 8`、`OP_STATE_MY_MUSIC = 12`、`OP_STATE_IPOD = 97`、`OP_STATE_IBOX = 1`。

## 4. 三方对比

| 能力 | 百度地图 | CarLife | CarPlay（本固件） |
|---|---|---|---|
| 写 TBT 属性（转向/距离/罗盘） | ✅ 有完整实现（但未接入，见 `70_eta/`） | ❌ 无代码 | ❌ 无宿主 |
| 导航名字走 TP（type 12） | ✅ `sendTpMessageToCluster(12, name, idx)` | ❌ 用 type 2，被 `sendTPTitle` 拦掉 | — |
| 导航数据回调 | ✅ 有 SDK 回调 | ✅ 有回调，**但丢弃** | ❌ |
| 仪表音源标识 | 125 | **91** | 110 |
| 转向码表 | `BAIDU_TURN_*` 85 个 + `MCAN_TURN_*` 188 个 | `CL_NAVI_GUIDING_TYPE_e` 76 个（**无转换器**） | iAP2 54 个 |

## 5. 如果要让 CarLife 的导航上仪表（实现清单）

1. 接 `CarLifeService.onNavNextTurnInfo(...)` 的 6 个参数：
   `action`(UPDATE_TYPE) / `guidingType`(GUIDING_TYPE) / `roadName` / `int i`(距离?) / `int i2`(?) / `byte[] icon`
2. 用 `90_tables/alignment_turn_types.csv` 把 76 个 CarLife 类型映射到 188 个 MCAN 码（**74/76 同名，可直接复用**，仅 `RING_RINGTFRONT`、`RING_TURNBACK` 两个 CarLife 独有）
3. 按百度同样的语义写 5 个属性：
   `VENDOR_CANTX_CLU_TBT_DISP_TYPE`(0x21406801) / `..._DISTANCE_TURN_OVER_POINT` / `..._UNDER_POINT` / `..._TBT_SCALE` / `..._TBT_DIRECTION`(0x21406803)
4. 名字用 TP：`sendTpMessageToCluster(12, roadName, waypointIdx)`（注意：**必须用 12，不是 2**）
5. 清空时发 `{0,0}` 或 `sendClearTpSignal(12)`
6. 若还要到目的地时间/距离：用 `VENDOR_CANTX_CLU_ESTIMATE_*`（0x21406831–0x21406839，见 `70_eta/`）

## 6. 限制

- `onNavNextTurnInfo` 的 `int i` / `int i2` / `byte[] icon` 语义**在固件里无法确认**（无使用点，只能按 CarLife SDK 文档推断：通常为剩余距离与图标 ID）；
- CarLife 的 `CL_NAVI_GUIDING_TYPE_e` 只是枚举，**没有任何一处把它转成 MCAN 码**，转换表需要自建（但可复用百度的 74 条同名映射）。
