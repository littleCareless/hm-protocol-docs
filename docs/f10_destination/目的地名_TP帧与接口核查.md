> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 仪表「目的地名」——接口核查与 TP 帧格式

## 结论（一句话）
本机平台类 **没有** `DestinationName` / `updateTPFlexibleDestinationName`；
目的地名走 **TP 通道 1179 + 命令字 0xF4 + naviType(0=目的地/1..=途经点)**，可直接写 `VENDOR_CAN_TP_CMD`，无需任何私有类。

---

## Q1 `NavigationCluster$DestinationName` 定义

**本机不存在该类。**
平台类 `com.hkmc.cluster.NavigationCluster`（boot 字节码容器）的完整成员共 32 个方法，**无** `DestinationName`，也**无**任何 `TPFlexible` 方法（方法清单见 `f5_frames/artifacts/NavigationCluster_方法清单.txt`）。

但**它的字段名可从调用方确定**（Mapauto `NaviClusterManager.java:586-601`）：

> 公开版省略原文的代码或命令示例。

| 字段 | 类型 | 可见性（由调用方式推断） |
|---|---|---|
| `type` | `int` | public |
| `name` | `String` | public |

⇒ 你的字段名猜对了（`type` / `name`），但**类本身不在本机平台**，所以抛的是 `ClassNotFoundException`，不是 `NoSuchFieldException`。

## Q2 `updateTPFlexibleDestinationName` 实现

**本机不存在**，因此没有方法体可贴。相关事实：

1. Mapauto 侧包装（`NaviClusterUpdater.java:201-229`）**用 try/catch 吞掉异常**：
> 公开版省略原文的代码或命令示例。
⇒ 实车上这条路是**静默失败**（只写日志），不是崩溃——与你观察一致。

2. 它的**等价实现**在 `CarServiceExtension` 的 `CarTPMessageService.sendTPTitle()`（`:294-370`）：
> 公开版省略原文的代码或命令示例。
参数个数：平台方法只有 **1 个参数**（`DestinationName`）；底层等价调用是 **3 个**（type、文本、naviType）。

## Q3 TP 帧格式（可直接实现）

### 外层（属性载荷）
`VENDOR_CAN_TP_CMD = 561031190`，area 0，`byte[]`：

> 公开版省略原文的代码或命令示例。
依据：`DataParser.CreateFullData`（`DataParser.java:15-33`），`CarTPMessageService.onSendCommand`。

### payload
> 公开版省略原文的代码或命令示例。
| 项 | 值 / 规则 |
|---|---|
| 命令字 | **0xF4**（有符号 -12）；与路名**同一个命令字** |
| naviType | **0..7**（越界被丢弃并打日志）；**0 = 目的地**，1..3 = 途经点 WP1..WP3（`NaviClusterUpdater:203-216` 日志映射） |
| 编码 | **UTF-16BE**，**无**长度前缀，**无** `\0` 终止 |
| 空/清空 | `name = "\u0000"` → 文本两个零字节；payload = `F4 00 00 00` |
| 最大长度 | 服务端常量 `INTEGER_VALUE_MAX_SIZE = 256`（字节级未强制，别超） |

### 实例：「北京」作目的地
> 公开版省略原文的代码或命令示例。

### 清空
> 公开版省略原文的代码或命令示例。

## Q4 前置条件

| 项 | 结论 |
|---|---|
| 需不需要 `initCluster()` / `initCarSensorManagerEx()` | 平台构造函数 `<init>(Context)` 内部会调这两个；**走属性直写则不需要** |
| 需不需要 `CarManagerConnect` | 只有用 `getCarTpMessageManager()` 时才需要（`CarManagerConnect` 是 hkmclib 的平台连接器） |
| 构造函数 | `NavigationCluster(Context)`（仅 Context） |
| 权限 | 写 vendor 属性需平台/特权签名或 `CAR_VENDOR_EXTENSION`；你已实车可写 |
| 状态要求 | `sendTPTitle` 只校验 `type==12` 和 `naviType∈[0,7]`，**不要求**导航中、不要求 `NAVI_APPLIED` |

## Q5 `CarTpMessageManager` 公开 API（15 个）

| 方法 | 说明 |
|---|---|
| `<init>(IBinder, CarPropertyManager, Context)` | 需 CarServiceExtension 的 binder |
| `sendTpMessageToCluster(int, int)` | 名值型（天气/GPS 类） |
| `sendTpMessageToCluster(int, String)` | 文本，无 naviType |
| **`sendTpMessageToCluster(int, String, int)`** | **类型+文本+naviType ← 目的地名就用这个** |
| `sendGPSInfoToCluster(int, int[])` / `sendRadioFrequencyToCluster(int,int)` | 专用 |
| `sendTpMessageToClusterForAVPowerOffMode(int)` | 关机模式 |
| `registerCallback` ×2 / `unregisterCallback` / `getPropertyList` / `toString` | 事件与工具 |

⇒ **可以完全绕开 `NavigationCluster`**：`sendTpMessageToCluster(12, name, type)` 就是目的地名接口，或直接写 `VENDOR_CAN_TP_CMD`（最简，无依赖）。

## Q6 接收端在哪

| 环节 | 位置 |
|---|---|
| Android 侧 | 只有**发送方**：`CarTPMessageService.sendTPTitle` → 写 `VENDOR_CAN_TP_CMD` |
| 接收方 | **仪表/MCU 固件**（该属性是 CANTX 方向），不在 Android 里，无法从本机固件确认显示条件 |
| 目的地 vs 路名 | **同一命令字 0xF4**，靠 `naviType` 区分 |
| 额外显示条件（如 TBT_STATUS） | **未找到**（在 MCU 侧；Android 侧无任何相关判断） |

> 附带发现：属性 `VENDOR_CANTX_CLU_TBT_SIDE_STREET`(557869058) 与 `TBT_COMBINED_SIDE_STREET`(557869061) **声明存在但平台类从不写入**（30 个写属性清单里没有它们）。所以"当前道路名"若能在仪表显示，来源只可能是 TP 通道——这也解释了为什么你发 0xF4 能看到文字。
> ⚠️ f215 复核追加：这两个属性连写入通道都没有（不在 CarClusterManager 的 Tx 可写集，`checkIfWritable`=false），类型是 INT32 不是字符串 —— 「侧路名」说法整体作废；见 `f215_baidu_cluster_verify/`。

## Q7 途经点（type 1..3）真实调用点

调用链（Mapauto）：
> 公开版省略原文的代码或命令示例。
- `i` 来自 `updateRouteInfo` 的第一个参数 = **途经点/目的地序号**；
- 日志映射 `0→Goal, 1→WP1, 2→WP2, 3→WP3, 其它→ERROR`；
- 缓存列表容量 **8**（`mWptName` 初始化为 8 个空串），与 TP 侧 naviType 0..7 对齐；
- 发送时机：仅在 `i==0` 且名字变化时重发（`NavigationCluster.java:741-744`，死副本；**平台类同样：wptIdx==0 才进 TP 分支 → 只有主目的地会发，途经点不会**；见 f215）

## Q8 其它写目的地名的路径

| 路径 | 状态 |
|---|---|
| 平台 API `CarTpMessageManager.sendTpMessageToCluster(12, name, idx)` | ✅ 可用（推荐） |
| 直接写 `VENDOR_CAN_TP_CMD`（541 帧） | ✅ 可用（最稳，你已验证同类帧） |
| VHAL 属性（DEST/WPT 类） | ❌ **不存在**（属性表无任何 DEST/WAYPOINT） |
| 广播 / ContentProvider | ❌ 未找到 |

## 关于 boot 容器（如果还想自己验）

- 格式：**vdex 容器（019 版）内含 cdex**（压缩字节码），不是标准 dex；
- 可解析：本地工具链已跑通（`字节码提取工具 --dis`），产物 `NavigationCluster_方法清单.txt` 可见全部 32 个方法；
- 只要字符串表也行：对容器做原始字符串扫描即可看到 `Lcom/hkmc/cluster/NavigationCluster;`、`DistanceInfo`、`AutoTunnelController` 等，但**不会出现 `DestinationName`**（因为确实没有）。
