> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# PROJECT_STATUS · T3113C 项目状态（Phase IX 收口）

> Phase Next IX · 收口点。**本轮起：静态研究阶段冻结。**
> 后续只有当取得「新的真实设备 / 运行日志 / 授权资料 / 恢复条件」时，才重开对应研究任务。

---

## 0. 一句话

**Phase I–VIII 静态研究收口；成果已转化为 FW/HMFW Studio 的构建检查（`fw_build_preflight.py` + `fw_pipeline.st_preflight` + 测试 + git commit）。
现状：**静态结论齐；**真车/ARM 全 BLOCKED / WAITING_FOR_DEVICE**。**

---

## 1. 已确定（已落成本轮工程资产）

| 结论 | 状态 | 落成 |
|---|---|---|
| 原架构可保留、可复用；不强制拆独立 APK | CONFIRMED | `fw-runtime-compatibility/` |
| 5 功能都有可复用实现 | CONFIRMED | `fw-thirdparty-reuse/` |
| H1：sharedUID 签名不一致 → 4 包被丢 | AOSP 9 实验支持（未实车）| `fw-platform-validation/SHARED_UID_AOSP_EXPERIMENT.md` |
| 最小改动 = S0/S1（不动或只换钥）| 建议 | `fw-runtime-compatibility/MINIMAL_CHANGE_DECISION.md` |
| 构建前体检 | **本轮工程** | `fw_build_preflight.py` |
| 正确 L 级（正式 vs probe 分开）| CONFIRMED | `fw-runtime-compatibility/CORRECTED_RUNTIME_EVIDENCE.md` |
| 已知失败方案索引 | — | `KNOWN_FAILURES.md` |
| 产物注册表 | — | `ARTIFACT_REGISTRY.md` |

## 2. 未解决 / BLOCKED（收口时点）

| 项 | 状态 |
|---|---|
| 真车只读诊断（dumpsys/logcat）| **WAITING_FOR_DEVICE** |
| ARM32 环境 / native load | **BLOCKED_BY_HARDWARE** |
| 蓝牙 / 台架 / 恢复 | BLOCKED_BY_HARDWARE / 不具备 |
| 原架构 ③④⑤ 运行验证 | UNKNOWN |
| lxm 授权 | 需第三方授权 |
| 原第三方 H1-gap（lxm=DriveMods vs HUMAX）| UNKNOWN |

## 3. 现在的「可出售/可交付」边界（保守）

**能说**：
- 研究结论、构建前体检工具、产物注册、失败教训
**不能说**：
- 「真车已验证/能跑」「固件可用」「已上线」

## 4. 下一阶段 trigger（重开条件）

- 取得真车连接 → 跑 `device_readonly_probe.sh`（`fw-platform-validation/evidence/`）
- 取得 ARM 设备 → 跑正式 AndroidAuto-45-test（L1→L6）
- 取得 lxm 授权 → 设置菜单可启用
- 取得恢复条件（回滚/整盘备份验证）→ 才谈台架/真车

## 5. 关键资产位置

| | |
|---|---|
| 研究总索引 | `out/fw-research-closeout/RESEARCH_MASTER_INDEX.md` |
| 构建检查 | `tools/fw_build_preflight.py` · `tools/test_fw_build_preflight.py` · `tools/fw_pipeline.py`（st_preflight）|
| 本轮 docs | `out/fw-research-closeout/*.md`（7 件）+ PHASE_IX_CHANGE_RECORD |
| git | `out/fw-research-closeout/engineering-commit/` (commit cade3b0) |

## 6. 冻结声明

**本阶段（Phase IX）结束后：静态研究阶段冻结**（不再开展反编译/证书扫描/签名机制/架构研究）。
仅当「新设备 / 运行日志 / 授权资料 / 恢复条件」出现时重开。
