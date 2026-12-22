> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# UNKNOWNS · 未确认事项清单

> 状态：❓ UNKNOWN ｜ ⛔ BLOCKED ｜ ⚠️ INFERRED
> 「谁能答」列：**工程 Agent** 可试 / **原研究者**（我）继续 / 需真车

---

## 1. 仿真/启动类（最急）

| 项 | 状态 | 谁能答 |
|---|---|---|
| **late-init 根因（`wait_for_coldboot_done` 之后）** | ❓ | 原研究者（需要新证据）|
| init 二进制内部 early-init→init 调度 | ❓ | 原研究者 |
| 厂商 init 是否存在非 AOSP 自定义逻辑 | ⚠️ | 原研究者 |
| zygote / system_server / SurfaceFlinger 能否起到 | ❓ | 工程 Agent（突破 late-init 后才可测）|
| QEMU 上 GPU/DRM 能否真渲出画面 | ❓ | 工程 Agent |
| `adb sleep`（adb可用性）| ❓ | — |

## 2. 硬件/驱动类

| 项 | 状态 |
|---|---|
| 内存容量 / 具体规格 | ❓ |
| TCC803x GPU 型号 / 驱动 | ❓ |
| MCU 协议细节（指令级）| ❓（只有 MicomAudioManager 等间接证据）|
| CAN 通信细节/数据流 | ❓（只到 VehicleProperty 枚举 1022 条）|
| 触摸/按键 的设备节点 | ❓ |
| `tcc-cp` I²C 的协议 | ❓ |

## 3. 授权/安全类（**不得绕**）

| 项 | 状态 |
|---|---|
| lxm 授权（bundle FULL 云端激活 `drivemods.org`）| ⛔ BLOCKED（需授权）|
| Cinemo SDK 授权 | ⛔ BLOCKED |
| DRM 完整还原 | ❓ |
| `/.cryseed`（16B 水印）是什么 | ❓（以为密钥，AES 试失败）|

## 4. 数据/协议细节

| 项 | 状态 |
|---|---|
| 有些 AIDL 方法内部的权限点 | ⚠️ 部分（`aidl-perms-by-method.json`）|
| `IConfigService` 1002 的语义 | ⚠️（只知 h(j,str)）|
| 某些 config 的合法范围 | ⚠️（schema 里只 common）|
| `HomeDatabase` 更深（submenu）| ⚠️ |

## 5. 「为何变了」类

| 项 | 状态 |
|---|---|
| **2026-12-09 23:01 谁改了 store 的 factory/thirdparty system/vendor（sha 与 README 表不符）** | ❓ 已缩小范围：见 §5 注 |
| — 已记录的实测：factory system `ce823b8c`、thirdparty system `87785a4c`、verified `d5f16698`、factory vendor `724588ad`、thirdparty vendor `b0e2328f` | 实测 2026-12-17 |
| 原厂 vs thirdparty 89 个文件差异逐一 | 有（`fw-analysis`）|
| 原厂 H1-gap（lxm-app-menu DriveMods vs HUMAX 同组不同签）为何不炸 | ❓ |
| 「哪条路线（P/T）真刷成功过」 | ❓（用户不记得）|

## 6. 需真车才能证

| 项 | 状态 |
|---|---|
| 真车 dumpsys/logcat | ⛔ WAITING_FOR_DEVICE |
| 真车上的运行 | ⛔ |
| 台架（线束/回滚） | ⛔ |

---

## 7. 「需我（原研究者）继续」的 已列

1. late-init 根因（更深的）
2. init 二进制调度
3. 硬件/驱动（缺硬件）
4. 授权链（lxm）

## 8. 提问题

→ 放 `K5-Research-Exchange/requests/pending/<date>-<slug>.md`


---

## 9. 附：sha 不一致的追查记录（2026-12-17）

- 旧 README表：factory system `f96f1853` / thirdparty `632b62b3` / verified `f6c51f45` / factory vendor `e7565d62` / thirdparty vendor `860768de`
- **`632b62b3` 在大量 20261113 审计 json 与 w24 复核报告里都是「第三方原 system」** → 旧值一度是权威
- w24 复核报告(11-14)：**普通/细切版 system 回建 = `d5f16698`**、诊断版/指定原包 = `632b62b3` → `d5f16698` 早已存在
- `out/fwlab-testbench/runs/*/result.json`：同一个 store thirdparty system 的 sha 在 12-09 变过多次：
  21:50 `19f05666` → 22:55 `52c2eb13` → (现在) `87785a4c`（另有 21:16 `75da82af`）
- 12-09 23:01~23:02 同一时刻 5 张 system/vendor 被 touched（factory/thirdparty/verified/ours）
- 已排除：store thirdparty init.rc 没有被 fwlab-testbench 的 `#restorecon/#mount bpf` 打补丁；store thirdparty 内容仍带 CarPlay/AA/lxm（正确）
- 疑：fwlab-testbench 的 test.sh 用 `readonly=on` 跑 system → 理论上不该改；但仍测到 sha 变 → **未查明**
- **⇒ 结论：UNKNOWN；引用 sha 用本目录实测值；用旧值前先确认**


---

## 10. 已解（2026-12-19）：sha 为什么变 → 旧版 Go 测试的 QEMU 自检写到了磁盘

**`work/scratch/studio-offline-audit-20261219.md` 给出原因**：
旧版 `hmfw-studio` Go 测试的「启动自检」把系统镜像**当可写 raw 设备**传给 QEMU（未隔离）→ 写进镜像。
- 12-19 又变：factory sys `7a7e44c0`、thirdparty sys `8a34d8d8`、vendor `ded4c3d4`/`011a2d18`
- 修复：`tools/fw_bootcheck.py` 用 QEMU 临时快照 → 复测 7/7、前后 sha 不变
- 结论：**镜像不能当原始基线**；用原始 SUF（factory `c133239d` / thirdparty `e6f9c43a`）重建可回原样
- 之前 12-09 那批变化（`ce823b8c`/`87785a4c`）应与同一原因相关（旧自检写镜像）→ 从 UNKNOWN 改「已解（疑）」
