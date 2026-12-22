> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 重要更正（基于实车反馈）

实车观察：**百度地图导航中进隧道，确实会关窗/切内循环**。
据此重新核查，发现此前的"隧道模式是未启用代码"结论**只对 BaiduAdapterService 的那份副本成立** —— 真正在跑的是 **Mapauto 自带的另一份实现**。

---

## 1. 关键事实：`com.hkmc.cluster.NavigationCluster` 有两个副本

| 位置 | 是否实例化 | 是否使用 | 结论 |
|---|---|---|---|
| `BaiduAdapterService.apk` → `com.hkmc.cluster.NavigationCluster` | ❌ 无 `new`/无单例/无反射 | ❌ 无调用者 | **死副本**（此前分析对象） |
| `Mapauto.apk` → `com.hkmc.cluster.NavigationCluster` | ✅ `NaviClusterUpdater` 构造器里 `new NavigationCluster(context)` | ✅ 全套调用 | **活实现** |

依据：
> 公开版省略原文的代码或命令示例。
> 公开版省略原文的代码或命令示例。

## 2. ETA 确实在发（修正 `70_eta/`）

> 公开版省略原文的代码或命令示例。
⇒ 语义完整：**剩余时长、总/剩余距离、ETA 时刻、12/24 制、目的地名**，经 `makeILSignal1E7` + 目的地名 TP 下发。
用户看不到，只可能是**仪表侧不显示/只在特定页面显示**，不是车机没发。

## 3. 隧道：Android 只发状态，车身动作在 Android 之外

> 公开版省略原文的代码或命令示例。
> 公开版省略原文的代码或命令示例。
- Mapauto **不写任何车身属性**（`WINDOW_OPEN/SUNROOF/HVAC_RECIRC` 既无名字引用，也不含数值常量）
- Mapauto **不能调用** BaiduAdapterService（安装包内无 `baiduadapterservice` 字样）
- Android 侧唯一会关窗的是 `AutoTunnelController`（在 BaiduAdapterService，未实例化）

⇒ 因此实车上的"关窗 + 内循环"执行者是 **MCU / 车身域控制器**（它收到仪表/总线的隧道状态后自行动作），
Android 只负责把"是否在隧道 + 距离 + 道路等级"发上 CAN。

## 4. 三端受影响的结论更新

| 功能 | 之前 | 更正 |
|---|---|---|
| F4 隧道（百度） | ❌ 未启用代码 | ✅ **生效**；Android 负责发状态，车身动作由 MCU 执行 |
| ETA | ❌ 无写入者 | ✅ **在发**（`makeILSignal1E7` + 目的地名 TP） |
| TBT | ⚠️ 仅在死副本 | ✅ 活（`makeILSignal115/11E/1E5`） |
| F3 仪表能力 | "只有音源" | ❌ 错：**转向/侧路/目的地名/ETA/隧道/罗盘/摄像头都在**；只有**音乐歌名**被 CSE 守卫关闭 |


---

# 5. 二次更正（f215，2026-12-22）：上一篇 §1-§4 的「Mapauto 活的是另一套方法」也写错了

上一篇说 `Mapauto.apk` 的 `NaviClusterUpdater` 调 `updateTBTInfo` 等 7 个「活的方法」，**这半对半错**。

**实测（boot.vdex 的 30 方法全表）**：

- `com.hkmc.cluster.NavigationCluster` 只有 30 个方法：`sendClusterADASParser`, `updateAssistInfo`, `updateCompass`,
  `updateNaviCamSettingStatus`, `updateRouteInfo`(9参 + 7参), `updateTunnelInfo`, `updateTurnInfo` …
- **`updateTBTInfo` / `updateTBTSubInfo` / `updateTBTCamDistanceInfo` / `updateTBTTrapInfoNew` / `updateSTD_NAVI_PE_00_Info` /
  `updateNaviWarnDist` / `updateTPFlexibleDestinationName` 这 7 个一个都不在**。
- 真正活的是 `Mapauto` 的 HyundaiHUDController：`updateRouteInfo`(9参)、`updateCompass`、`updateTunnelInfo`、
  `updateTurnInfo`、`updateAssistInfo`、`updateNaviCamSettingStatus`。

| 项 | 更正 |
|---|---|
| 「ETA 在发」 | 仍然对，走 `updateRouteInfo`(9参)，不是 `makeILSignal1E7 → updateTBTSubInfo` |
| 「隧道在发」 | 仍然对，走 `updateTunnelInfo` |
| 「TBT 活（makeILSignal115/11E/1E5）」 | 只有 `updateTurnInfo` 这一路在跑；1E5 那一路（`updateTBTTrapInfoNew`）不存在 |
| 「侧路……都在」 | ❌ `TBT_SIDE_STREET`(557869058) / `TBT_COMBINED_SIDE_STREET`(557869061) / `TBT_BAR_GRAPH`(557869088) 不在 `CarClusterManager` 的 Tx 可写集（36 个）→ `checkIfWritable` false，写也发不出去；类型是 INT32 非字符串 |

详见 `f215_baidu_cluster_verify/百度仪表映射冲突复核_方法清单与SIDE_STREET.md`。
