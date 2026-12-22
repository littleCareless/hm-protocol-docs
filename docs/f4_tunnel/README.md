> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F4 · 隧道模式联动（自动关窗 / 内循环）—— 三端对照

## 结论一句话
**实现完整，但在出厂固件里是未启用代码**：`AutoTunnelController` 的唯一入口是 `NavigationCluster.updateTunnelInfo()` → 而 `NavigationCluster` **从未被实例化**，全 APK 无调用者。三端（CarPlay / 百度 / CarLife）都不会触发它。

> 这条结论**修正**了此前 `50_body_linkage/车身联动与隧道模式.md` 的说法：状态机、阈值、动作都对，但**可达性为零**。

## 三点对照表

| 环节 | CarPlay | 百度地图 | CarLife |
|---|---|---|---|
| 能否提供"进/出隧道 + 剩余距离" | ❌ | ⚠️ 有 SDK 回调通道但**没人接** | ❌ |
| 是否写隧道属性 `CANTX_NAVI_TUNNEL_*` | ❌ | ✅ 代码在 `NavigationCluster:812-818`（死） | ❌ |
| 是否驱动 `AutoTunnelController` | ❌ | ❌（唯一调用者是死类） | ❌ |
| 实际是否联动关窗/内循环 | ❌ | ❌ | ❌ |

## 可达性依据（决定性）

> 公开版省略原文的代码或命令示例。

## 状态机与参数（`已确认`，供改造时直接复用）

| 项 | 值 |
|---|---|
| 状态 | `NONE → READY → ENTER_TUNNEL → CHECKING_NEXT_TUNNEL`，另有 `DO_NOT_NEED` / `INVALID` |
| 触发 | 未在隧道且 `isTunnel` → 直接进；`0 < dist ≤ 230` → 预备；隧道内出隧道且 `dist ≤ 400` → 视为连续隧道；`> 400` → 检查下一隧道 `2000ms` |
| 阈值 | `AUTO_TUNNEL_DISTANCE=230`、`MARGIN=30`、`MULTIPLE_CONDITION=400`、`NEXT=400`、`SOLID_CONDITION=200` |
| 开关 | `Settings.System["android.extension.car.ADVANCED_TUNNEL_MODE"]`，默认 `1` |
| 动作 | `VENDOR_CANTX_WINDOW_OPEN` area 16/64/256/1024 → `6`(关)；`VENDOR_CANTX_SUNROOF_GLASS_OPEN` 0 → `2`；`VENDOR_CANTX_HVAC_RECIRC` 0 → `1` |
| 恢复 | 按进入前备份（`WINDOW_DETAIL_OPEN_STATUS` / `SUNROOF_GLASS_STATUS` / `SUNROOF_BLIND_STATUS` / 内循环）逐项还原 |
| 取消 | 8 秒后校验，按部件标记 `mWindowCanceled/mSunroofCanceled/mAirRecyclingCanceled` |
| 无速度/挡位门限 | `grep SPEED|GEAR` 该类 0 命中 |

## 现存的"活"信号（可利用）
`Mapauto` 会广播 **`com.baidu.mapauto.map_change_route_tunnel`**（`com/baidu/mapauto/common/integration/b/a.java:196`），
但**不带任何 extra**（只表示"路线因隧道变更"），无法提供距离 ⇒ 只能做"进/出隧道"布尔，无法做 230/400 米的距离逻辑。

## 若要真正打通（两种做法）
1. **最小改**：在 `MapautoAdapterService` 里 `new AutoTunnelController(ctx)` 并订阅上面的广播 → 调 `updateTunnelInformation(isTunnel, dist)`（`dist` 需另找来源，或传 0 走"直接进"分支）；
2. **正规改**：复活 `NavigationCluster`，把 Baidu SDK 的隧道回调接到 `updateTunnelInfo(boolean, int)`（该类同时会恢复 TBT/ETA/限速等全套写入）。

## 依据索引
`CARPLAY.md` / `BAIDU.md` / `CARLIFE.md` / `protocol.csv` / `REACHABILITY.md`
