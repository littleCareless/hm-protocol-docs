> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F4 · 可达性专章（已更正）

> **重要**：本节原结论（"AutoTunnelController 不可达 ⇒ 隧道模式不触发"）**只对 BaiduAdapterService 的副本成立**。
> 实车验证隧道联动生效，真因是 **Mapauto 自带另一份 `com.hkmc.cluster.NavigationCluster` 并被实例化**。
> 详见根目录 `CORRECTIONS.md`。


## 1. 调用图（自上而下）

> 公开版省略原文的代码或命令示例。

## 2. 逐项核查命令与结果

| 检查 | 命令 | 结果 |
|---|---|---|
| 构造调用 | `grep -rn "new NavigationCluster"` | 0 |
| 单例 | `grep -rn "NavigationCluster.getInstance"` | 0 |
| 反射 | `grep -rn "Class.forName.*hkmc"` | 0 |
| 隧道入口 | `grep -rn "updateTunnelInfo("` | 仅定义 |
| 隧道更新 | `grep -rn "updateTunnelInformation("` | 定义 + NavigationCluster:823 |
| 控制器单例 | `grep -rn "AutoTunnelController.getInstance"` | 仅 NavigationCluster:207 |

## 3. 这意味着什么

- `AutoTunnelController` 的**所有 CAN 监听**（车窗/天窗/空调回读）虽然注册逻辑齐全，但因为没有实例，`registerCallback` 也不会发生；
- 因此"用户手动关窗后取消自动化"这类逻辑同样不会运行；
- 系统里**没有任何一条**从导航到隧道控制的活链路。

## 4. 与用户观察的对照

若在实车上看到隧道自动关窗，可能来源：
1. **MCU/车身域控制器自身**实现了隧道联动（不经 Android）；
2. 车上装的是**非原厂/改装固件**，其 `MapautoAdapterService` 已接线；
3. 该功能由另一个未纳入分析的 APK 实现（本结论覆盖 28 个主要 APK）。

## 5. 修正记录

| 版本 | 说法 | 修正 |
|---|---|---|
| `50_body_linkage/车身联动与隧道模式.md` | "实现完整" | ✅ 代码完整，但**未接入**（本轮补正） |
| 本文件 | — | 补可达性结论与验证方法 |
