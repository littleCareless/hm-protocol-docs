# 凯酷 230717 · 四大深度补盲专题（A7S / 非 CAN / 318 空映射 Rx / Android 旁路）

适用范围为 HUMAX GEN5W，DL3N T3113C，Android 9，版本 `DL3N.CHN.SOP.T.V1.0.230717`（DL3C 静态分支）。本专题承接 [f222 调查与只读 SDK 基线](../f222_sdk_230717/README.md)，对首轮 29 项盘点留下的四类高价值盲区开展深度静态结构核查与仿真验证。**尚无实车回传日志验证**，其他车型、选装及固件版本须单独核对。

- **证据分级**：`[已确认]`（CONFIRMED）对应反汇编、DTB/CIL/字节码或 Unicorn 仿真直接结果；`[推导]`（DERIVED）对应结构关系推断；`[待实车验证]`（UNKNOWN）对应依赖实机引导参数或运行态行为的核验项。

## 四大专题与数据表索引

| 专题 | 报告 | 核心定案 | 配套数据表 |
|---|---|---|---|
| **1. A7S 辅助系统与 R5/A7S 日志捷径** | [a7s_and_logs.md](a7s_and_logs.md) | `a7s_root.img` 内 `hmx_protocol.so` 与 A53 `libautomotive.so` 的 MCP 帧和 CRC-32/MPEG-2 逐字节同构（26 RX / 6 TX + Backup RAM `0xC003FC18`）；原厂 `boot.img` 启参为 `androidboot.selinux=permissive`，开机每 15 分钟经 `capmem` 将 2 MiB R5 共享内存日志落盘到 `/storage/emulated/0/r5a7log/`，普通 App 持 `READ_EXTERNAL_STORAGE` 经 `sdcardfs` 可读 | [a7s_hmx_protocol.csv](a7s_hmx_protocol.csv)（95 条）· [a7s_logs_shm.csv](a7s_logs_shm.csv)（15 条） |
| **2. 非 CAN IPC、`MW_DEBUG` 与 U17/B16 定案** | [non_can_ipc_and_u17_b16.md](non_can_ipc_and_u17_b16.md) | **彻底解开 U17**：`0x2140A020/21` 已完整注册并由 MCU（OCF `0x0F` / SCP `0x81`）闭环驱动，同时输出 `IGNITION_STATE (0x11400409)`、`BatteryState (0x2140A018)`、`Ign3State (0x2140A01A)`；**彻底闭合 B1/B16**：Unicorn 全量还原 `.bss` 407 项 `kVehicleProperties`，10+ 私有命令通道均已注册且具完整 TX/RX 闭环；厘清 `auto_svc` 17 条命令、TCP `65000/65002/50001` 拓扑、`DI_CHIME`（OCF `0x14`）及 `/dev/ttyAMA4`（`MW_TMD` 产线串口） | [auto_svc_cmds.csv](auto_svc_cmds.csv)（19 条）· [non_can_modules.csv](non_can_modules.csv)（15 条）· [private_cmd_channels_b16.csv](private_cmd_channels_b16.csv)（26 条） |
| **3. 318 条空映射 Rx 信号消费链** | [unmapped_rx318.md](unmapped_rx318.md) | Unicorn 逐比特仿真证实 **318/318 在 `libautomotive.so` 中全部真实解析进缓存（0 条空壳）**；其中 5 条（`ACU11_0x5A0`）现成走 `0x2E705003` 整帧透传（P0），**52 条（15 帧）属于 P1 最高可行性**——与已映射信号同帧（确定 R5 已在转发），含 **12V 电瓶 SOC、左右转向灯、四门锁、钥匙电量、制动液、发动机扭矩/点火开关、前机盖与四窗防夹**；其余 261 条（含水温/油温/连续油位/泊车雷达/L2 告警）为 P2/P3 | [rx318_audit.csv](rx318_audit.csv)（318 条）· [rx318_high_value.csv](rx318_high_value.csv)（116 条） |
| **4. Android 旁路通道与扩展鉴权** | [android_bypass_and_extensions.md](android_bypass_and_extensions.md) | 查清 `CarServiceExtension` 真实架构：`CarAudioManagerEx`（零权限读 0..21 音源/静音/电源态）、`CarUxRestrictionsManager`（零权限）、`CarDrivingStateManager`（`normal` 权限免车速弹窗读 `PARKED/IDLING/MOVING`）及 `CarSystemManager`/`CarTMSManager`/`CarInfoManager`/`CarAudioManager` 均可经 `CarEx.createCar` 只读接入；检出 **567 条厂商私有广播**（325 条零权限可被动监听）；修正 0.1.1 两项 `USM_CLU_THEME` 表名缺陷（`Settings.System`）；梳理 61 项 `CarUSMService` 自动同步键与 SELinux `untrusted_app_28_0` 放行的 `SystemProperties` 白名单；证实 IMU HAL 为空壳、UM220 GNSS 为真实硬件 | [car_extensions_auth.csv](car_extensions_auth.csv)（46 条）· [vendor_broadcasts.csv](vendor_broadcasts.csv)（567 条）· [vendor_settings_props.csv](vendor_settings_props.csv)（580 条）· [peripherals_and_keys.csv](peripherals_and_keys.csv)（26 条） |

## 离线交叉核验与边界说明

- 运行 `python3 scripts/check_f223.py` 可在不依赖任何本地固件的前提下，校验本目录全部 11 张 CSV（共 1,823 行记录）、全部本地链接，以及 `rx318_audit.csv` 与 [f222 781 行信号表](../f222_sdk_230717/signals.csv) 中 318 条零映射 Rx 信号的逐条一致性。
- 本专题与 [仓库许可](../../LICENSE) 及 [安全与隐私要求](../../SECURITY.md) 一致：仅公开研究文字与结构化数据表，不分发原厂固件镜像、反编译源码、签名材料、APK/AAR 安装包、原始设备日志或个人可识别数据。
