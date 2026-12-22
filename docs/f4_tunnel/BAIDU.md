> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F4 · 百度侧隧道实现（更正版）

> 结论更正：**隧道联动在实车生效**。生效路径是 `Mapauto` 自带的 `NavigationCluster`（`NaviClusterUpdater` 里 `new`），
> 而非 BaiduAdapterService 的那份（那份确实是未启用代码）。车身动作（关窗/内循环）由 **MCU** 执行，Android 只发状态。


## 1. 写入点（未启用代码）
`com/hkmc/cluster/NavigationCluster.java`
> 公开版省略原文的代码或命令示例。

## 2. 控制器（`AutoTunnelController`，927 行）
- 6 态状态机 + 230/400/200 ms·m 阈值 + 8 s 取消校验 + 2 s 连续隧道窗口
- 动作：车窗 4 区→关(6)、天窗玻璃→关(2)、空调内循环→开(1)
- 恢复：按进入前备份逐项还原
- 无车速/挡位门限

## 3. 可达性
`AutoTunnelController.getInstance()` 仅在 `NavigationCluster:207` 调用；`NavigationCluster` 从未实例化 ⇒ **整条链不执行**。

## 4. 唯一活信号
`Mapauto` 广播 `com.baidu.mapauto.map_change_route_tunnel`（无 extra）—— 只能表达"因隧道改道"，不含距离。

## 5. 打通建议
在 `MapautoAdapterService` 内：
> 公开版省略原文的代码或命令示例。
注意 `dist=0` 会走"直接进隧道"分支（`0 < dist ≤ 230` 不满足，但 `isTunnel=true` 分支会进 `ENTER_TUNNEL`）。
