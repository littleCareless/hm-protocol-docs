# 专题 2：非 CAN 通道、`MW_DEBUG` 调试面与电源/音频/收音机/蜂鸣器协议深度结构分析

> **基线对象**：HUMAX GEN5W / Kia T3113C `230717` 固件已解包只读快照（`_work/extracted/`）
> **分析方法**：ARM32 / Thumb-2 二进制静态结构分析（`.gnu_debugdata` 符号表还原 + Capstone 反汇编 + Unicorn 静态初始化模拟 + SELinux CIL 策略审计）
> **关联产物**：
> - [`auto_svc_cmds.csv`](auto_svc_cmds.csv)（17 个 CLI 注册命令 + 2 个服务端保留协议分支）
> - [`non_can_modules.csv`](non_can_modules.csv)（`DI_IPC_MODULEID_e` 0..13 全量路由与模块映射）
> - [`private_cmd_channels_b16.csv`](private_cmd_channels_b16.csv)（B1/B16 私有命令族 + U17 电源族 + OBD2 确定性静态复核）

---

## 核心结论速览

| 编号 | 核查主题 | 确定性结论 |
|---|---|---|
| **1** | `/vendor/bin/auto_svc` 与 `MW_DEBUG` 调试面 | `auto_svc` 注册 17 条命令，通过 **72 字节大端结构体 `MW_DEBUG_Data_t`** 经 TCP 直连 **`127.0.0.1:65000`（`vehicle@2.0-service`）** 与 **`127.0.0.1:65002`（`broadcastradio@1.1-service`）**。两服务启动时**默认无条件调用 `MW_DEBUG_initServer`** 且绑定 `0.0.0.0`，但 `vendor_sepolicy.cil` 对 `hal_vehicle_default`/`hal_broadcastradio_default` 缺少 `self:tcp_socket` 授权（以 `dontaudit` 静默抑制），Enforcing 模式下受 SELinux 拦截，需实机只读核验 `getenforce` 与 `ss -tlnp`。`/system/bin/hmxuser` 为标准 AOSP `su.cpp`，受 DAC `04750 root:shell` + SELinux `neverallow` + `getuid() ∈ {0, 2000}` 三重隔离。 |
| **2** | **U17 电源/ACC/IGN/电瓶状态冲突彻底解开** | `0x2140A020`（`VENDOR_SYSTEM_CURPOWERSTATE`）与 `0x2140A021`（`VENDOR_SYSTEM_LASTPOWERSTATE`）**均已完整实现并注册**（`kVehicleProperties[365]`/`[364]`），且同步写入 `vendor.curPowerState` / `vendor.lastPowerState` / `vendor.vhal.powerStateRcvd`；蓄电池电压单独写入 **`vendor.lcd.power`** 系统属性。原能力矩阵误标未实现是因 Thumb-2 `movw/movt` 指令构造导致 4 字节字面量扫描漏检。相反，AOSP 标准 `AP_POWER_STATE_REQ`（`0x11410A00`）**仅调试事件 `cbDebugEvent` 可触发**，`AP_POWER_STATE_REPORT`（`0x11410A01`）在 `OemVehicleHal::set` 中为**显式空操作（直接返回 OK）**。 |
| **3** | `libautomotive.so` 非 CAN IPC 路由架构 | 形成以 `vehicle@2.0-service` 为中心（`DI_IPCS_Init` 监听 `0.0.0.0:50001` 并经 `DI_MCP`/`DRV_IPC` 独占 `/dev/tcc_ipc_micom`）、`broadcastradio@1.1-service`（`P_RADIO=1`）和 `audio@2.0-service`（`P_AUDIO=2`，载入 `audio.primary.tcc803x.so`）为客户端的**三进程 Hub-and-Spoke 拓扑**。全部 13 个有效模块中：`M_RADIO` 路由至 `P_RADIO`、`M_NVM` 未映射、其余 11 个模块路由至 `P_VHAL`；`DI_CHIME`（倒车雷达 PAS 蜂鸣器/按键音/震动）由 `MW_AUDIO_Init` 隐式初始化；**`/dev/ttyAMA4`（115200 8N1 raw）专属于 `MW_TMD`**（工厂测试模式 UART 桥接）。 |
| **4** | **冲突 B1/B16 确定性闭环** | 230717 `vehicle@2.0-service` 的 `kVehicleProperties`（407 项，`0x4a0b90`）位于 `.bss`，由 `__cxx_global_var_init`（`0x34dc0`）通过 Thumb-2 `movw/movt` 填充，静态 4 字节扫描必然 0 命中。经 Unicorn 全量还原与反汇编核查：**BLE/TMS/SYSTEM/CAMERA/AUDIO/CAN_TP 六对命令事件通道、FACTORY_TMD (`0x21700004`)、DIAGNOSIS (`0x21700005`)、PROP_TOOLS (`0x2E700006`)、LUT (`0x2170B107`) 全部已注册且具备完整 TX/RX 闭环**；前六对统一采用 **8 字节大端信封 `[cmdId:u32be][len:u32be][payload]`**。 |

---

## 1. `/vendor/bin/auto_svc` 命令树、`MW_DEBUG` 协议与安全边界审计

### 1.1 `auto_svc` 连接模型与 17 条注册命令

反汇编 `/vendor/bin/auto_svc`（24 KB，含 `.gnu_debugdata`）的 `main`（`0xe24`）证实：

1. 启动时建立两条 `MW_DEBUG` 客户端连接：
   - `MW_DEBUG_initClient(65000 [0xfde8], &g_sockVehicle @ 0x6000)` → 对接 `vendor.vehicle-hal-2.0`
   - `MW_DEBUG_initClient(65002 [0xfdea], &g_sockRadio @ 0x6004)` → 对接 `broadcastradio@1.1-service`
2. 支持两种运行模式：
   - **交互式控制台**（`argc <= 2`）：启动 `CMD_KeyTask` 读入命令行。
   - **直连单条执行**（`argc > 2`）：调用 `CMD_DirectCmd(argc, argv)` 执行后退出。
3. 在 `ROOT` 命令组共注册 **17 条命令**（完整参数、回调地址与服务端映射见 [`auto_svc_cmds.csv`](auto_svc_cmds.csv)）：
   - 发往 **65002（Radio HAL）**：`radio`（`eCmd=5` → `MW_RADIO_DebugCmd`）。
   - 发往 **65000（Vehicle HAL）**：`key`(0)、`system`(1)、`can`(3)、`camera`(4)、`ble`(6)、`tms`(7)、`audio`(8)、`evt`(9)、`power`(10)、`tms_logger`(11)、`tmd`(12)、`prop`(13)，以及复用 `eCmd=1 (SYSTEM)` 的 `hlog`（`nCmd=500`）和 `ipc`（`nCmd=600`）。
   - **纯本地命令**：`info`（`cmd_monitor_cb @ 0x2210`，读取 `/proc/<pid>` 监控 CPU/内存）、`log`（`cmd_log_cb @ 0x1f60`，空函数直接 `return 0`）。
   - **服务端保留未暴露命令**：`debugS_onDataReceived` 还实现 `case 2 (eDEBUG_CMD_IPC)` 调用 `DI_IPC_DebugInit()`，以及 `case 20 (0x14)` 用于 `debugS_mgrTask` 客户端心跳保活（最多 10 路槽位，1000 ms 轮询）。

**静态分析发现的 3 处 `auto_svc` 源码级缺陷**：
- **`power` 枚举错位**：`cmd_power_cb`（`0x1d64`）对子命令 `1`/`2` 填充 `nCmd = 0x10001` / `0x10002`（对应 `ePOWER_MSG_CMD_REQ_STATUS` / `ePOWER_MSG_EVT_STATUS`），但服务端 `MW_POWER_DebugCmd`（`0xc3200`）仅判断 `nCmd == 3` 构造模拟事件，并把 `nCmd` 直接入队 `power_mainTask`（后者只识别 `1` 与 `2`），导致 CLI 触发与服务端枚举不匹配。
- **`hlog` 帮助文案拼写偏差**：帮助信息写 `clr`，但代码实际执行 `strcmp(argv[1], "cli")`。
- **`tms_logger` 服务端未接线**：客户端发 `eCmd = 11`，而 `debugS_onDataReceived`（`0xc49b4`）中 `case 11` 直接跳至 `0xc4b7a` 打印 `Invalid cmd`。

### 1.2 `MW_DEBUG_Data_t` 报文结构与 Socket 传输层

反汇编 `libautomotive.so` 中的 `MW_DEBUG_sendCmd`（`0xc45a4`）、`debugS_onDataReceived`（`0xc49b4`）、`HLIB_SOCKET_OpenServer`（`0x1bc20`）与 `socket_client_Connect`（`0x1d9a8`）确认：

- **传输层**：IPv4 TCP（`AF_INET`, `SOCK_STREAM`），并非 Unix Domain Socket。服务端设置 `SO_REUSEADDR` 后绑定 **`0.0.0.0:<port>`（`INADDR_ANY`）**，`listen(fd, 5)`；客户端在 IP 为空时默认连接 **`127.0.0.1`**。
- **固定帧长**：**72 字节（`0x48`，`DEBUG_CMD_PAYLOAD_SIZE`）**：

| 偏移 | 长度 | 字段名 | 字节序与用途 |
|---|---:|---|---|
| `0x00..0x03` | 4 B | `eCmd` (`MW_DEBUG_CMD_e`) | `uint32_be`，模块路由号（0..13, 20） |
| `0x04..0x07` | 4 B | `nCmd` | `uint32_be`，模块内子命令号（或 `propId`） |
| `0x08..0x1F` | 24 B | `nParam1..nParam6` | 6 × `uint32_be` 通用参数 |
| `0x20..0x47` | 40 B | `szData[40]` | 原始 ASCII/字节数组，不做字节序转换（如 CAN 信号名） |

### 1.3 默认启动核查与 SELinux 访问控制审计

1. **启动代码无条件开启**：
   - `vendor/bin/hw/android.hardware.automotive.vehicle@2.0-service`：`OemVehicleHal::OemVehicleHal()` → `OEM_Init()`（`0x44639e`）默认调用 **`MW_DEBUG_initServer(65000)`** 及 `MW_MAIN_IpcInit(2)` → **`DI_IPCS_Init()`（端口 50001）**。
   - `vendor/bin/hw/android.hardware.broadcastradio@1.1-service`：`main()`（`0xcda4`）默认调用 **`MW_MAIN_DebugInit(1, 65002)`** → **`MW_DEBUG_initServer(65002)`**。
   - 两个服务的 init `.rc` 文件均显式声明了 `group ... inet`（授予 Linux `AID_INET` 组权限）。
2. **SELinux 策略的关键约束**（`vendor_sepolicy.cil:1513-1515`, `:1399-1401`, `:29`；`plat_sepolicy.cil:13802`）：
   ```cil
   (allow hal_vehicle_default node_28_0 (tcp_socket (node_bind)))
   (allow hal_vehicle_default port_28_0 (tcp_socket (name_bind name_connect)))
   (dontaudit hal_vehicle_default self (tcp_socket (read write create bind connect listen accept setopt)))
   (allow netd_28_0 hal_vehicle_default (tcp_socket (read write getopt setopt)))
   ```
   - `hal_vehicle_default`、`hal_broadcastradio_default`、`hal_audio_default` **均未被加入 `netdomain`**，而整个 `plat_sepolicy.cil` + `vendor_sepolicy.cil` 中仅 `netdomain` 拥有 `(allow ... self (tcp_socket (create bind listen accept ...)))`。
   - 固件开发者为规避 AOSP `neverallow` 对 HAL 域网络能力的限制，将 `self:tcp_socket` 设为了 **`dontaudit`**（静默拒绝不刷 AVC 日志）。
   - **安全与运行态含义**：
     - 若实机处于 **SELinux Enforcing**，上述 `0.0.0.0:65000/65002/50001` 的 TCP 套接字创建/监听将被内核 SELinux 钩子拦截（除非实机运行于 Permissive 或加载了额外运行态策略）。
     - 若实机处于 **Permissive**，由于监听地址为 `0.0.0.0` 且无身份认证，同机拥有 `INTERNET` 权限的应用（`untrusted_app` 属于 `netdomain`）或未隔离局域网对端在无防火墙阻断时可触达该调试端口。
   - **建议实机只读核验命令**：`getenforce && ss -tlnp | grep -E '50001|65000|65002'`。

### 1.4 `/system/bin/hmxuser` 与其他辅助二进制静态审计

- **`/system/bin/hmxuser`**（16,092 B，静态安全审计）：
  - 反汇编证实其为标准 AOSP `system/extras/su/su.cpp` 编译产物，文件权限 `04750`（`root:shell`），SELinux 标签 `u:object_r:su_exec:s0`（`vendor_file_contexts:123`）。
  - `main`（`0xb58`）仅校验 `getuid() == 0 (AID_ROOT) || getuid() == 2000 (AID_SHELL)`，不满足则打印 `"not allowed"` 并退出，无口令机制。
  - `plat_sepolicy.cil:6455, 14635-14648` 通过 `neverallow` 仅允许 `shell`/`dumpstate` 执行并域转换至 `su`。普通第三方应用被 **DAC (`04750`) + SELinux `neverallow` + `getuid()`** 三层严格隔离。
- **辅助工具与相邻 HAL 定位**：
  - **`vendor/bin/vca_app` + `vendor/lib/libvca.so`**：独立于 `libautomotive.so`，仅导出 `vca_initialize` / `vca_call_driver` / `vca_finalize`，通过 `ioctl` 访问 `/dev/vta`（Telechips 早期倒车视频/画面通道驱动）。
  - **`vendor/bin/SimfSDKTestDataPort`**：源路径 `vendor/humax/packages/library/SIMF/SimfSDK/test/SimfSDKTestDataPort.cpp`，为 Admeta iAP2/VFS External Accessory DataPort 测试工具（`AdmetaCreateIAP`/`AdmetaCreateDataPort`），非 MCU IPC 通道。
  - **`vendor/bin/vhal_prop_{get,set,cfg_get,monitor,print,event}`**（6 个工具）：源路径 `vendor/humax/automotive/appl/vhal_prop_*.cpp`，均为 HIDL `IVehicle::getService()` 命令行客户端；其中 `vhal_prop_event` / `vhal_prop_print` 与 VHAL 内部 `0x2E700006`（`VENDOR_PROP_TOOLS` → `OEM_PropTools_processCmd`）配合完成属性事件触发与打印。
  - **`vendor/bin/hw/android.hardware.automotive.audiocontrol@1.0-service`**：纯 AOSP 默认骨架（日志标签 `AudCntrlDrv`），`.data @ 0x4000` 为固定 20 项 `busForContext[0..19] = [-1, 0..18]`，`setBalanceTowardRight` / `setFadeTowardFront` **仅打印日志不触达任何硬件或 `libautomotive.so`**。真实车机音频 DSP/EQ/音量全部经由 `MW_AUDIO`。

---

## 2. U17 彻底解开：电源 / ACC / IGN / 电瓶状态全链路映射

### 2.1 MCU → `libautomotive.so` → `OemVehicleHal` 完整收发链路

```mermaid
flowchart LR
    App["原厂 App / CarSystemManager"] -->|"set(0x2140A019)"| VHAL_Set["OEM_POWER_processSet (0x44e704)"]
    VHAL_Set --> MW_PWR["MW_POWER_ReqStatus -> DI_POWER_ReqStatus"]
    MW_PWR -->|"OCF 0x0F / SCP 0x80"| MCU["MCU (/dev/tcc_ipc_micom)"]
    MCU -->|"OCF 0x0F / SCP 0x81 (9B/16B)"| DI_PWR["di_power_ipcCallback -> power_mainTask"]
    DI_PWR -->|"DIVA 0x20B00001 (stPowerInfo[10])"| CB_PWR["OemVehicleHal::cbPowerEvent (0x44dcf8)"]
    CB_PWR -->|"ucAcc+ucIgn"| P1["0x11400409 IGNITION_STATE"]
    CB_PWR -->|"ucIgn3"| P2["0x2140A01A VENDOR_POWER_IGN3_STATE"]
    CB_PWR -->|"ucDoor"| P3["0x16400B00 DOOR_POS (area=1)"]
    CB_PWR -->|"ucBattery"| P4["0x2140A018 VENDOR_POWER_BATTERY_STATE"]
    CB_PWR -->|"ucWakeup -> 表0x489680"| P5["0x11400A02 AP_POWER_BOOTUP_REASON"]
    CB_PWR -->|"nsBatteryVoltage (BE16)"| P6["property_set('vendor.lcd.power')"]
    CB_PWR -->|"ucCur/ucLastPowerMode + CRC32"| MW_SYS["MW_SYSTEM_Request(0x15)"]
    MW_SYS -->|"OCF 0x00"| CB_SYS["OemVehicleHal::cbSystemEvent (0x44b90c)"]
    CB_SYS --> P7["0x2140A020 CURPOWERSTATE + vendor.curPowerState"]
    CB_SYS --> P8["0x2140A021 LASTPOWERSTATE + vendor.lastPowerState + vendor.vhal.powerStateRcvd='true'"]
    App -->|"set(0x2140A021)"| SYS_SET["OEM_SYSTEM_processSet (0x44d320)"]
    SYS_SET -->|"MW_SYSTEM_Request(0x16) -> DI_SYSTEM_SavePowerState(OCF 0x00 SCP 0x0B)"| MCU
```

### 2.2 `stPowerInfo`（10 字节）字段与目标属性对照

反汇编 `mw_power.cpp`（`power_callback @ 0xc3014`）与 `Oem_power.cpp`（`cbPowerEvent @ 0x44dcf8`）确认结构体精确布局及映射逻辑：

| 字节偏移 | 字段名 | 映射目标 | 编码 / 变换规则 |
|---:|---|---|---|
| `[0]` | `ucAccState` | 与 `[1]` 组合 → `0x11400409` (`IGNITION_STATE`) | `Ign=1,Acc=0 → 5(START)`；`Ign=1,Acc=1 → 4(ON)`；`Ign=0,Acc=1 → 3(ACC)`；`Ign=0,Acc=0 → 1(LOCK)` |
| `[1]` | `ucIgnState` | 同上 | 同上 |
| `[2]` | `ucDoorState` | `0x16400B00` (`DOOR_POS`, `areaId=1`) | 直接映射 INT32 |
| `[3]` | `ucBatteryState` | `0x2140A018` (`VENDOR_POWER_BATTERY_STATE`) | 蓄电池状态分级码（INT32） |
| `[4..5]` | `nsBatteryVoltage` | **Android 系统属性 `vendor.lcd.power`**（`0x44e514`） | 大端 `int16` 格式化为 `"%d"`，**未映射为任何 VHAL 属性** |
| `[6]` | `ucWakeupState` | `0x11400A02` (`AP_POWER_BOOTUP_REASON`) | 经查表 `@ 0x489680`：`0..7→1`、`8→2`、`9→4`、`10..11→5` |
| `[7]` | `ucCurPowerMode` | 经 `MW_SYSTEM_Request(0x15)` → `0x2140A020` + `vendor.curPowerState` | 非零且变化时附 CRC32 转交 `MW_SYSTEM`，最终由 `cbSystemEvent @ 0x44c8fe` 发布 |
| `[8]` | `ucLastPowerMode` | 经 `MW_SYSTEM_Request(0x15)` → `0x2140A021` + `vendor.lastPowerState` | `cbSystemEvent @ 0x44bd62` 钳位至 `[4..8]`（越界回落 `6`），同步置 `vendor.vhal.powerStateRcvd="true"` |
| `[9]` | `ucIgn3State` | `0x2140A01A` (`VENDOR_POWER_IGN3_STATE`) | 直接映射 INT32 |

### 2.3 U17 冲突根因总结

1. **为什么 12 个原厂 App 调用 `CarSystemManager.getLastPowerState()` 正常工作，而原能力矩阵将 `0x2140A020/21` 标为未实现？**
   - 原矩阵沿用 4 字节小端字面量扫描，漏检了 Thumb-2 `movw`/`movt` 构造的常量；实际 `0x2140A020`（索引 365）与 `0x2140A021`（索引 364）不仅完整注册在 `kVehicleProperties`，而且具备双向读写链路（读：VHAL + `vendor.curPowerState`/`vendor.lastPowerState` 双写；写：`0x2140A021` → `OEM_SYSTEM_processSet` → `DI_SYSTEM_SavePowerState` 持久化至 MCU OCF `0x00` SCP `0x0B`）。
2. **标准 AOSP `AP_POWER_STATE_REQ` (`0x11410A00`) 与 `AP_POWER_STATE_REPORT` (`0x11410A01`) 的真实状态？**
   - Capstone 全量扫描 `OemVehicleHal`（`0x43f000..0x453800`）证实：
     - `0x11410A00` 除名称表外**仅出现在 `cbDebugEvent`（`0x44d8b8`，由 `auto_svc evt` 注入）**，MCU 电源/系统回调从不发布此属性。
     - `0x11410A01` 除名称表外**仅出现在 `OemVehicleHal::set`（`0x4459c2`）**，命中后立即跳转 `0x4459e2` 返回 `StatusCode::OK`（显式空操作，与 `VEHICLE_MAP_SERVICE`、`OBD2_FREEZE_FRAME_CLEAR` 同分支）。
   - **兼容性适配指导**：第三方应用/服务若需感知车机电源与点火状态，必须订阅 `IGNITION_STATE (0x11400409)`、`VENDOR_SYSTEM_CURPOWERSTATE (0x2140A020)`、`VENDOR_SYSTEM_LASTPOWERSTATE (0x2140A021)`、`VENDOR_POWER_BATTERY_STATE (0x2140A018)`（及系统属性 `vendor.curPowerState` / `vendor.lastPowerState` / `vendor.lcd.power`），不可依赖 `AP_POWER_STATE_REQ/REPORT`。

---

## 3. `libautomotive.so` 非 CAN IPC 路由架构与各模块剖析

### 3.1 双分区库一致性与三进程 IPC 拓扑

- **双分区对比**：`vendor/lib/libautomotive.so`（955,640 B）与 `system/system/lib/libautomotive.so`（964,696 B）构建哈希不同，但导出的 **787 个动态符号完全一致**（差集均为空）。
- **`DI_IPC_PROGRAMID_e`（`@ 0xe7280`）与三进程角色**（验证自 `MW_MAIN_IpcInit @ 0xc504c`）：
  - `0 = P_NONE`
  - `1 = P_RADIO` ← `broadcastradio@1.1-service` 调用 `MW_MAIN_IpcInit(1)` + `MW_MAIN_Init(0x001)` + `MW_MAIN_DebugInit(1, 65002)`（证实收音机 HAL 为真实 HUMAX 实现，非 AOSP 虚拟收音机）
  - `2 = P_AUDIO` ← `audio@2.0-service` 调用 `MW_MAIN_IpcInit(4)` + `MW_MAIN_Init(0x004)`，供同进程加载的 `vendor/lib/hw/audio.primary.tcc803x.so` 调用 `MW_AUDIO_ReqSetAudioOutputSource`/`ReqSetVolume`/`ReqSetAudioMute`/`ReqSetAudioInputState`
  - `3 = P_VHAL` ← `vehicle@2.0-service` 调用 `MW_MAIN_IpcInit(2)`（先启动 `DI_IPCS_Init` 监听 **`TCP 0.0.0.0:50001`**，再注册为客户端 `P_VHAL`）+ `MW_MAIN_Init(0x7ee)`（初始化除 Radio 与 NVM 外的全部 9 个 MW 模块）
  - `4 = P_DAEMON`（预留）
- **MCU 物理传输层**：`DI_IPCS` 仅在 `vehicle@2.0-service` 内通过 `DI_MCP_Init`（`P_MCP_TX_Task` / `P_MCP_RX_Task`，带 CheckSum 校验）→ `DRV_IPC_Init` 独占读写 **`/dev/tcc_ipc_micom`**。

### 3.2 `DI_IPC_MODULEID_e` 路由表与重点非 CAN 模块详情

完整 14 项枚举、OCF、ScpMax、ProgramID、符号计数与初始化位掩码见 [`non_can_modules.csv`](non_can_modules.csv)。关键非 CAN 模块核查要点如下：

1. **`DI_SYSTEM`（26 导出符号）+ `MW_SYSTEM`（3 导出符号），OCF `0x00`**：
   - 涵盖 RTC 读写（`DI_SYSTEM_GetRtc`/`SetRtc`）、VIN 与版本查询（`RequestVIN`/`RequestMicomVersion`/`RequestHwVersion`/`RequestA7sVersion`/`SaveSystemVersion`）、HMI 生命周期握手（`SetHmiBootDone`/`SetHmiAlive`/`SetHmiActive`/`SetHmiInActive`/`SetHmiGuiReady`）、复位与升级（`RequestMicomReset`/`RequestModemReset`/`RequestUpgrade`/`RequestUpgradeCpu`/`SetR5SignatureFailRet`）、背光模式与存储（`SetLcdBrightMode`/`RequestLcdSettingStore`）、电源状态持久化（`SavePowerState`/`RequestPowerState`）及通用透传（`DI_SYSTEM_SndData`）。
2. **`MW_AUDIO`（54）+ `PAL_AUDIO`（37）+ `DI_AUDIO`（34）= 125 导出符号（含内部符号 140+），OCF `0x02`**：
   - 完整接管车机外部 DSP/功放控制：多源音频路径切换（`SetPath`/`SetAudioOutputMode`）、音量与静音（`SetVolume`/`SetMute`/`SetRearMute`/`SetMicMute`/`SetPdcMute`/`GetLastVolume`）、音效与均衡（`SetTone`/`SetPosition`[Fader/Balance]/`SetEqualizer`/`SetFlatEQ`/`SetTuningEQ`/`SetLoudness`）、随速音量与场景衰减（`SetSDVC`/`SetDucking`/`SetQuietMode`/`SetAttenDurCamAct`/`SetAttenDurNaviGuide`/`SetNaviGuideDurCall`/`SetStartUpMaxVolume`）、按键提示音与 AUX 检测（`SetBeep`/`StartChime`/`StopChime`/`GetAuxStatusAsync`）。
3. **`MW_RADIO`（37）+ `DI_RADIO`（11）= 48 导出符号，OCF `0x03` → `P_RADIO`**：
   - 完整实现 AM/FM 调谐（`TuneTo`/`TuneUp`/`TuneDown`/`TuneCancel[Mute]`）、搜台与快搜（`SeekUp`/`SeekDown`/`SeekFastUp`/`SeekFastDown`/`SeekTPSearch`/`SeekPTYSearch`）、扫台（`Scan`/`ScanCancel[Mute]`）、电台列表刷新（`UpdateListStart`/`Cancel`）、RDS 字符集与 IFBW/SAD（`GetRdsCharacterSet`/`GetIFBWValue`/`SetSADMode`）及天线供电（`DI_RADIO_SetPowerAntenna`）。
4. **`DI_CHIME`（5 导出符号），OCF `0x14`（`M_CHMIME` [源码拼写]，ScpMax `0x03`）**：
   - **初始化位置**：不在 `DI_Init` 位掩码中，而由 **`MW_AUDIO_Init`（`0xb91fc`）隐式调用 `DI_CHIME_Init()`**。
   - **3 条 MCU 指令**：
     - `DI_CHIME_SetPas(pattern, spkType)` → OCF `0x14` **SCP `0x00`**，2 字节载荷 `[pattern, spkMask]`（`spkType 1..4` 映射位掩码 `0x01/0x02/0x04/0x08`），用于**倒车雷达 PAS 分区蜂鸣器发声**。
     - `DI_CHIME_SetBeep(beep)` → OCF `0x14` **SCP `0x01`**，1 字节载荷 `[beep]`。
     - `DI_CHIME_SetVibration(mode, val16, param)` → OCF `0x14` **SCP `0x02`**，4 字节载荷 `[mode, val_hi, val_lo, param]`。
5. **`/dev/ttyAMA4` 归属彻底查清：`MW_TMD`（工厂测试模式 UART 桥接）**：
   - `MW_TMD_Init`（`0xc3364`，由 `vehicle@2.0-service` 的 `MW_MAIN_Init(0x7ee)` 中 bit 10 启动）创建接收线程 `tmd_readTask`（`0xc37a8`）与主循环 `tmd_mainTask`（`0xc3434`），同时注册 `DI_TMD`（OCF `0x15`）和 `DI_DIAG`（OCF `0x0E`）回调。
   - `tmd_readTask` 启动休眠 5000 ms（`0x1388`）后，以 `O_RDWR | O_NOCTTY`（`0x102`）打开 **`/dev/ttyAMA4`**，调用 `cfmakeraw` + `cfsetispeed/cfsetospeed(B115200 [0x1002])` + `tcflush(TCIOFLUSH)` + `tcsetattr(TCSANOW)`，循环读取长度前缀帧（`PacketLen=(%d)`）投递至 `qMwTmd`，实现工厂产线串口 ↔ MCU TMD/DIAG ↔ VHAL `0x21700004`/`0x21700005` 双向桥接。这也与 `factory_uart.rc` 中 `chown vehicle_network system /dev/ttyAMA4; chmod 0660` 权限完全吻合。
6. **`DI_BLE`（OCF `0x11`）、`DI_TMS`（OCF `0x13`）、`DI_CAMERA`（OCF `0x12`）、`DI_KEY`（OCF `0x08`）、`DI_NVM`（OCF `0x0A`）**：
   - BLE / TMS / CAMERA 均遵循 `MW_*_Request` → `DI_*_Request/SetEtc` → `DI_IPCC_Write` 透传模式；`M_NVM` 虽保留枚举 5（OCF `0x0A`），但在 `DI_IPC_GetProgramIdByOcf` 中未映射且库内无导出符号。

---

## 4. 冲突 B1 / B16 确定性复核（10+ 私有命令通道）

### 4.1 原静态判据冲突的根因

对 230717 `vendor/bin/hw/android.hardware.automotive.vehicle@2.0-service` 的结构分析证明：
- 全部 **407 个注册属性**存放在 `.bss` 段全局变量 `kVehicleProperties`（基址 `0x4a0b90`，项数 `0x197`，步长 `0xa8`），运行时由静态构造函数 `__cxx_global_var_init`（`0x34dc0..0x6617c`）逐项初始化。
- ARM32 Thumb-2 编译器使用 **`movw` + `movt`** 将 32 位属性 ID 拆分编码进两条指令的立即数位域，因此在二进制文件中**不存在 4 字节小端连续字面量**；此前仅 CAN 属性因另在 `.rodata` 信号表中出现而被命中，导致所有非 CAN 私有通道（`0x2170A8xx`、`0x2170A0xx`、`0x21700004/05`、`0x2140A020/21`）误报为 0 命中。

### 4.2 全量复核汇总（完整地址与索引见 [`private_cmd_channels_b16.csv`](private_cmd_channels_b16.csv)）

| 通道族 | TX 命令属性（索引） | RX 事件属性（索引） | `OemVehicleHal` TX / RX 处理函数 | 载荷信封格式 |
|---|---|---|---|---|
| **BLE** | `0x2170A801` `VENDOR_BLE_CMD` [358] | `0x2170A002` `VENDOR_BLE_EVENT` [359] | `OEM_BLE_processCmd` (`0x44b684`) / `cbBleEvent` (`0x44b50c`) | 8B 大端头：`[id:u32be][len:u32be][data]` |
| **TMS** | `0x2170A803` `VENDOR_TMS_CMD` [360] | `0x2170A004` `VENDOR_TMS_EVENT` [361] | `OEM_TMS_processCmd` (`0x44b89c`) / `cbTmsEvent` (`0x44b6f4`) | 8B 大端头：`[id:u32be][len:u32be][data]` |
| **SYSTEM** | `0x2170A805` `VENDOR_SYSTEM_CMD` [362] | `0x2170A006` `VENDOR_SYSTEM_EVENT` [363] | `OEM_SYSTEM_processCmd` (`0x44d0b8`) / `cbSystemEvent` (`0x44b90c`) | 8B 大端头：`[id:u32be][len:u32be][data]` |
| **CAMERA** | `0x2170A807` `VENDOR_CAMERA_CMD` [366] | `0x2170A008` `VENDOR_CAMERA_EVENT` [367] | `OEM_CAMERA_processCmd` (`0x44d774`) / `cbCameraEvent` (`0x44d5fc`) | 8B 大端头：`[id:u32be][len:u32be][data]` |
| **AUDIO** | `0x2170A809` `VENDOR_AUDIO_CMD` [368] | `0x2170A010` `VENDOR_AUDIO_EVENT` [369] | `OEM_AUDIO_processCmd` (`0x44d52c`) / `cbAudioEvent` (`0x44d3b4`) | 8B 大端头：`[id:u32be][len:u32be][data]` |
| **CAN_TP** | `0x2170A816` `VENDOR_CAN_TP_CMD` [370] | `0x2170A017` `VENDOR_CAN_TP_EVENT` [371] | `OEM_CAN_sendTpData` (`0x44727c`) / `cbCanEvent` (`0x4481e6`) | ISO-TP 多帧字节流 |
| **FACTORY_TMD** | `0x21700004` `VENDOR_FACTORY_TMD` [390] | 双向复用 `0x21700004` | `OEM_TMD_processCmd` (`0x44ea04`) / `cbTmdEvent` (`evtId=2 @ 0x44e798`) | 原始 TMD 字节流 |
| **DIAGNOSIS** | `0x21700005` `VENDOR_DIAGNOSIS` [391] | 双向复用 `0x21700005` | `OEM_TMD_processDiagCmd` (`0x44ea74`) / `cbTmdEvent` (`evtId=0x14 @ 0x44e81e`) | `[0]=nScp(u8)`, `[1..]=payload` |
| **PROP_TOOLS** | `0x2E700006` `VENDOR_PROP_TOOLS` [392] | 内部打印/事件生成 | `OEM_PropTools_processCmd` (`0x44eaf8`) | `vhal_prop_*` 工具序列化指令 |
| **SYSTEM_LUT** | `0x2170B107` `VENDOR_SYSTEM_LUT_VALUES` [381] | — | `OEM_SYSTEM_processSet` → `MW_SYSTEM_Request(0x46)` | 背光 LUT 字节表 |
| **OBD2 (补充)** | `0x11E00D00..03` [95..98] | — | 仅 AOSP 默认骨架（`CLEAR` 直接返回 OK，无 MCU/CAN 注入） | — |

---

