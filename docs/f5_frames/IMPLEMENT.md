> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 在自家 APK 里实现「仪表导航 / ETA / 隧道」——三条可选路线

> 所有 ID、方法名、常量都来自本轮梳理（平台类方法清单导出 + 属性表），**可直接抄**。

## 路线 A（推荐）：直接调平台类 `com.hkmc.cluster.NavigationCluster`

该类在 **开机类路径**（`boot 字节码容器`），任何 App 都能直接用，**不需要额外 jar、不需要反射**。

### A.1 构造与调用
> 公开版省略原文的代码或命令示例。
平台类内部会写下面 30 个属性（`properties_platform.csv`），并负责 `AutoTunnelController`
（进隧道自动关窗/内循环）——**这就是实车生效的那条链**。

### A.2 需要的权限
> 公开版省略原文的代码或命令示例。
（`CarClusterManager` / `CarNaviManagerEx` 的 vendor 属性访问权限，需 priv-app 或平台签名。）

### A.3 注意
- 该类**不在 SDK 里**，编译时用 `provided` 方式或自建 stub 类（`compileOnly`）；
- 方法签名以 `artifacts/NavigationCluster_方法清单.txt` 为准（共 30 个方法，含两个 `updateRouteInfo` 重载）。

## 路线 B：自己写属性（不依赖平台类，最可控）

> 公开版省略原文的代码或命令示例。
> 注意：**路线 B 不会触发 AutoTunnelController**（关窗/内循环在平台类内部，属性只是输出）。
> 要车身联动请走路线 A，或自己写 `VENDOR_CANTX_WINDOW_OPEN` 等车身属性。

## 路线 C：TP 通道发文本（目的地名 / 道路名）

> 公开版省略原文的代码或命令示例。
**关键坑**：`CarServiceExtension.CarTPMessageService.sendTPTitle()` 里有守卫
> 公开版省略原文的代码或命令示例。
→ **只有 type 12 能发**；媒体标题（0/1/2/3/14-17）全部被丢弃。

## 距离/单位编码（三条路线通用）

> 公开版省略原文的代码或命令示例。

## 验证

> 公开版省略原文的代码或命令示例。

## 与三端的关系
| App | 现状 | 用本方案后 |
|---|---|---|
| CarPlay | 无宿主，仪表全空 | 路线 A/C 即可让转向+ETA+目的地名上仪表 |
| CarLife | 回调丢弃 | 在 `onNavNextTurnInfo` 里接路线 A |
| 百度 | 已生效 | 无需改动（它就是平台类调用方） |
