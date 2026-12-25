# 专题 1：A7S 辅助系统（`a7s_root.img`）与 R5/A7S 运行日志机制深度分析

> 面向 **起亚凯酷 T3113C（HUMAX GEN5W / Telechips TCC803x，版本 `DL3N.CHN.SOP.T.V1.0.230717`）** 原厂基线固件的只读静态结构分析。
>
> - **结论分级标注**：`[已确认]` 对应直接反汇编、DTB/CIL/脚本原文或二进制常量；`[推导]` 对应基于静态结构关系的工程推断；`[待实车验证]` 对应依赖实机引导参数或运行态行为的核验项。
> - **同目录机读产物**：
>   - 符号与消息全表：[hmx_protocol符号与消息.csv](a7s_hmx_protocol.csv)
>   - 日志与共享内存全表：[日志与共享内存清单.csv](a7s_logs_shm.csv)

---

## 1. 样本来源与基线校验 `[已确认]`

所有分析均直接针对本机自有 T3113C `230717` 原厂只读基线镜像展开，未对任何基线镜像做改动，公开版仅保留结构分析结论与统计表。

| 样本 | 路径 | 大小 (B) | SHA-256 前 16 位 | 说明 |
|---|---|---:|---|---|
| `a7s_root.img` | `factory/img/a7s_root.img` | 30,359,552 | `eb3905c5a6ab27f8` | SVR4 newc ASCII cpio，共 475 条目 |
| `a7s_boot.img` | `factory/img/a7s_boot.img` | 4,517,888 | `ced4845caef894d6` | 非压缩 ARM32 Linux 4.4.120-tcc Image（基址 `0xC0008000`） |
| `a7s_dtb.img` | `factory/img/a7s_dtb.img` | 20,030 | `7b2f51f76c8594c1` | FDT v17（`tcc8030-linux-a7s_bhmc_dl3c_avnt_ahd_80000000.dtb`） |
| `boot.img` | `factory/img/boot.img` | 7,137,280 | `670d9063c5bb7d18` | AP Android Boot Image（`ANDROID!`，Linux 4.14.65-tcc） |
| `dtb.img` / `dtbo.img` | `factory/img/{dtb,dtbo}.img` | 126,480 / 2,284,900 | `7263dba4590bb7dc` / `569b5d0f7576c80a` | AP 基础 DTB 与 18 份 DTBO 覆盖条目 |
| `hmx_protocol.so` | `a7s_root.img` 内 `usr/lib/hmx_protocol.so` | 34,772 | `f839af015b9c7d5d` | ARM32 动态库（纯 ARM 指令，无 Thumb），55 导出函数 + 8 导出对象 |
| `svm_core` | `a7s_root.img` 内 `usr/bin/svm_core` | 1,743,568 | `b0438b3bc7221382` | A7S 主渲染/倒车/早启服务进程 |
| `hmx_rvm.so` | `a7s_root.img` 内 `usr/lib/hmx_rvm.so` | 10,898,460 | `21ef35760295eb24` | OpenGL ES2 RVM/SVM 渲染插件与贴图资源包 |
| `tcccam_app` / `diag_app` | `a7s_root.img` 内 `usr/bin/{tcccam_app,diag_app}` | 23,708 / 7,492 | `36b715fed0b12c7e` / `b3b1fac0a40a98f2` | 相机预览测试工具 / 解串器 I2C 链路诊断工具 |
| `capmem` | `vendor/bin/capmem` | 6,856 | `abe02f419f8b12ae` | A53 侧 `/dev/mem` 物理内存转储工具 |
| `libautomotive.so` | `vendor/lib/libautomotive.so` | 955,640 | `a68e2d74dac54ec3` | A53 侧汽车中间件（Thumb-2，`DI_MCP`/`DI_IPCS`/`DI_CAMERA`） |

---

## 2. A7S 辅助系统职责与三核边界

### 2.1 A7S 启动链与核心程序 `[已确认]`

A7S 子系统是一套运行于单核 **Cortex-A7（512 MB 物理内存 `0x80000000`–`0xA0000000`）** 上的精简 Yocto/BusyBox Linux 4.4.120 系统（`boot/build_info` 显示构建配置 `tcc803x_a7s_bhmc_dl3c_ahd_defconfig`，日期 `2021-02-09`）：

1. **`etc/inittab` → `etc/init.d/rcS`**：挂载 `proc`/`sysfs`/`devtmpfs`，顺序执行 `/etc/rc5.d/S89a7s`（将 `/boot/build_info` 写入 `/dev/kmsg`）和 **`/etc/rc5.d/S99svm`**，串口 `ttyAMA0` 挂载 `getty 115200`。
2. **`etc/init.d/svm`**：读取 `/proc/camera_type`，随后以后台方式启动主服务：
   ```sh
   ./svm_core -m hmx_rvm -d 0 -p --foreground_ovp 16 --background_ovp 24 \
              --recovery_vin_only --recovery_threshold 5 --enable_bootanim
   ```
   其中 `-m hmx_rvm` 动态加载 `/usr/lib/hmx_rvm.so`，`-p` 启用协议插件 `/usr/lib/hmx_protocol.so`，`--foreground_ovp 16` / `--background_ovp 24` 控制 Telechips VIOC 硬件叠加优先级（OVP），`--enable_bootanim` 开启 A7S 早期开机动画。
3. **关键用户态程序职责**：
   - **`usr/bin/svm_core`**：
     - 硬件倒车信号监测：读取 `/dev/switch_gpio_reverse` 及 `/sys/devices/19060000.tcc_cm_ctrl/tcc_switch_attr_reverse`（`get_switch_status` / `change_switch_mode`）。
     - 硬件显示叠层仲裁：通过 `/dev/vioc_mgr_a7s`（`vioc_manager_set_wmixer_ovp` / `vioc_manager_set_wmixer_ovp_cluster`）与 `/sys/class/graphics/fb%d/device/ovp` 抢占/让出主屏（`fb0`）与仪表副屏（`fb1`）叠加层（OVP 16 前景覆盖 Android，OVP 24 退居背景）。
     - 早启开机动画：`svm/svm_core_bootanim.c`（`bootanim_addr` 默认 `0x7e500000`，以 `1920×720` 渲染），直至收到 A53 的 `A53 Boot Done`（MCP `0x0F`）或 Backup RAM 指示恢复模式（`0xC003FC50 == 1`）才关闭。
     - 相机采集、LUT 查表与离屏截帧：打开 `/dev/videosource`、`/dev/video%d`、`/dev/ion`、`/proc/pmap`；`svm_lut_pmap_open()` 从 `cam_lut` pmap 加载畸变/俯视 LUT；`save_capture_to_pmap()` 将离屏渲染帧写入 `frame_capture` pmap。
   - **`usr/lib/hmx_rvm.so`（10.9 MB）**：提供 13 个 OpenGL ES2 渲染子模块（`rvm_panorama`, `rvm_pdw`, `rvm_left_bvm`, `rvm_right_bvm`, `rvm_room_mirror`, `rvm_viewmode_icon`, `rvm_fault_message`, `svm_cameraview`, `svm_rear_pas`, `svm_car_status_icon`, `svm_early_imgview`, `svm_warning_text`, `svm_animation`）及内嵌压缩贴图/动态倒车轨迹 LUT（`rear_pas_lut_*`）。
   - **`usr/bin/tcccam_app`**：Telechips V4L2 相机调试预览工具，支持 `/dev/video%d` 缓冲与直通显示至 `/dev/fb0` / `/dev/overlay`。
   - **`usr/bin/diag_app` & `usr/bin/i2c-rw`**：`diag_app` 打开 `/dev/i2c-0` 访问从地址 **`0x48`**（4 路相机解串器），读取寄存器 `0x1e`/`0x1f` 等并打印 4 路链路（`[3..0]`）的 Frame Lock、Loss of Lock、无 VSYNC、行缓冲溢出、线路错误、开路、对地短路诊断信息；`i2c-rw` 通过 `/dev/videosource_i2c` 读写解码器寄存器。

### 2.2 A53 / A7S / R5 三核职责与通信边界 `[已确认]`

```mermaid
flowchart LR
    R5["Cortex-R5 (MICOM)<br/>CAN/电源/倒车与雷达采集<br/>保留 Retention SRAM"]
    A7S["Cortex-A7S (Linux 4.4.120)<br/>早启开机动画/硬件倒车/RVM/SVM/BVM<br/>VIOC OVP 叠层仲裁 & 相机 I2C 诊断"]
    A53["Cortex-A53 (Android 9)<br/>车机主系统/HMI/导航/CarPlay<br/>libautomotive (DI_MCP/DI_IPCS)"]

    R5 <-->|"mbox@0x1BA30000 ch1<br/>/dev/tcc_ipc_micom (MCP 帧)"| A7S
    R5 <-->|"TCC IPC<br/>/dev/tcc_ipc_micom (MCP 帧)"| A53
    A53 <-->|"mbox@0x17B00000 ch1/ch2/ch4<br/>/dev/tcc_ipc_ap · /dev/vioc_mgr_a7s<br/>switch_reverse_ipc"| A7S
    R5 -.->|"0xC003FC18 (32B Retention)<br/>0xC003FC50 (Recovery)<br/>0x1B937000 (1KB Debug)"| A7S
    A7S -.->|"DRAM 0x80000000..0xA0000000<br/>log_capture / frame_capture / firmware_up"| A53
    R5 -.->|"DRAM 0x74240000 (2MB)<br/>r5_log"| A53
```

- **R5（MICOM）**：常电/最先启动；收发车身 CAN（方向盘转角 SAS、PDW 雷达、车门/后备箱/后视镜、RCCA/RCCW 盲区预警），在冷启动/快启前将状态写入 **Retention Backup RAM (`0xC003FC18`)**；充当 MCP 消息枢纽，同时连接 A53 与 A7S。
- **A7S**：在 Android 未就绪前独立完成开机动画与倒车影像/全景渲染，通过 **VIOC 硬件叠加层** 凌驾于 Android 画面之上，保证倒车和盲区影像不依赖 Android 存活；A53 就绪后仍由 A7S 独占视频解码器（`decoder_nvp6321` / I2C `0x48`）与相机渲染管线。
- **A53（Android 9）**：负责设置菜单、视图按钮、亮度/对比度、标定触发和相机固件下发（经 `libautomotive.so` 的 `DI_CAMERA_SetEtc` / `DI_MCP_Send` 发至 R5/A7S），并负责定期采集 R5/A7S 内存日志（`logcap_r5a7.sh` / `hmx_mem.sh`）。

---

## 3. `usr/lib/hmx_protocol.so` 二进制深度分析 `[已确认]`

`hmx_protocol.so` 为纯 ARM32（0 个 Thumb 函数）共享库，共导出 **55 个函数** 与 **8 个全局对象**（完整清单见 [hmx_protocol符号与消息.csv](a7s_hmx_protocol.csv)）。

### 3.1 引用的设备与内核接口节点

| 节点路径 | 使用函数 | 用途 |
|---|---|---|
| `/dev/tcc_ipc_ap` | `tcc_ipc_init` / `tcc_ipc_event_ap_thread` / `tcc_ipc_read` / `tcc_ipc_send` | `ch=0`：A7S ↔ A53 邮箱通道（`mbox@0x17B00000 ch1`） |
| `/dev/tcc_ipc_micom` | `tcc_ipc_init` / `tcc_ipc_event_micom_thread` / `tcc_ipc_read` / `tcc_ipc_send` / `tcc_ipc_send_pending` | `ch=1`：A7S ↔ R5 邮箱通道（`mbox@0x1BA30000 ch1`）；所有 A7S 主动上行 MCP 均发往 `ch=1` |
| `/dev/mem` | `humax_bram_open`, `humax_pmap_get_cam_fw` | 映射 Backup RAM（`0xC003FC18` / `0xC003FC50`）及相机固件共享物理内存 |
| `/dev/i2c-0` | `humax_diag_check_svm_cameras2` | `ioctl(fd, 0x706 /* I2C_SLAVE_FORCE */, 0x48)` 读解串器寄存器 `0x27`（2 字节） |
| `/proc/camera_type` | `svm_protocol_event(0)` | 读取整数相机类型；`== 2` 时将全局 `rvm_mode` 置为 `1`（RVM 单摄模式），否则为 SVM 360 模式 |
| `/proc/videodecoder_status` | `humax_diag_check_svm_cameras`, `svm_protocol_event(7)` | 读取 `%d|%d`（状态掩码\|内核复位标志）；写入 `received_reset` 或 `recovery_disable` |
| `/dev/ttyAMA0` & `stdin` | `svm_protocol_event(8)`, `humax_mcp_receive_handler(0xFB)`, `humax_termkey_init` | 控制串口 `cread` 开关及终端调试热键 |
| `/usr/bin/firmware/camera_fw.bin` & `/var/volatile/camera-updater.log` | `humax_save_cam_fw`, `humax_update_cam_fw`, `humax_get_cam_fw_update_result` | 相机固件落盘、调用 `camera_updater -m 1 -l <idx> -f <file>` 并按 `\|` 解析升级结果 |

### 3.2 MCP 线缆帧格式与 A53 `libautomotive.so` 对应关系

通过并行反汇编 A7S `hmx_protocol.so`（`humax_mcp_send` @ `0x2cdc`、`humax_mcp_send_pend` @ `0x2e5c`、内部接收解析器 `0x2a74`）与 A53 `vendor/lib/libautomotive.so`（`DI_MCP_Send` @ `0x12a68`、`DRV_IPC_Init` @ `0x1180c`、`DI_CAMERA_SetEtc` @ `0x16408`、`DI_IPC_GetOcfByModuleId` @ `0x1193c`），证实**两侧采用完全同构的 MCP 二进制帧格式与 CRC-32/MPEG-2 查找表**：

| 字节偏移 | 长度 | 字段名 | A7S `hmx_protocol.so` 实测值 | A53 `libautomotive.so` 对应字段 |
|---|---:|---|---|---|
| `0..1` | 2 B | Preamble / Magic | `0xA5, 0x5A`（`strh #0x5aa5`） | `0xA5, 0x5A`（`movw r0, #0x5aa5`） |
| `2..3` | 2 B | Length（大端 u16） | `payload_len + 8`（不含前 4B Magic+Len，含后 4B 头 + Payload + 4B CRC） | `ucPayloadSize + 8`（大端写入 `[sp+0xa..0xb]`） |
| `4` | 1 B | `OGF` | `0x00` | `DI_MCP_SEND_DATA_t[0]`（`DI_CAMERA_SetEtc` 写 `0x00`） |
| `5` | 1 B | `OCF` | `0x12`（与字节 4 合写小端半字 `0x1200`） | `DI_MCP_SEND_DATA_t[1]`（`M_CAMERA` 的 OCF 查表为 **`0x12`**，`module_id = 9`） |
| `6` | 1 B | `SCP`（命令 ID） | 见下表 26 条 RX / 6 条 TX | `DI_MCP_SEND_DATA_t[2]`（`DI_CAMERA_SetEtc` 首参 `scp`） |
| `7` | 1 B | `Flags / Param` | `0x00` | `DI_MCP_SEND_DATA_t[3]` |
| `8..8+N-1` | N B | Payload | 最大 `N <= 244`（待发队列槽宽 256B） | 最大 `N <= 500`（`0x1f4`） |
| `8+N..11+N` | 4 B | Checksum（大端 u32） | **CRC-32/MPEG-2**（多项式 `0x04C11DB7`，初值 `0`，无反射、无终值异或；表 @ `0x6c64`），覆盖偏移 `0..7+N` | 同算法、同查找表（表 @ `0xe368c`，逐字节一致） |

- **传输层细节**：
  - A7S `tcc_ipc_init()` 同时打开 `/dev/tcc_ipc_ap`（`ch=0`）与 `/dev/tcc_ipc_micom`（`ch=1`），各自启动 libevent 线程（显式避开 `poll`/`epoll`，使用 `select`），收到字节后统一送入 `0x2a74` 状态机解包并回调 `humax_mcp_receive_handler(ocf, scp, payload, payload_len)`。
  - A7S 上行通过 `humax_mcp_send_pend()` 写入 `pending_params`（20 槽 × 264 B = 5,280 B）并触发 `micom` 线程 1s 定时器 / `event_active` 冲刷至 `ch=1`（`/dev/tcc_ipc_micom`）。
  - A53 `DRV_IPC_Init()` 打开 `/dev/tcc_ipc_micom` 并调用 `ioctl(fd, 0x4901, {0, 3})`，由 `DI_IPCS` / `DI_MCP` 经 13 个模块 OCF 路由（`M_SYSTEM=0x00`, `M_AUDIO=0x02`, `M_RADIO=0x03`, `M_CAN=0x04`, `M_KEY=0x08`, `M_NVM=0x0A`, `M_DIAG=0x0E`, `M_POWER=0x0F`, `M_BLE=0x11`, **`M_CAMERA=0x12`**, `M_TMS=0x13`, `M_CHMIME=0x14`, `M_TMD=0x15`）。

### 3.3 `humax_mcp_receive_handler` 全部命令概览（26 条 RX + 6 条 TX）

完整字段与处理器地址见 [hmx_protocol符号与消息.csv](a7s_hmx_protocol.csv)，核心分组如下：
- **系统与生命周期**：`0x04` 语言（`cn`/`ko`/`en`）、`0x05` APP 激活、`0x06` 服务开关、`0x0F` A53 启动完成（关开机动画）、`0x10` 相机休眠控制、`0xFB` 串口调试日志开关；上行 `0x03` Ready（版本 `"hmx.1.79.611"`）、`0x11` Alive 心跳。
- **高频车身 CAN 状态（R5 → A7S）**：**`0x25` SAS 方向盘转角**（特设在 switch 之前的快速分支，跳过日志打印，有符号 16 位 × `0.1°`）、`0x20` 7 字节 PDW 雷达、`0x44` 5 字节车门/后备箱、`0x45` 外后视镜折叠、`0x3F`/`0x40` RCCA 左右报警、`0x41`/`0x42` RCCW 左右报警。
- **视图/显示控制**：`0x22` 对比度/亮度、`0x26` AHD 相机状态、`0x29` 显示屏切换（`fb0` 中控 / `fb1` 仪表）、`0x32` RVM 视图（0..6）、`0x34` BVM 引导线开关、`0x36` AHD 供电就绪（`0x0A`/`0x0B`）、`0x3C` SVM 视图（0..12）、`0x46` 四合一辅助线总控。
- **截帧、标定与升级**：`0x50` 离屏截帧（回 `0x51`）、`0x5A`/`0x5B` SVM 标定初始化与相机切换、`0x60` 相机固件升级（映射 `/dev/mem` → 校验 CRC32 → `camera_updater` → 回 `0x62`）；诊断上行 `0x28` 相机无信号故障（`[cam_idx+0xB7, err_flag]`）、`0x64` 相机恢复。

### 3.4 Backup RAM（`humax_bram_*`）物理地址与结构体布局

`hmx_protocol.so` 通过 `/dev/mem` 映射 TCC803x 子系统保留 SRAM 页 **`0xC003F000`**，包含两处固定偏移：

1. **恢复模式标志（`humax_bram_check_recovery_mode` @ `0x4200`）**：
   - 物理地址：**`0xC003FC50`**（页内偏移 `0xC50`，1 字节）。
   - 若读得 `1`，立即调用 `svm_property_set_int("boot_animation", 0)` 禁止播放开机动画。
2. **早启共享信息结构体 `app_info`（`humax_bram_get_app_info` @ `0x4294` & `humax_bram_early_process` @ `0x4350`）**：
   - 物理地址：**`0xC003FC18`**（页内偏移 `0xC18`，固定 **32 字节**，`svm_protocol_event(0)` 映射 16 页并最多重试 3 次每次间隔 20ms）。
   - 校验算法（`DevBackupRamGetCheckSum` @ `0x425c`）：`checksum = (sum(buf[0..27]) + 1) & 0xFFFFFFFF`，与偏移 `+0x1C` 处 u32 核对。

| 偏移 | 类型 | 字段含义 | `humax_bram_early_process` 消费目标 |
|---|---|---|---|
| `+0x00` | `u8` | `service_enable` | `svm_property_set_int("service_enable", 0/1)` |
| `+0x01` | `u8` | `view_mode` | `rvm_mode!=0` 调 `protocol_rvm_view_mode_set`；否则调 `protocol_svm_view_mode_set` |
| `+0x02` | `u8` | `locale` | `0→"cn"`, `1→"ko"`, `2→"en"` → `locale` |
| `+0x03` | `s8` | `contrast` | `× 0.1` → `cam_contrast` |
| `+0x04` | `s8` | `brightness` | `× 0.2` 按 `default/max/min_brightness` 线性插值 → `cam_brightness` |
| `+0x05` | `u8` | `bvm_guideline_enable` | `bvm_guideline_enable` (0/1) |
| `+0x06..+0x0C` | `u8[7]` | `pdw_data` | `protocol_pdw_data_set()`（后 L/C/R、前 L/C/R、后距） |
| `+0x0D..+0x11` | `u8[5]` | `vehicle_status` | `protocol_vehicle_status_set()`（四门 + 后备箱） |
| `+0x12` | `u8` | `side_mirror` | `==1 ? 1 : 0` → `veh_status_side_mirror` |
| `+0x13..+0x14` | `s16` | `sas_raw` | `protocol_sas_data_set()`（`× 0.1°` → `sas_value`） |
| `+0x15..+0x18` | `u8[4]` | `rccw_l/r`, `rcca_l/r` | `==2 ? 1 : 0` → 4 项预警属性 |
| `+0x19` | `u8` | 保留未读 | - |
| `+0x1A` | `u8` | `ahd_camera_power` | `0x0A→camera_ready=1`, `0x0B→camera_ready=0` |
| `+0x1B` | `u8` | `pas_display_type` | `rvm_mode!=0` 时设 `pas_display_type` 并传给 `protocol_rvm_view_mode_set` |
| `+0x1C..+0x1F` | `u32` | `checksum` | `DevBackupRamGetCheckSum(buf, 0x1C)` |

> **注意区分两处 Backup RAM**：A7S `hmx_protocol.so` 访问的是 **`0xC003FC18`/`0xC003FC50`**（子系统 Retention SRAM），而 A53 `hmx_mem.sh` 转储的 **`0x1B937000`（1024 B，`backup_ram_r5_debug.bin`）** 是 TCC803x PMU/MICOM 域的 R5 调试 Backup RAM，二者属于不同物理区域。

### 3.5 视图描述符与相机诊断链

- **视图构建（`desc_create_*`）**：
  - `protocol_svm_view_mode_set(mode)`：`0..2` 后视（`rearview`/`rearleft`/`rearright` + `topview`/`toppas`/`svm_pdw`/`svm_rearpas`/`svm_rctcw`，含 `module_cn7c` 车型遮罩分支）；`3..7` 前视（`frontview`/`frontleft`/`frontright` + `topview` + `early_imgview`）；`8` 电子内后视镜；`9..12` 左右 BVM（其中 11/12 读取 `second_display_height` 渲染至仪表副屏）。
  - `protocol_rvm_view_mode_set(mode, pdw, black)`：非黑屏时先叠加 `desc_create_camera_view`（`cameraview` + `fault_message`），再按 `1..3`（后视/全景/`rvm_pdw`）、`4..5`（左右 BVM）、`6`（电子内后视镜）组装。
- **相机诊断（`humax_diag_*` & `check_camera_status`）**：
  - 定时事件 `svm_protocol_event(3)` 在 `enable_diag != 0 && cam_fw_update == 0` 时调用 `humax_diag_check_svm_cameras()`：读 `/proc/videodecoder_status` 的 `status|reset_flag`，若 `reset_flag != 0` 执行 2 阶段恢复（写 `received_reset` 回 proc、发 MCP `0x64`、四路全异常 `0x0F` 时置 `cam_reset_force=1`）；随后在 `rvm_mode == 0` 时调 `check_camera_status(status)`。
  - `check_camera_status(mask)` 逐路检查 `bit0..bit3`：某路为 0 且持续超过 2 秒则通过 `humax_protocol_send_camera_error(idx, 1)` 上报 `[idx+0xB7, 1]`；信号恢复后上报 `[idx+0xB7, 0]`。
  - `humax_diag_check_svm_cameras2()` 提供备用 I2C 直读通道（`/dev/i2c-0` 从地址 `0x48` 寄存器 `0x27`）。

---

## 4. `a7s_boot.img` / `a7s_dtb.img` / `dtbo.img` 共享内存与邮箱对账

### 4.1 邮箱与外设配置 `[已确认]`

`a7s_dtb.img` 定义了 2 组多通道硬件邮箱与核心外设：
- `mbox@0x1BA30000`（max 2 ch）：`ch1` → `tcc_ipc_micom`（A7S ↔ R5）。
- `mbox@0x17B00000`（max 5 ch）：`ch1` → `tcc_ipc_ap`（A7S ↔ A53）、`ch2` → `vioc_mgr_a7s`（VIOC 硬件显示层协同）、`ch3` → `audio-mbox-dev-a7s`（`disabled`）、`ch4` → `switch_reverse_ipc`（倒车开关跨核同步）。
- 倒车开关与视频输入：`switch_reverse`（GPIO active-low）、`videosource/decoder_nvp6321`、`videoinput@0`（`okay`，`videoinput@1` 为 `disable`）、`fb0` & `fb1`（均为 `1920×720@32bpp`）。

### 4.2 共享内存地址与 `logcap_r5a7.sh` / `svm_cap.sh` / `svmtool` 精密对账

1. **R5 日志区域 `r5_log`（100% 精确吻合）** `[已确认]`：
   - 解包 `dtbo.img` 全部 18 份条目后，呈现出精确的二分配置：
     - **512 MB A7S 高配档（11 份：`dtbo_2..5, 8..11, 14..16`）**：`a7s_avm = 0x80000000 (512 MB)`、**`r5_log = 0x74240000 (2 MB)`**、`a7s_log = 0x74440000 (2 MB)` —— 与 `logcap_r5a7.sh` / `copy_log.sh` 的 `dl3n_t3113c` 分支 **`capmem 0x74240000 2097152`** 一字节不差。
     - **256 MB A7S 低配档（7 份：`dtbo_0, 1, 6, 7, 12, 13, 17`）**：`a7s_avm = 0x70000000 (256 MB)`、**`r5_log = 0x6f640000 (2 MB)`** —— 与脚本 `l3000c`/`l3001c` 分支 **`capmem 0x6f640000 2097152`** 一字节不差。
2. **A7S 日志区域 `log_capture` 与 `fb_2nd_video` 排布核查（重要差异预警）** `[已确认 + 推导 + 待实车验证]`：
   - `a7s_boot.img` 的 `log_pmap_init`（`0xc02a99xx`–`0xc02a9bd8`）确认会在启动时查找名为 `log_capture` 的 pmap，打印 `"Redirect log buffer to pmap !!!"`，将 Linux 4.4.120 内核 `printk` 环形缓冲重定向至该物理内存。
   - `a7s_dtb.img` 的 `reserved-memory` 在 `alloc-ranges = <0x90000000 0x10000000>` 下定义了 8 个非零 pmap 节点：
     `fb_video (0x1000000)`、`ump_reserved (0x3900000)`、**`fb_2nd_video (0x1000000)`**、`log_capture (0x200000)`、`firmware_up (0x400000)`、`cam_reserved1 (0x600000)`、`frame_capture (0x1100000)`、`cam_lut (0xC00000)`。
   - **关键算术发现**：若**不含** `fb_2nd_video`（或 `fb_2nd_video` 置于末尾 `0x97200000`），自 `0x90000000` 顺序累加的结果与 A53 侧全部 3 个硬编码工具**同时精确命中**：
     - `0x90000000 + 0x1000000 (fb_video) + 0x3900000 (ump_reserved)` = **`0x94900000`**（= `logcap_r5a7.sh` / `copy_log.sh` 的 A7S 日志地址）
     - `0x94900000 + 0x200000 (log_capture) + 0x400000 (firmware_up) + 0x600000 (cam_reserved1)` = **`0x95500000`**（= `svm_cap.sh` 的截帧地址，16,819,200 B ≤ 17 MB）
     - `0x95500000 + 0x1100000 (frame_capture) + 0xC00000 (cam_lut)` = **`0x97200000`**（= `svmtool` `Capture::getAddrByTarget` 的 screen 帧缓冲地址）
   - `[待实车验证]`：因本版 `a7s_dtb.img` 中 `fb_2nd_video`（16 MB）位于 `ump_reserved` 与 `log_capture` 之间，若引导器（LK）未动态调整/清零 `fb_2nd_video`，则 `log_capture` 实际基址可能偏移 `+0x1000000` 至 `0x95900000`。实车检查 `/storage/emulated/0/r5a7log/a7.*.tar.gz.*` 内容是可读的 Linux `printk` 日志还是图像/全零数据，即可一键证实。

---

## 5. R5 / A7S / HMX 运行日志机制与普通 App 访问性定论

### 5.1 `/vendor/bin/capmem` 二进制机制 `[已确认]`

反汇编 `/vendor/bin/capmem`（6,856 B，ARM32 未去符号，`main` @ `0x5f4`–`0x794`）确认其全部逻辑如下：
1. 校验 `argc == 3`，解析 `addr = strtoul(argv[1], NULL, 16)`、`size = atoi(argv[2])`。
2. 以 `O_RDWR | O_SYNC`（`0x101002`）调用 `open("/dev/mem", ...)`。
3. 计算页偏移 `pgoff = addr >> 12`，调用 `__mmap2(NULL, size, PROT_READ, MAP_SHARED, fd, pgoff)`。
4. 在当前工作目录创建 `capture.rgb`（`fopen("capture.rgb", "wb")`），将映射内容整块 `fwrite` 写出后关闭退出。
5. AP 内核 `kernel.config` 已确认 **`CONFIG_DEVMEM=y`** 且 **`# CONFIG_STRICT_DEVMEM is not set`**，因此内核允许 root 进程通过 `/dev/mem` 直接映射任意物理 DRAM/SRAM 页（包括 A7S 与 R5 预留内存）。

### 5.2 日志服务与触发矩阵 `[已确认]`

| 服务脚本 | `.rc` 触发条件 | 运行周期与产物路径 | 关键数据内容 |
|---|---|---|---|
| `/system/bin/logcap_r5a7.sh` | `logcap_r5a7.rc`：**`on property:sys.boot_completed=1` 自动启动**（亦可由 `persist.vendor.humax.logcap_r5a7.enable` 启停） | 死循环每 **900 s（15 分钟）** 采样一次；输出 `/storage/emulated/0/r5a7log/{a7,r5}.YYYY-MM-DD-HH-MM.tar.gz.<0..256>` 与 `.idx` | `dl3n_t3113c`：`capmem 0x94900000 131072`（A7S 128 KB）+ `capmem 0x74240000 2097152`（R5 2 MB） |
| `/system/bin/hmx_log.sh` | `hmx_log.rc`：**`on property:sys.boot_completed=1` 自动启动** | 常驻 `logcat -f /storage/emulated/0/hmx_log/hmx_log.txt -n 64 -r 1024 -s <LOGTAG>` | 默认读取 `/system/etc/hmx_log.conf` 的 9 个崩溃/系统 TAG（`AndroidRuntime`, `init`, `GraphicBufferAllocator`, `am_crash`, `RescueParty`, `DEBUG`, `Surface`, `lowmemorykiller`, `wm_no_surface_memory`） |
| `/system/bin/hmx_mem.sh` | `hmx_mem.rc`：**`on property:sys.boot_completed=1` 自动启动** | 启动立即采 1 次 Backup RAM，60s 后每 5s 写 `vmstat`，每小时（720 次）追加 `procrank -o`，24 文件轮转 | `/storage/emulated/0/hmx_log/backup_ram_r5_debug.bin`（`capmem 0x1B937000 1024`）、`hmx_mem_001..024.txt`、`hmx_mem_curr.txt` |
| `/system/bin/copy_log.sh` | `copy_log.rc`：`disabled`，仅 `persist.vendor.humax.log.copy.enable=true` 触发，完毕自动置 `false` | 按需执行一次；输出 `/storage/emulated/0/copy_log/` 与 `/storage/emulated/0/hmx_log/{a7s_log.bin,r5_log.bin,cam_capture_*.jpg}` | 触发 `capmem`、`svmtool`、`/sys/devices/platform/lcd/{dump_serdes_reg,mem_dump}`、`getprop`、`logcat -d`，并打包 `/system/etc/copy_log.conf` 所列 9 目录 |
| `/system/bin/vcrm_log_{error,system}.sh` | `vcrm_log_*.rc`：`disabled`，由 `persist.vendor.humax.log.vcrm.*.enable=true` 触发 | 按需执行一次；输出 `/storage/emulated/0/vcrm_log/{LOGID}_{error,system}.txt.gz_*`（5 MB 分片） | `crash`/`radio`/`events` 或 `kernel`/`system`/`main` logcat 快照 |
| `/system/bin/svm_cap.sh` | `svm_cap.rc`：`disabled`，由 `persist.vendor.humax.svm.cap.enable=true` 触发 | 按需执行一次；输出 `/storage/emulated/0/svm_cap/capture.rgb` | `capmem 0x95500000 16819200`（A7S `frame_capture` 缓冲） |

### 5.3 核心问题明确回答：普通 App（持有 `READ_EXTERNAL_STORAGE`）能否读取？

**结论（分两层作答）**：

1. **普通 App 绝不可能直接调用 `/vendor/bin/capmem` 或读取 `/dev/mem`** `[已确认]`：
   - `/dev/mem` DAC 权限为 `root:root 0600`，且 `plat_sepolicy.cil` 将其标为 `kmem_device` 并施加全局 `neverallow`。
2. **普通 App（持有 `READ_EXTERNAL_STORAGE`）在静态策略与文件系统机制上可以检测并读取 `/storage/emulated/0/r5a7log` 和 `/storage/emulated/0/hmx_log` 下的已落盘文件** `[已确认 + 推导]`：
   - **第一重保障——为什么服务本身能成功运行并落盘**：
     - 查阅 `vendor_sepolicy.cil` 发现：`hmx_log` 与 `hmx_mem` 已配置显式 `sdcardfs` / `media_rw_data_file` 规则，但 **`logcap_r5a7` 仅配置了最小骨架策略（无 `sdcardfs`、无 `kmem_device` 放行），`hmx_mem` 亦无 `kmem_device` 放行**。
     - 关键证据位于 `boot.img` 内核启动命令行与 `system/system/build.prop`：
       ```text
       boot.img cmdline: ... androidboot.selinux=permissive ... buildvariant=userdebug
       system/build.prop: ro.build.type=userdebug
       kernel.config:     CONFIG_SECURITY_SELINUX_DEVELOP=y
       ```
       Android 9 `userdebug` 版 `/init` 识别 `androidboot.selinux=permissive` 后将系统置为 **SELinux Permissive 模式**，因此 `logcap_r5a7` 与 `hmx_mem`（作为 root 服务）才能顺利执行 `capmem` 读 `/dev/mem` 并写入 `/storage/emulated/0/`（注：若实车启动参数被 Bootloader 覆盖为 enforcing，则 `logcap_r5a7` 与 `hmx_mem` 的 `capmem` 步骤将被拦截，而 `hmx_log.txt` 和 `hmx_mem_*.txt` 因有显式策略仍可继续落盘）。
   - **第二重保障——不存在 root 属主阻挡问题（sdcardfs 视图重写）**：
     - 内核启用 `CONFIG_SDCARD_FS=y`，`system/system/etc/permissions/platform.xml` 将 `READ_EXTERNAL_STORAGE` 映射至 `gid="media_rw"`。
     - 即使 `logcap_r5a7` / `hmx_log` / `hmx_mem` 以 `uid=0 (root)` 向 `/storage/emulated/0/...` 建目录写文件，Android 9 **sdcardfs** 会在 `/mnt/runtime/read/emulated/0`（普通 App 看到的 `/storage/emulated/0` 挂载视图）中统一将属主/权限虚拟呈现为 `aid_media_rw` / `everybody`（`0770`/`0660`），不暴露底层 `root:root` 的 DAC 限制。
   - **第三重保障——SELinux 显式放行普通 App 读外部存储**：
     - 即使在 SELinux Enforcing 状态下，`plat_sepolicy.cil` 也已明文授予：
       - `(typeattributeset base_typeattr_46 (and (appdomain) (not (ephemeral_app isolated_app))))`
       - `(allow base_typeattr_46 sdcard_type (dir/file (ioctl read ... open)))`（`sdcard_type` 包含 `sdcardfs`）
       - `(allow untrusted_app_all media_rw_data_file (dir/file (ioctl read ... open)))`
     - 因此，持有 `READ_EXTERNAL_STORAGE` 的普通第三方 App（`untrusted_app`）访问 `/storage/emulated/0/r5a7log` 与 `/storage/emulated/0/hmx_log` **既不受 SELinux 阻挡，也不受 root 属主阻挡**。

---

## 6. 供「信号台 v0.2.0」使用的实车只读安全验证清单 `[待实车验证]`

所有检查项均为**纯只读文件探针**（不写属性、不写设备节点、不触发 `copy_log`/`svm_cap`），对车机零风险：

1. **核验运行态 SELinux 与日志落盘是否存在**：
   - 在 App 内（持有 `READ_EXTERNAL_STORAGE`）尝试 `File.listFiles()` 枚举以下路径并记录文件名、大小与修改时间：
     - `/storage/emulated/0/r5a7log/`（检查 `.idx`、`r5.*.tar.gz.*`、`a7.*.tar.gz.*`）
     - `/storage/emulated/0/hmx_log/`（检查 `hmx_log.txt`、`backup_ram_r5_debug.bin`、`hmx_mem_curr.txt`、`hmx_mem_*.txt`）
   - 若同时尝试只读读取 `/sys/fs/selinux/enforce`（可能受限，静默捕获异常即可）或 `getprop ro.boot.selinux`，可辅助确认实车确为 `permissive`。
2. **核验 R5 日志（`r5.*.tar.gz.*`）是否含高价值车辆/CAN/MCU 运行轨迹**：
   - 解压最新一份 `r5.*.tar.gz.<idx>`（2 MB），检查其头尾及可读 ASCII 文本：可确认 R5 MICOM 日志格式、是否打印 CAN/MCP/A7S 交互事件，作为 R5 侧非侵入式只读观测捷径。
3. **核验 A7S 日志（`a7.*.tar.gz.*`）地址是否受 `fb_2nd_video` 偏移影响**：
   - 解压最新一份 `a7.*.tar.gz.<idx>`（128 KB），扫描前 4 KB 与全文是否出现 Linux 4.4.120 启动/驱动日志字样（如 `log_pmap_init`、`svm_core`、`tcc_ipc`、`camera_type`、`MCP`）。
   - 若为可读内核日志 → 证实实车 `0x94900000` 精确命中 `log_capture`；若为全零或像素数据 → 证实 `a7s_dtb.img` 中 `fb_2nd_video` 造成了 `+0x1000000` 偏移（真实 `log_capture` 位于 `0x95900000`）。
4. **核验 `backup_ram_r5_debug.bin`（1,024 B）**：
   - 读取 `/storage/emulated/0/hmx_log/backup_ram_r5_debug.bin` 计算非零字节比例并导出 Hex 摘要，可离线分析 R5 PMU Backup RAM 调试字段（如异常复位原因、上电状态）。
5. **可选低风险补充探针（只读 `stat`/存在性检查，不写入）**：
   - 检查 `/dev/switch_gpio_reverse`（`vendor/ueventd.rc` 为 `0666`）在普通 App 下是否可 `open(O_RDONLY)` / `read`（若可读，可观测硬件倒车挡状态）；**切勿**在普通 App 中打开或读写 `/dev/tcc_ipc_micom`（虽被 `init.tcc803x.rc` 设为 `0666`，但并发读取会与 `libautomotive.so` 抢占 R5 邮箱字节流，存在通信干扰风险）。
