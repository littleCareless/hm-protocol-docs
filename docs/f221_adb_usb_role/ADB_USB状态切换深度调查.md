> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# f221 · ADB / USB 状态切换 深度调查（T3113C / DL3N 230717）

> **取证基线（2026-12-23 起）**：三阶段包 `HM-GEN5W-5.2.2-DL3N.CHN.SOP.T.V1.0.230717-DL3N-T3113C-RELEASE/stage-3/dl3n-t3113c_update_custom.suf`
> （sha256 `e6f9c43a29421494aa70788c8a081957543ebc2e4a276c90cd0165c145b247ec`，1,017,750,765 B，14 成员）→ 解包 `<STAGE3_UNPACK>/`
> （`vendor.img` sha256 `860768de569f9d569e91e645596405ae1230ba124bac01560e16545f6c841d67`，`system.img` 1,610,612,736 B）。
> 此前本报告引用的 `<VENDOR_TREE>/*` 是**原厂**镜像（原厂 `vendor.img` sha256 `28a8026d…`）；**两镜像 `build.prop:133` 同为 `ro.adb.secure=1`**，结论一致。
> 来源路径：`<STAGE3_RELEASE_DIR>`（stage-1/2/3 齐全）。
> 对象：为「ADB / USB 状态切换 App」做可行性摸底。基线文档已有 f194（ADB 开关）、f195/f196（USB 模式）、f204（固件里开 ADB）、f69（USB 网卡 adb）、f70（授权弹窗）、f157。
> 本轮**新增**的是：USB 控制器 DTB 级证据（3 个 controller、无 dr_mode 属性）、adbd 里 `persist.vendor.humax.debug` 这条厂商钩子、`sys.usb.config` 完整触发段清单、以及 App 权限/签名可行性矩阵。
> **结论先行**：**“单 OTG 口 host↔device 物理互斥”成立**（同一 `11980000.dwc_otg`，`drdmode` host|device 二选一，`vendor.usb.mode` 单一开关）；**adb over TCP(5555) 本来就开着**（init.humax.rc `on boot` 就 set），只卡 `ro.adb.secure=1`；**一切“切”都是写属性**（`sys.usb.config` / `vendor.usb.mode`），**不需要 root 的路径只有 settings 的 `adb_enabled`**。

---

## 0. 一分钟结论表

| 问题 | 答案 | 证据 |
|---|---|---|
| USB 控制器 | **3 个**: `dwc_otg@11980000`（DRD 主口）+ `dwc3@11B00000` + `ehci@11A00000`（+ohci@11A80000） | DTB `<DTB_DTS>`（自 `<DTB_IMG>`）4558–4635 |
| 有没有 `dr_mode` 属性 | **没有**。DTB 无 dr_mode / usb-role-switch / extcon / typec 节点；角色由 **sysfs `drdmode` 字符串**在运行时写 | 同 DTS（grep = 0）；`init.tcc803x.usb.rc:121-133` |
| gadget 框架 | **configfs**（`/config/usb_gadget/g1`），非 legacy（`/sys/class/android_usb/android0` 的旧 rc 段仍在但 `sys.usb.configfs` 被设 1 → 不走） | `init.tcc803x.usb.rc:3-50`；`init.usb.rc`/`init.usb.configfs.rc` 两个都 import（init.rc:8,11） |
| adbd | `/system/bin/adbd` **1,284,912 B**，静态 ARM，**not stripped**，唯一 humax 字符串 **`persist.vendor.humax.debug`** | adbd xref: `adbd_main` 0xbd52（`add r1,pc`）→ GetProperty 该键 → 若 ="1" → 走一个 log 分支（打印 `ro_secure : '` 等） |
| 默认值 | `ro.adb.secure=1`（三阶段 vendor build.prop:133，同原厂）· `persist.sys.usb.config=host`（vendor default.prop:5）· `persist.service.adb.enable=1` · `service.adb.tcp.port=5555`（init.humax.rc:3）· `ro.debuggable=1`（system/etc/prop.default:8）· `ro.build.type=userdebug`（system/build.prop:17） | 见§2 |
| adb 默认能不能用 | **不能**：`ro.adb.secure=1` + HmxSystemUI 无授权弹窗（f70）→ 永远 unauthorized | f70 |
| USB 口默认 | **host**（`sys.boot_completed=1` 时 `sys.usb.controller none` + `persist.sys.usb.config=host`）| init.tcc803x.usb.rc:44-51 |
| host↔device 互斥？ | **是**（同一个控制器，`drdmode` host↔device 互斥；一次只有一个）| `init.tcc803x.usb.rc` §USB mode change 三条 |
| 能不开 root 切吗 | `sys.usb.config`：sepolicy 允许 `system_app`（`system_radio_prop`）→ system_app **可**；shell 不行（除 permissive 特例）。`vendor.usb.mode`：**只有 vendor_init** → 只能由 rc 联动 | f196 §二；`init.tcc803x.usb.rc` |
| USB 供电开关 | `SYSTEM_CMD_USB_POWER_ONOFF=35`（VendorSystemId `ID_CMD_USB_POWER_ONOFF=0x23=35`），经 `CarSystemManager.requestUSBPowerOnOff()` → `VENDOR_SYSTEM_CMD`(561031173) | f43:75；f17:14；VendorSystemId.smali:49 |

---

## 1. USB 控制器硬件与驱动层（DTB 实测，NEW）

语料：`<DTB_IMG>`（126,480 B，Device Tree Blob v17）→ `dtc -I dtb -O dts` → `<DTB_DTS>`（6,208 行）；`model = "Telechips TCC8031 Evaluation Board for AVN"`。

### 1.1 三个控制器节点（DTS 原文）

| 节点 | 地址 | compatible | status | 关键属性 |
|---|---|---|---|---|
| `dwc_otg@11980000` | 0x11980000 | `telechips,dwc_otg` | okay | `telechips,dwc_otg_phy`(0x6d) + `telechips,mhst_phy`(0x6c，复用 host PHY)，`phy-type=1` |
| `dwc3@11B00000` | 0x11B00000 | `telechips,tcc-dwc3` | okay | `tpl-support`（无 phy 子节点、无 role 属性） |
| `ehci@11A00000` | 0x11A00000 | `telechips,tcc-ehci` | okay | `hcd_id=0`, hcd |
| `ohci@11A80000` | 0x11A80000 | `telechips,tcc-ohci` | okay | hcd |
| phy | `ehci_phy@11DA0010`、`dwc_otg_phy@11DA0100`（`vbus-ctrl-able`）、`mux_host_phy@11DA00DC`（`mux_port`）| | | | |

### 1.2 没有 `dr_mode` —— 角色是运行时 sysfs 决定的（CONFIRMED）

- DTS 里 `grep -i "dr_mode"` = **0 命中**；`usb-role-switch` / `extcon` / `typec` = 0；也**没有** `vbus-gpio`/`id-gpio`（grep "usb" = 0 —— 全树唯一命名是 `dwc_otg`，没有 "usb" 字样）。
- 运行时角色由 sysfs 字符串写：`/sys/devices/platform/11980000.dwc_otg/drdmode`（host|device）与 `.../vbus`（on|off）。三连：
  - `vendor.usb.mode=usb_host` → `drdmode host` + `vbus on`
  - `vendor.usb.mode=usb_device` → `vbus off` + `drdmode device`
  - `vendor.usb.mode=usb_device_carlife` → `vbus on` + `drdmode device`（自供电的 device）
  （`init.tcc803x.usb.rc:119-133`）
- VBUS 控制的 module 参数：`/sys/module/tcc_dwc_otg/parameters/vbus_control_enable`
  （`vendor.usb.vbus_ctrl` → 写它，`init.tcc803x.usb.rc:135-139`）；same for `tcc-ehci`/`dwc3_tcc`。
  `dwc_otg_phy` DTS 里有 `vbus-ctrl-able` ⇒ **VBUS 可软件开关**（CNFM）。
- 无 USB 切换 mux 芯片的 GPIO 痕迹（DTS 无）。PHY 侧 `mhst_phy`（mux_host_phy，`mux_port`）是 Telechips 给的 host PHY“复用”，不是 GPIO mux。

### 1.3 几个 USB 口 / hub

- **一个 DRD 口**（dwc_otg@11980000）是唯一对外口，host↔device 由上面那套切换。
- `dwc3@11B00000` 与 `ehci@11A00000` 三个 controller 都存在 **status=okay** —— 但 rc 层的 `sys.usb.controller` 最终被写 `none`（boot_completed），是否另有 2nd 口/走 PCIe? **UNKNOWN**（未见第二个 USB 连接器；DTS/rc 无描述）。
  - `vendor.usb.ehci.vbus`、`vendor.usb.dwc3.vbus` 两个属性的 rc 存在 ⇒ 说明 ehci/dwc3 的 VBUS 也能控到。
- hub 芯片型号：**UNKNOWN**（DTS 无 i2c hub 节点；未找 USB hub 设备树）。若实车有 USB hub 也不在 DTS 报。

---

## 2. adbd 与 adb 通道（CONFIRMED）

### 2.1 adbd 二进制

- `/system/bin/adbd`，**1,284,912 B**，ELF 32-bit ARM，**not stripped**（4,312 符号），BuildID `78ad104f…`，sha256 `0a65cce349834a0a5e43…`
- 内建版本串：**`28.0.0 rc1-DL3N.CHN.SOP.T.V1.0.230717`**（= 平台 AOSP adb 28.0.0 + 厂商版本标签）
- 编译来源：`system/core/adb/daemon/main.cpp` 等（AOSP 标准路径）
- `adb_version()` 存在，`version=%d.%d.%d` 格式
- 有 `service.adb.root` / `ro.adb.secure` / `service.adb.tcp.port` / `persist.adb.tcp.port` / `ro.secure` / `ro.serialno` 的字符串 = AOSP 标准 adbd

### 2.2 adbd 的 **厂商钩子：`persist.vendor.humax.debug`**（NEW，且全树唯一 humax 字符串）

- `strings adbd` 里 **唯一**的 humax 相关串：`persist.vendor.humax.debug`（0xc6b70，**26 字符**）
- xref：`adbd_main` 里 0xbd52 的 `add r1, pc` 之后（与 `service.adb.root` 的读取同一段）
  → `android::base::GetProperty("persist.vendor.humax.debug")` → 若值 == `"1"` → 走 0xc170 分支 → 打到 log 的字符串：
  `ro_secure :  '` / `Build type is userdebug :  '` / `Build type is eng :  '`
  ⇒ 推测：**`persist.vendor.humax.debug=1` 打开“adb debug 打印”**（把 ro.secure/build type 等打印到日志）
  **UNKNOWN**：该属性是否还影响别的（如放宽 adb 授权）—— 没看到旁路：同函数只有这个 log 分支
  （`<` 验证：deeper branch at 0xc170 goes to LogMessage then continue）
- **没见到**其他 humax adb 定制的痕迹（无 `persist.humax.*` 的 adb 键）

### 2.3 属性默认值（逐个）

> 以下取值取自 **三阶段包** `<STAGE3_UNPACK>/vendor.img`（sha256 `860768de…`）解出的 `/build.prop` / `/default.prop` 与 `/etc/init/*.rc`；与原厂 `<VENDOR_TREE>/*` 对照一致（`ro.adb.secure` 两镜像均为 1）。

| 属性 | 值 | 文件/行 |
|---|---:|---|
| `ro.adb.secure` | **1** | `<STAGE3_UNPACK>/vendor.img` → `/build.prop:133`（三阶段包，sha256 `860768de…`）；原厂 `<STOCK_VENDOR_IMG>` 同为 1 |
| `persist.sys.usb.config` | **host** | `<VENDOR_TREE>/default.prop:5` |
| `persist.service.adb.enable` | **1** | `<VENDOR_TREE>/default.prop:6` |
| `service.adb.tcp.port` | **5555** | `<VENDOR_TREE>/etc/init/init.humax.rc:3`（`on boot` setprop）|
| `ro.debuggable` | 1 | `<ROOT>/system/etc/prop.default:8` |
| `ro.secure` | 1 | `<ROOT>/system/etc/prop.default:5` |
| `ro.build.type` | userdebug | `<ROOT>/system/build.prop:17` |
| `ro.build.tags` | release-keys | `<ROOT>/system/build.prop:20` |
| `persist.sys.usb.config`（system prop.default）| **adb** | `<ROOT>/system/etc/prop.default:33` ⚠️ 与 vendor 的 host 冲突 |
| `ro.serialno` | - | — |

### 2.4 init 里的 adbd 定义（`<ROOT>/init.usb.rc` 22-27）

```
service adbd /system/bin/adbd --root_seclabel=u:r:su:s0
    class core
    socket adbd stream 660 system system
    disabled
    seclabel u:r:adbd:s0
```
- `--root_seclabel=u:r:su:s0` ⇒ **userdebug adbd 启动即 root**（AOSP userdebug 特性）
- `disabled` ⇒ 要靠 trigger 起飞；有两处：
  1. `init.usb.rc`: `on property:sys.usb.config=adb && ... && sys.usb.configfs=0` → `start adbd`
  2. **`init.humax.rc`**: `on property:persist.service.adb.enable=1 && property:init.svc.adbd=stopped && property:sys.usb.config.adbchk=1` → **start adbd**; `setprop sys.usb.config.adbchk 0`
  （后者的 `sys.usb.config.adbchk=1` 由 `init.tcc803x.usb.rc` 的 host 分支设：`on property:sys.usb.config=host ... setprop sys.usb.config.adbchk 1`）
- ⇒ **开机走 host 分支 → adbchk=1 → start adbd → adbd 监听 5555**（⇒ f204 §1.2 已说，本轮复述有逐行）

### 2.5 `sys.usb.config` 全触发段（`init.tcc803x.usb.rc` 全清单）

| 触发 | 动作 |
|---|---|
| `sys.usb.config=none && configfs=1` | `os_desc/use 0` |
| `sys.usb.config=host && configfs=1` | 写 idVendor/idProduct → state host → config none → ifdown ncm0 → vendor.usb.configfs disable → **vendor.usb.mode usb_host** → **sys.usb.config.adbchk 1** |
| `sys.usb.config=host,adb && configfs=1` | 写 idV/idP → 变 `sys.usb.config host`（转上面） |
| `sys.usb.ffs.ready=1 && sys.usb.config=adb && configfs=1` | idV 0x18d1 idP 0x4ee7 → **UDC 11980000.dwc_otg** → **vendor.usb.mode usb_device** |
| `sys.usb.config=carplay && configfs=1` | iap2+ncm（ncm.usb0）→ **UDC 11980000.dwc_otg** → **vendor.usb.mode usb_device_carlife** |
| `sys.usb.config=carplay_connect` | ifup ncm0 |
| `vendor.usb.mode=usb_host/ usb_device / usb_device_carlife` | 三连 drdmode/vbus |
| `vendor.usb.configfs=disable` | UDC none / stop adbd / ffs.ready 0 等 |

system 侧 `init.usb.rc` / `init.usb.configfs.rc` 是 AOSP 通用模板（`configfs=0` 的旧段多半不执行，因为 `sys.usb.configfs 1`）。

### 2.6 adb 授权（f70 已确认）：`ro.adb.secure=1` + HmxSystemUI 无 `UsbDebuggingActivity` → 永远 unauthorized。

---

## 3. USB 角色切换的软件路径

### 3.1 framework 侧

- `UsbDeviceManager` / `UsbHostManager` 在 `services.jar` 里（AOSP，未见厂改标记）。
- **`sys.usb.config` 的 sepolicy**：类型 `system_radio_prop`；允许 set 的域 `system_server`、`system_app`、`vendor_init`（f196 引原文）→ **系统签名的 App(system_app) 可以 `setprop sys.usb.config adb`**，普通 shell 不行（permissive 例外）
- `vendor.usb.mode`：**只有 vendor_init**（即只能由 rc 的 on property 规则写）→ app/shell 不能设（除 permissive）
- `UsbManager.setCurrentFunction()` / `UsbDeviceManager` 的 `setCurrentFunctions` 需要 `MANAGE_USB`（signature）
- `UsbHostManager` / `UsbAlsaManager`：UsbHostManager 只在 `sys.usb.config` 的 host 模式下对应 (ehci 也 okay)

### 3.2 投屏中间件占 USB：`SimfUSBHost`

- 之前的调查（f50）：`SimfHal::SimfUSBHost` 全局单例，一条 USB 总线一个会话。
- 本轮检查：`libsimfhal.so` 在 `vendor_tree/lib` 中可 `strings`（`SimfUSBHost` / `IsCarPlayDevice` 等），没有新的发现。（未在本轮重写）
- `SimfUSBHost` 是走 libusb (`/dev/bus/usb`) 还是 UsbDeviceConnection？—— f50 已写；不要改
- `IsCarPlayDevice`（libsimfengine/sdk）是判定函数

### 3.3 `SYSTEM_CMD_USB_POWER_ONOFF(35)` 的调用链

- 常量名 `SYSTEM_CMD_USB_POWER_ONOFF = 35`（`f43/tp_system_consts.csv:75`；另 `f38_sdk_consts/sdk_constants.csv:491 CarSystemManager`）
- Java 接口：**`CarSystemManager.requestUSBPowerOnOff(...)`**（`f17_system/系统与车联网接口.md:14`，55 方法里）
- 底层属性：`VENDOR_SYSTEM_CMD` = **561031173**（`0x2170A805`）；system event `VENDOR_SYSTEM_EVENT` = 561029126（`0x2170A006`）（f43 §2.1）
- 枚举 `VendorSystemId.ID_CMD_USB_POWER_ONOFF = 0x23 = 35`（`<BaiduAdapterService_out>/.../VendorSystemId.smali:49`）
- **谁在发**：本轮没找到任何 APK 调它（grep `requestUSBPowerOnOff` 返回 0 除文档）
- **MCU 侧的动作**：命令名 `USB_POWER_ONOFF` + f43 表它标 "**USB 供电开关**"（f43 §2.3 危险命令）
  - 是断 VBUS 还是切 mux：**UNKNOWN**（无 MCU 固件对读）
  - 但**它只是供电**（VBUS），不是角色 → 通知 app 不能靠它切 host/device

### 3.4 有没有 USB mux 芯片 GPIO

- DTS: **无**（grep 'usb'=0；无 usb-mux/vbus-gpio/id-gpio 节点）
- 唯一「mux」得名是 `mux_host_phy@11DA00DC`（Telechips host PHY 复用，不是 GPIO mux 芯片）

### 3.5 开机角色如何确定

- `/vendor/default.prop`: `persist.sys.usb.config=host` → init.usb.rc `on boot && property:persist.sys.usb.config=*` → setprop sys.usb.config = host → 触发 host 分支 → vendor.usb.mode usb_host → drdmode host, vbus on
- `init.tcc803x.usb.rc:44`（在 `sys.boot_completed=1` 之前）: 注释「Remove following setting if want to start with device mode」：
  `setprop vendor.usb.vbus_ctrl enable` / `vendor.usb.ehci.vbus enable` / `sys.usb.controller none` / `sys.usb.configfs 1`
- ⇒ boot 时**不是先起 adb gadget**；`sys.usb.controller none` 把 UDC 解绑（把 USB 给 host 路径）。
- `sys.usb.config.adbchk 1`（host 分支设）→ init.humax.rc 关 adbd trigger → **start adbd**（listen 5555）— 这是「adbd 在 host 模式下也能起」的原因
- ⇒ **默认：host 模式 + adbd 起在 5555（TCP）**；USB 口跑 host。

### 3.6 「单 OTG 口 = host↔device 互斥」= 真（ONFIRMED）

- 一个 `dwc_otg@11980000` 口；`drdmode` 只有 host|device 两个值，`vendor.usb.mode` 只有一个标志位
- `sys.usb.config=adb` → `vendor.usb.mode=usb_device` ⇒ **同时**把 `vbus off`（自不供电给你），host 的 USB 外设（4G 网卡、CarPlay 盒子）失去。
- 「切 adb」= 「**断开投屏/外设**、切 peripheral，让 PC 供电」
- `usb_device_carlife` 是唯一“device 也供电”的形态 → 但也只给 CarLife 的 ncm+iap2 用。

---

## 4. 源码扒取产物（本轮新增文件/记录）

| 目标 | 产物 | 位置 |
|---|---|---|
| DTB USB 节点 | `dwc_otg@11980000`/`dwc3@11B00000`/`ehci@11A00000`/`ohci@11A80000` 全节点原文（dr_mode 缺） | `<DTB_DTS>` 4558–4635（本次临时；结论写入本文）|
| `init.tcc803x.usb.rc` 全 168 行 | 触发段 15+ 条（§2.5 表） | `<VENDOR_TREE>/etc/init/init.tcc803x.usb.rc` |
| `init.humax.rc`（18 行）| `service.adb.tcp.port 5555`、adbd trigger | `<VENDOR_TREE>/etc/init/init.humax.rc` |
| `init.usb.rc` / `init.usb.configfs.rc` | AOSP 模板（140 行各）| `<ROOT>/` |
| adbd | **`persist.vendor.humax.debug`**；版本 `28.0.0 rc1-DL3N...`；4,312 符号 not-stripped | `<ROOT>/system/bin/adbd` |
| VendorSystemId | `ID_CMD_USB_POWER_ONOFF=0x23` | `<BaiduAdapterService_out>/.../VendorSystemId.smali:49` |
| prop 全值 | 表 §2.3 | 各行 |

---

## 5. App 可行性结论（权限/签名矩阵）

### 5.1 「开 adb」路径（按可行性排序）

| # | 路径 | 需要 | 评级 |
|---|---|---|---|
| A | `settings put global adb_enabled 1`（或按 UI）| **WRITE_SECURE_SETTINGS**（只有 system/priv-app 或 root）| ⭐⭐⭐ 推荐；**系统签名**即可（platform key）。设后 `UsbDeviceManager` 会接收，看它是否配 USB function；**实测待** |
| B | `setprop service.adb.tcp.port 5555` + `ctl.start adbd` | 该属性 **init.humax.rc 已设 5555**（无需设）；`ctl.start adbd` 需 root/shell？ —— `ctl.start` 只有 init 可 → APK 不行，root 可 `start adbd` via `setprop ctl.start adbd` | 需 root |
| C | `UsbManager.setCurrentFunction()`（或 `UsbDeviceManager.setCurrentFunctions`）| **MANAGE_USB**（signature，仅 system）| ⭐⭐；**系统签名**可用（需 platform c 签） |
| D | 写 `/sys/class/android_usb/android0/*` 或 `/config/usb_gadget/...` | **root**（且 selinux 需该域）| 需 root |
| E | `CarSystemManager.requestUSBPowerOnOff()`（SYSTEM_CMD 35）| 需 `VENDOR_SYSTEM_CMD` 写权限（**`CarSystemManager` 是厂商 API，走 VHAL 的 vendor 权限**）| **只做 USB 供电**，不切角色；不是 adb 开关 |
| F | `setprop sys.usb.config adb` | **system_app**（system_radio_prop 允许 system_app）| ⭐⭐⭐ 系统签名 App 可以（permissive 下 shell 也行）|
| G | `setprop vendor.usb.mode usb_device` | 只有 `vendor_init` → **必须改 init.rc / 用 rc 连带** | 不可（不可由 App/shell）|

### 5.2 「USB 状态切换」路径

- gadget function 切换：`sys.usb.config`（上 F）→ 由 init 触发 `vendor.usb.mode` → drdmode 切换。**系统签名即可**（前提 `sys.usb.config` 的 sepolicy 允许 system_app）
- VBUS 控制：`vendor.usb.vbus_ctrl=enable` → 写 `/sys/module/tcc_dwc_otg/parameters/vbus_control_enable`。**该属性属于 vendor 属性，只有 vendor_init 能 set** → **App 不能**，只能通过 `sys.usb.config` 间接（如 usb_device → vbus off）
- host↔device 角色：通过 `sys.usb.config` 触发 vendor.usb.mode（同）
- `SYSTEM_CMD_USB_POWER_ONOFF`：可通过 `CarSystemManager`（需厂商权限，system 签名）

### 5.3 哪些**不要 root** / 必须 root / 必须改 boot.img

| 路径 | 不 root（系统签名）可行? | 必须 root | 必须改 boot.img |
|---|---|---|---|
| `settings put global adb_enabled 1` | ✅ **系统签名** (WRITE_SECURE_SETTINGS) | — | no |
| `UsbManager.setCurrentFunction()` | ✅ 系统签名 (MANAGE_USB) | — | no |
| `setprop sys.usb.config adb` | ✅ system_app | — | no |
| `setprop service.adb.tcp.port` | 该属性已=5555，不需 | — | no |
| `ctl.start adbd`（`setprop ctl.start`）| ❌ | ✅ root | no |
| 写 `/sys/class/android_usb/android0/*` or configfs | ❌ | ✅ root | no |
| `vendor.usb.mode=usb_device` | ❌ **vendor_init only** | — | 需 **init rc 修改**（读 rc 规则或改 boot）|
| `vendor.usb.vbus_ctrl` | ❌ | — | 需 init rc |
| `CarSystemManager.requestUSBPowerOnOff` | ✅ system 签名（厂商权限）| — | no |
| 改 `ro.adb.secure` | ❌ | — | ✅ 改 vendor.img（f204）|
| 改 `persist.sys.usb.config` | 该属性 → `/vendor/default.prop` 是 read-only | — | ✅ vendor.img 改 |
| 改 `persist.vendor.humax.debug` | 属性 persist → 可 set？ | — | see §2.2（仅logging）|

### 5.4 manifest 权限草案 + 签名要求

```
<uses-permission android:name="android.permission.WRITE_SECURE_SETTINGS"/>   // system|signature
<uses-permission android:name="android.permission.MANAGE_USB"/>               // signature
<uses-permission android:name="android.permission.ACCESS_USB"/> (若存在?) // 查 AOSP

<uses-permission android:name="android.permission.WRITE_SETTINGS"/> // 可能需要
<uses-permission android:name="android.car.permission.CAR_VENDOR_EXTENSION"/> // 写 vendor 属性 (CarClusterManager 那一家)
```

- 签名：**platform key（平台签名）** 才能拿 `WRITE_SECURE_SETTINGS`/`MANAGE_USB` —— 本机 `ro.build.tags=release-keys` 且无 platform 密钥（f157），
  所以**唯一能装"系统签名 App"的办法** = 用 **已刷的 system 分区中已有 system 签名**？—— 不行：现有 system app 未必共享 uid。
  **要么改 system 分区（加 APK）+ 用该机 platform key 签**（我们没有），要么走 **root**（改 ro.adb.secure=0 后 `adb root`）。
  **⇒ 若不能改 system.img，就用 ADB over TCP + adb root（f204 已经做到）**。

### 5.5 更现实的退路：adb over TCP

- `service.adb.tcp.port=5555` 开机已设（init.humax.rc），`adbd` 开机也被 adbchk 拉起（§2.4）→ 只缺 `ro.adb.secure=0`（f204 改法 A）→ `adb connect IP:5555`
- 不占 USB 口（网卡/热点都行）→ 与投屏共存（f69 有 USB 网卡流程）
- **这就是最终推荐：先走 f204 A（ro.adb.secure 0）→ TCP adb root → 之后再谈 App**

---

## 6. 实车验证清单（离线查不清）

| # | 命令/动作 | 期望 | 判定什么 |
|---|---|---|---|
| 1 | `getprop | grep -E "usb|adb"` | `sys.usb.config=host` / `vendor.usb.mode=usb_host` / `service.adb.tcp.port=5555` / `ro.adb.secure=1` | 默认态是否与静态一致 |
| 2 | `cat /sys/class/udc/*` | 只有 `11980000.dwc_otg` (可能 none) | 单 controller |
| 3 | `ls /config/usb_gadget/g1`、`cat /config/usb_gadget/g1/UDC` | UDC 空（`none`）| UDC 是否已解绑（host 在用）|
| 4 | `ls /sys/class/android_usb/android0 2>/dev/null` | （可能无）| 该 sysfs 是否存在（legacy）|
| 5 | `dumpsys usb` | 看 `mCurrentFunctions`/`mUsbDataProting` 等 |
| 6 | `ls /sys/devices/platform/11980000.dwc_otg/{drdmode,vbus}` → cat 两者 | host / on | 当前角色 |
| 7 | `setprop sys.usb.config adb`（先有 root/shell permissive）| 读 `vendor.usb.mode` 变 usb_device + 插 PC 出现 18d1:4ee7 | 验证 "setprop 切 device" |
| 8 | `getprop sys.usb.state` | = config |
| 9 | 插拔 USB：`getprop sys.usb.state` 变不变？`init.svc.adbd` 是否 running | 若 adbd 起 | 开机是是否已起 adbd |
| 10 | `getprop persist.vendor.humax.debug`（是否可 set + 是否影响 adb 授权）| 未定 | §2.2 猜测 |
| 11 | `settings get global adb_enabled` -> put 1 → `getprop init.svc.adbd` | 若 1 → adbd 起 | A 路径 |

---

## 7. 未定（UNKNOWN）清单

| # | 问题 | 卡点 |
|---|---|---|
| 1 | `dwc3@11B00000` / `ehci@11A00000` 是否对应另一个 USB 口 | 无 DTS 端口描述，无第二个 connector 证据 / 需实车 ls |
| 2 | `SYSTEM_CMD_USB_POWER_ONOFF` MCU 侧动作（断 VBUS or mux）| 无 MCU 固件 |
| 3 | `persist.vendor.humax.debug` 除日志外的作用 | 未见旁路（仅 log） |
| 4 | 有无 USB hub 芯片 | DTS 无 |
| 5 | `UsbDeviceManager` 在 `adb_enabled=1` 后是否会自动配 adb 功能 | 静态看不出（看运行时 dumpsys）|
| 6 | `sys.usb.config` 的 sepolicy 是否允许 `system_app` 会成功写 | permissive 下会 pass，实车需要试 |

---

## 8. 复核命令（可重跑）

```bash
# 0) 三阶段包解包（本报告取证基线）
SRC="<STAGE3_SUF>"
python3 tools/hmfw_build.py unpack "$SRC" -o <STAGE3_UNPACK>
sha256sum <STAGE3_UNPACK>/vendor.img   # 860768de569f9d569e91e645596405ae1230ba124bac01560e16545f6c841d67
D=/usr/local/opt/e2fsprogs/sbin/debugfs
$D -R "cat /build.prop" <STAGE3_UNPACK>/vendor.img | sed -n 133p   # ro.adb.secure=1
# 原厂对照（同值）
$D -R "cat /build.prop" <STOCK_VENDOR_IMG> | sed -n 133p                          # ro.adb.secure=1
# DTS
dtc -I dtb -O dts <DTB_IMG> -o <DTB_DTS>
grep -n "dwc_otg\|dwc3\|ehci" <DTB_DTS> | head
grep -c "dr_mode" <DTB_DTS>     # 0
# rc / adbd（同值，原厂/三阶段一致）
$D -R "cat /etc/init/init.tcc803x.usb.rc" <STAGE3_UNPACK>/vendor.img | sed -n 1,168p
$D -R "cat /etc/init/init.humax.rc" <STAGE3_UNPACK>/vendor.img
$D -R "cat /system/bin/adbd" <STAGE3_UNPACK>/system.img | strings | grep -i humax
# VendorSystemId
grep -n USB_POWER <BaiduAdapterService_out>/.../VendorSystemId.smali
```
