# DL3C 318 条“空映射 Rx 信号”真实解析与消费链核查

> 核查对象：原厂 `T3113C 230717`（DL3C 车型分支）
> 输入基线（只读核验）：
> - `vendor/lib/libautomotive.so`（SHA256 `a68e2d74dac54ec3...`，955,640 B）
> - `vendor/bin/hw/android.hardware.automotive.vehicle@2.0-service`（SHA256 `73c53c29694d534e...`，4,790,408 B）
> - 781 行信号总表：[signals.csv](../f222_sdk_230717/signals.csv)
>
> 方法：基于 Unicorn ARM Thumb-2/NEON 仿真逐帧逐位探测 + Capstone 全函数静态调用图与硬编码枚举扫描。

---

## 1. 核心结论与统计总览

1. **真实解析性：318/318 全部在 `libautomotive.so` 中真实实现，0 条空分支、0 条他车型残留。**
   - `CAN_PARSE_GetRxFrameNum_DL3C` (`0x6c0b4`) 返回 `108`（有效 `frame_id` 为 `1..107`，共 107 帧）。
   - `CAN_UTIL_GetRxSignalName_DL3C` 与 `vehicle@2.0-service` 的 DL3C Rx 单信号映射表（`0x472988..0x473f0c`）**严格 1:1 对应 459 条 Rx 信号**（141 条非零映射 + **318 条零映射**，分布在 **92 个 CAN 帧**中，多 0 条、少 0 条）。
   - 经 Unicorn 对全部 318 条信号执行 64-bit 单比特探针实测：
     - **318/318** 在 `CAN_PARSE_GetRxSignalData_DL3C` (`0x6c2c0`) 中有真实解析 case，返回成功（`0`），并具备精确的起始字节/位、位长与字节序（均为单字节或 Intel 小端）；
     - **318/318** 在 `CAN_PARSE_ReceivedFrameData_DL3C` (`0x73d30`) 中，当 R5 发来对应 8 字节 CAN 帧时，真实执行 `vld1.8/vst1.8` 将整帧 8 字节写入 `CAN_Data_t` 内存缓存（`+0x14`），并按逐位掩码比对置位 `changed_flags`（`+0x0c`）；
     - **`GetRxSignalData` 提取位集合 vs `ReceivedFrameData` 变化触发位集合：318/318 零差异。**

2. **消费链核查：除 `ACU11_0x5A0` 整帧透传（5 条）外，其余 313 条在原厂运行态均无任何业务消费者。**
   - **已解析且存在消费者（① 类）：5 条**。`ACU11_0x5A0`（`fid=50 / 0x32`）的 5 条信号（`CF_PasBkl_Stat`, `CF_SWL_Ind`, `CF_Acu_FltStat`, `CF_Acu_Dtc`, `CF_Acu_NumOfFlt`）虽在 VHAL 单信号表（`0x473624..0x473654`）填 `0x0`，但整帧在 `OEM_CAN_GetPropertyId_byCanRxFrameId_DL3C`（`0x44a194`，表偏移 `0x473f0c`）映射到 **`0x2E705003` (`VENDOR_CANRX_AIRBAG_CONTROL_DATA`, area=0)**。`OemVehicleHal::cbCanEvent`（`0x447676`, `0x4483ae..0x448412`）直接拷贝 8 字节载荷经 `setPropertyFromVehicle` 上报，上层由 `CarSystemManager.getAirbagData()` 与 `com.humaxdigital.automotive.vcrm` 消费。
   - **已解析进缓存但 VHAL 未映射（② 类）：313 条**（含 1 条特殊 Urgent 信号）。
     - **特殊发现 — `GW_DATC_E_00_0x5E / DATC_Beep1Mode` (`0x2b0001`)**：在 `libautomotive.so` 的 `CAN_PARSE_IsUrgentSignal_DL3C`（`0x6c15c`）中被硬编码为全车仅有的 4 个 Urgent 紧急信号之一（另 3 个均为已映射信号），变化时会绕过 50ms 定时器、立即通过 `OSAL_MSG_Send`（type=5）→ `mwcan_palCallback` → `DIVA_PostMessage` 推送给 VHAL；但到达 `OemVehicleHal::cbCanEvent` 后因 VHAL 单信号表（`0x473564`）为 `0x0` 仍被直接丢弃。
     - **其余 312 条**：每 50ms 由 `mwcan_mainTaskPv` 通过 `PAL_CAN_IsChangedFrameData` / `PAL_CAN_GetChangedFrameData` 将整帧 8 字节与 64-bit `changed_flags` 无过滤推送到 `OemVehicleHal::cbCanEvent`；`cbCanEvent` 逐位调用 `OEM_CAN_GetPropertyId_byCanRxSignal_DL3C`（`0x44a120`），该函数在 `0x44a15a..0x44a162` 明确跳过 `prop_id == 0` 返回 `1`，`cbCanEvent` 随即在 `0x44794e` 跳过该信号，**甚至不会调用 `MW_CAN_GetRxSignalData_INT32` / `FLOAT`**。
   - **`libautomotive.so` 内部其余模块消费核查：0 处**。扫描 `libautomotive.so` 全部 870 个函数（含 `.gnu_debugdata` 104 个静态函数与 `.ARM.exidx`），`MW_AUDIO`、`DI_CHIME`（`chime_ipc_Cb`）、`MW_TMS`/`DI_TMS`、`DI_DIAG`/`MW_TMD`、`MW_SYSTEM`、`MW_POWER`、`MW_CAMERA`、`MW_BLE`、`MW_RADIO` **均 0 次**调用 `MW_CAN_*`、`PAL_CAN_*`、`DI_CAN_*` 或 `CAN_PARSE_*`，各自走独立 IPC 模块通道。唯一读取缓存的内部代码仅限调试链：`MW_CAN_DebugCmd`（`0x221f4`，由 `auto_svc` 经 `MW_DEBUG_sendCmd` 触发）与 `palcan_onCanFrameDataReceived`（`0x23a60`，仅在 `HLIB_LOG_IsPrintable(0x40, 2)` 打开时打印）。
   - **其余 vendor / system 二进制核查：0 处业务消费**。扫描 `/vendor` 下全部 11 个链接 `libautomotive.so` 的二进制，仅 `vehicle@2.0-service` 导入了 `MW_CAN_*`（`auto_svc` 仅导入 `MW_DEBUG_*`）；`vehicle@2.0-service` 的 OEM 代码区（`0x440000..0x4537d4`）对 318 条信号枚举值的硬编码引用为 **0 处**。`system/system/lib/libautomotive.so` 的 22 个 DL3C 函数体积与 vendor 版完全一致，且 system 分区无其它二进制引用。
   - **仅为共享枚举/他车型残留（③ 类）：0 条**。

| 工程分类 | 信号条数 | 涉及帧数 | 说明 |
|---|---:|---:|---|
| ① 已解析且存在消费者 | **5** | 1 | `ACU11_0x5A0` 整帧映射到 VHAL `0x2E705003` (`VENDOR_CANRX_AIRBAG_CONTROL_DATA`) |
| ② 已解析进缓存但 VHAL 未映射 | **313** | 91 | 其中 1 条（`DATC_Beep1Mode`）有底层 Urgent 急推但 VHAL 丢弃；**52 条**与已映射信号同帧（R5 确定转发），**261 条**位于纯空映射帧 |
| ③ 仅为共享枚举/无解析逻辑 | **0** | 0 | `CAN_UTIL_GetRxSignalName_DL3C` 与 `CAN_PARSE_*_DL3C` 严格闭合，无空分支 |
| **合计** | **318** | **92** | 完整明细见 [rx318_audit.csv](rx318_audit.csv) |

---

## 2. 为什么没进 VHAL：双总线结构与跨 6 车型对照

DL3C 的 107 个 Rx 帧按 `frame_id` 清晰分为两段，且各自按 CAN ID 严格降序排列：

| 分段 | `frame_id` 范围 | CAN ID 范围 | 总帧数 | 含空映射帧数 | 空映射信号数 | 特征 |
|---|---|---|---:|---:|---:|---|
| M-CAN / 网关专发主机帧 | `1..46` (`0x01..0x2E`) | `0x59A → 0x051` | 46 | 32 | 127 | 14 帧全映射、14 帧部分映射（49 空）、18 帧全空（78 空） |
| C-CAN / B-CAN 原生广播帧 | `47..107` (`0x2F..0x6B`) | `0x5CF → 0x010` | 61 | 60 | 191 | 仅 3 帧被 VHAL 使用（`ACU11_0x5A0` 整帧、`EMS11_0x316` 1 条、`ACU13_0x10` 整帧+1 条）；58 帧全空（183 空） |
| **合计** | `1..107` | — | **107** | **92** | **318** | — |

未进入 DL3C VHAL 的四大结构性原因：
1. **M-CAN 替代了 C-CAN 同义信号**：车速（`0x56E`）、里程（`0x56E`）、低油量与续航（`GW_CLU_PE_0x158` 的 `CF_Clu_DTE_0` → `0x21406017`）、车外温度（`CLU_HU_PE_01_0x1DF` 的 `Clu_OutTempC/F`）、四门/天窗/大灯/四窗精细开度/USM 均已优先走 M-CAN 映射，故 C-CAN 上的 `CLU13_0x50C` (`CF_Clu_DTE_1`)、`CLU15_0x52A` (`CF_Clu_DisplaySpeed_1`)、`CLU11_0x4F1`、`DATC_P_02_0x531`、`CGW1/2/4`、`TCU_DCT13_0x162` (`Cluster_Engine_RPM`)、`SAS11_FS_0x2B0` 等全部置 `0x0`。
2. **原厂车机无对应 UI 需求（全平台统一 DBC 导入）**：跨 `vehicle@2.0-service` 内全部 6 个车型（`DU2`, `DN8C`, `CN7C`, `DL3C`, `DU2EV`, `NPPE`）核对，这 318 条信号中有 **314 条在全部 6 个车型里都从未映射**，仅 **4 条**在它车型有映射：`DATC_AmbientTempC`（DN8C）、`DATC_AmbientTempF`（DU2/DN8C/DU2EV）、`CF_BCW_USM`（DU2/CN7C/DU2EV）、`CF_Clu_TripUnit`（DU2EV）。蓄电池 IBS、水温/变速箱油温/目标挡位/瞬时油耗/节气门、油量百分比、泊车雷达、转向灯、门锁、底盘动力学、L2 实时告警与胎压警告灯均属于“DBC 完整生成解析代码、但车机业务未接入 VHAL”。
3. **整帧映射替代单信号**：`ACU11_0x5A0` 5 条信号改走 `0x2E705003` 整帧透传。
4. **C-CAN 单信号探针帧特征**：`fid=47..107` 中多达 39 个帧在 DL3C 解析器里仅定义了 **1 条**信号（如 `WHL_SPD11_0x386` 仅定义 `WHL_SPD_FL` 左前轮速而无其余三轮；`YRS11/12`、`ESP12`、`MDPS12`、`SCC11/12`、`LKA11/12`、`FCA11`、`HDA11` 等均如此），说明该段源自 VCRM/远程诊断或平台通用采集矩阵，而非完整的底盘 HUD 设计。

---

## 3. 重点高价值未映射信号深挖摘要

完整 116 条逐项位段、消费方、未进 VHAL 原因与接入建议见 [rx318_high_value.csv](rx318_high_value.csv)。按**工程落地优先级（R5 转发确定性）**归纳如下：

### P0 — 现成可用，无需修改固件（5 条）
- **`ACU11_0x5A0`**（CAN ID `0x5A0`, `fid=50`）：`CF_PasBkl_Stat`（Byte3.Bit6, 1b）、`CF_SWL_Ind`（Byte4.Bit0, 2b）、`CF_Acu_FltStat`（Byte4.Bit2, 2b）、`CF_Acu_Dtc`（Byte5.Bit0, 16b LE）、`CF_Acu_NumOfFlt`（Byte7.Bit0, 8b）。直接通过现成 VHAL 属性 `0x2E705003` (`VENDOR_CANRX_AIRBAG_CONTROL_DATA`, area=0) 获取 8 字节载荷解包即可。

### P1 — 最高可行性：同帧已有已映射信号，R5 确定已在转发（15 帧共 52 条，精选高价值项）
因为 R5 按 8 字节整帧上报 A53，同帧中已映射信号正常工作即证明该帧实时进入 `CAN_Data_t` 缓存；未来自有固件仅需在 VHAL 补映射表或扩展通道即可读取，**无需改动 R5 固件**：
- **蓄电池 SOC & 左右转向灯 — `GW_HU_PE_09_0x19F`**（同帧已映射 2 条：`C_StrgWhlHeatingOpt`, `CF_Gway_ADrLOptInfo`）：
  - `Batt_SoC`（`0x0a0003`, Byte1.Bit0, 8b）—— **M-CAN 现成 12V 蓄电池 SOC！** 另有 `Batt_SoCWarningAlertMsgReq`（Byte0.Bit0, 2b）、`Batt_SoCWarningValue`（Byte3.Bit0, 8b）、`ICUPowerAutoCutMode`（Byte2.Bit0, 2b）；
  - `CF_Gway_TurnSigLh_0`（`0x0a0007`, Byte5.Bit4, 2b）、`CF_Gway_TurnSigRh_0`（`0x0a0008`, Byte5.Bit6, 2b）—— 左右转向灯状态。
- **四门锁 & 钥匙电池 & 制动液 & 雾灯 — `GW_HU_PE_06_0x17F`**（同帧已映射 13 条：四门/尾门/天窗/远近光/自动大灯/雨刮等）：
  - `DoorLock_DrvDrUnLkSta` / `Asst` / `RrLft` / `RrRt`（`0x0f0005..08`, Byte1.Bit0/2/4/6, 各 2b）—— 四门锁状态；
  - `C_FOBBatteryStatusInfo`（`0x0f0015`, Byte5.Bit0, 2b）—— 钥匙电量；`C_BrakeFluidSw`（`0x0f0016`, Byte5.Bit2, 2b）—— 制动液低告警；`ExtLamp_FrFgLmpSta`（Byte3.Bit2, 2b）、`ExtLamp_ExtrnlTailLmpSta`（Byte3.Bit0, 2b）。
  - 注：同帧 `C_*WindowOpenState`（Byte4）已被 `0x1A0` 的精细开度替代。
- **四窗动作 & 防夹故障 — `GW_HU_PE_10_0x1A0`**（同帧已映射 6 条：四窗精细开度、防夹选装等）：
  - `C_{Drv,Ast,RL,RR}WdwErrAntiPinch`（`0x090001..04`, Byte0.Bit0/2/4/6, 各 2b）；
  - `C_{Drv,Ast,RL,RR}WindowActState`（`0x090007..0a`, Byte2..3, 各 4b）。
- **发动机扭矩 / 断油滑行 / 点火开关 — `EMS11_0x316`**（同帧 `N` 已映射 `ENGINE_RPM`）：
  - `TQI_ACOR`（`0x590003`, Byte1.Bit0, 8b）、`PUC_STAT`（`0x590002`, Byte0.Bit3, 1b）、`SWI_IGK`（`0x590001`, Byte0.Bit0, 1b）。
- **前机盖开关 & 远程启动 — `GW_HU_PE_01_0x15E`**（同帧已映射 4 条）：`C_HoodSw`（`0x1a0005`, Byte6.Bit6, 2b）、`TMU_RmtEngRunSta`（`0x1a0002`, Byte2.Bit0, 2b）。
- **后方交叉碰撞实时告警 — `GW_CarInfo_PE_0x16A`**（同帧 `C_AV_Tail` 已映射）：`RCCA_WarnRH`（Byte6.Bit0, 2b）、`RCCA_WarnLH`（Byte6.Bit6, 2b）。

### P2 — 高可行性：纯空 M-CAN 网关专发帧（18 帧共 78 条，需实车验证 R5 转发）
- **6 路泊车雷达距离 — `GW_PDW_PE_00_0x166`**（`fid=25`）：`CF_Gway_PasDisplay{FLH,FRH,FCTR,RCTR,RLH,RRH}`（Byte0..2, 各 3b）+ `CF_Gway_PasDisplayDst`（Byte7.Bit0, 4b）+ `C_PASOption`（Byte0.Bit0, 2b）。优先于 C-CAN `PDW11_0x436` 验证。
- **L2 智驾实时告警 & 6 路雷达蜂鸣 — `GW_WARNING_PE_01_0x167`**（`fid=24`, 14 条）：`TakeOverReq_M`、`CF_VSM_Warn_M`、`CF_HDA_InfoDisplay_M`、`CF_HDA_InfoDisplay2_M`、`CF_LKA_HandsOff_Snd_M`、`Lkas_LH/RH_Warning`、`FCA_WrngSndSta_M` 及 6 路 `Pas_Spkr_*_Alarm`。
- **转向灯拨杆与实际点亮 — `GW_HU_PE_07_0x19D`**（`fid=12`, 4 条）：`C_TSigLhSw` / `RhSw`（Byte4.Bit4/6, 2b）、`Lamp_TrnSigLmpLftActiveSt` / `RtActiveSt`（Byte5.Bit4/6, 2b）。
- **Urgent 空调按键蜂鸣 — `GW_DATC_E_00_0x5E`**（`fid=43`, 1 条）：`DATC_Beep1Mode`（`0x2b0001`, Byte0.Bit0, 2b, `IsUrgent=True`）。

### P3 — 中可行性：纯空 C-CAN/B-CAN 广播帧（58 帧共 183 条，依赖 R5 路由放行）
以下全部在 `libautomotive.so` 中有完整位域解析，但因整帧无 VHAL 映射且属 C-CAN/B-CAN 段，需先在实车核实 R5 是否透传至 A53：
- **蓄电池 IBS**：`CGW_IBS1_0x478`（`BS1_IBAT_Conversion` Byte0.0 18b LE、`BS1_VBAT` Byte2.2 14b LE、`BS1_TBAT` Byte4.0 9b LE 等 7 条）、`CGW_IBS2_0x479`（`BS2_SOC` Byte0.0 8b、`BS2_OCV` Byte2.0 12b LE、`BAT_SOH` Byte4.0 8b、`BAT_SOF` Byte5.0 8b 等 11 条）、`EMS14_0x545`（`L_MIL` Byte0.1 1b、`VB` Byte3.0 8b）。
- **发动机与变速箱**：`EMS12_0x329`（`TEMP_ENG` 水温 Byte1.0 8b）、`TCU11_0x111`（`G_SEL_DISP` Byte1.0 4b、`TEMP_AT` 变速箱油温 Byte4.0 8b）、`TCU13_0x113`（`CF_Tcu_TarGr` 目标前进挡位 Byte2.4 4b）、`EMS20_0x200`（`FCO` 瞬时喷油 Byte0.0 16b LE）、`EMSV13_0x4E5`（`TPS_SP` 节气门开度 Byte3.0 8b）。
- **仪表油量与续航**：`CLU15_0x52A`（`CF_Clu_FuelDispLvl` 仪表显示油量 Byte7.1 7b —— **全表唯一连续油量信号**，填补 VHAL 仅有 `FUEL_LEVEL_LOW` 空白）；`CLU13_0x50C`（`CF_Clu_DTE_1` Byte3.0 10b LE 已有 M-CAN 替代属性 `0x21406017`；`CF_Clu_DAWLastBreakTime` Byte6.1 4b 无替代）。
- **C-CAN 泊车雷达**：`PDW11_0x436`（6 路距离 + 蜂鸣 + 系统开关共 12 条）。
- **底盘与 L2 智驾**：`WHL_SPD11_0x386`（仅 `WHL_SPD_FL` Byte0.0 14b LE，缺其余三轮）、`YRS11_0x130`（`CR_Yrs_Yr` Byte0.0 16b LE）、`YRS12_0x140`（`CR_Yrs_LongAc` Byte0.0 16b LE）、`ESP12_0x220`（`LAT_ACCEL` Byte0.0 11b LE）、`MDPS12_FS_0x251`（`CR_Mdps_StrColTq` Byte0.0 11b LE）、`SCC11_0x420`（`MainMode_SCC` 1b）、`SCC12_0x421`（`SCCFailInfo` 2b）、`LKA11_FS_0x340`（`CF_LKA_LaneRecogState` 2b）、`LKA12_0x53E`（`CF_DAW_Warn` 2b）、`BCW11_0x58B`（`CF_BCW_Stat` 4b、`CF_RCCW_Stat` 4b）、`FCA11_FS_0x38D`（`CF_VSM_Warn` 2b）、`HDA11_0x485`（`CF_HDA_Opt_USM_1` 2b，已有 M-CAN 替代）。
- **胎压警告灯**：`TPMS11_0x593`（`TPMS_W_LAMP` 2b、`TREAD_W_LAMP` 2b、`POS_{FL,FR,RL,RR}_W_LAMP` 各 1b，共 6 条；仅警告灯，**不含四轮具体胎压数值或胎温**）。

---

## 4. 实车验证路径（无需修改固件即可确认 R5 转发清单）

结构分析显示 `libautomotive.so` 的 `MW_CAN_DebugCmd`（`0x221f4`）与 `vendor/bin/auto_svc` 已内置完整的运行时 CAN 缓存观测通道：
1. **开启实时接收日志**：通过 `auto_svc` 发送 `can trace on`（调用 `HLIB_LOG_SetPrintable` 打开 `0x40/2`），`palcan_onCanFrameDataReceived`（`0x2398c..0x23a90`）会在收到任意 R5 CAN 帧时自动调用 `CAN_PARSE_GetRxSignalData_INT32` 打印全部变化信号（含这 318 条空映射信号），即可 100% 实证 R5 到底转发了哪些 P2/P3 帧。
2. **按名称直读内存缓存**：`MW_CAN_DebugCmd`（`0x22342..0x224c0`）支持按信号名经 `PAL_CAN_GetSignalId_bySignalName` + `PAL_CAN_GetChangedFrameData(clear=0)` + `PAL_CAN_GetRxSignalData_INT32` 无副作用读取任意已缓存的 Rx 信号值（如 `Batt_SoC`、`TEMP_ENG`、`CF_Clu_FuelDispLvl`、`BS1_VBAT`）。

---

## 5. 产物清单与复验方式

- [rx318_audit.csv](rx318_audit.csv) —— 全部 318 条零映射 Rx 信号的 CAN ID、帧序号、信号枚举值、起始位/位长/字节序、缓存写入与变化检测一致性、消费者核查、他车型对照及工程分类。
- [rx318_high_value.csv](rx318_high_value.csv) —— 116 条高价值车主/SDK 信号的分级清单（P0/P1/P2/P3）。
 —— 一键复验脚本（直接运行 `/usr/local/bin/python3 rx318_audit.py` 即可重新生成两份 CSV 并校验全部断言）。
