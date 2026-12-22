> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

> 🔴 **重要更正（四车型全部解包后）**：本文原写「HDMI 是 DL3C 独有」——**错了**。
> 实测四车型：`DL3C-T3103C` **也没有 HDMI**（502 文件、hwcomposer 与 DL3N 同哈希）。
> 真正带 HDMI 的是 **T3106C 这一个硬件型号**（DL3C-T3106C 独有），与 DL3N/DL3C 平台无关。
> 因此"DL3C 有扩展显示"这一前提不成立，下面的技术结论仍然有效，但**归属要改成 T3106C**。

# T3106C 的 HDMI 扩展显示栈：它怎么用，能不能借鉴

> 起因：T3106C 比其余三个型号多 5 个 HDMI/扩展显示库，想知道能不能把这套思路搬到 DL3N 上。

**结论：搬不了。** 但搞清楚了一件更重要的事 —— 第二屏在 DL3C 是**硬件层能力**，所以我们原来那条 socket 路线的定位要重新理解。

---

## 一、证据链

### 1. 这 5 个库谁在用？—— **只有 hwcomposer**

遍历 DL3C vendor 全部二进制，含 `libhdmi` / `libextenddisplay` / `libHdcp` 字符串的只有：

> 公开版省略原文的代码或命令示例。

**没有任何 APK 或系统服务链接它们。**

### 2. 两个机型的 hwcomposer 对比

| 机型 | 大小 | SHA-256（前 32） | 依赖 HDMI 库 |
|---|---|---|---|
| DL3N（本车） | 115,384 B | `4eb9c4d09ebc3983cc2e4a5dc8928f` | ❌ **无** |
| DL3C | 115,372 B | `33b3dd81426ff1d2edc9afe17144e2f5` | ✅ `libHdcpHdmi` + `libextenddisplay` |

⇒ 同样是 `hwcomposer.tcc803x.so`，DL3C 那版**编译时就把 HDMI 输出编进去了**，DL3N 那版没有。

### 3. 应用层有没有 HDMI 代码？—— 几乎没有

扫 DL3C 全部 93 个 APK 的 dex：

| APK | 命中 | 性质 |
|---|---|---|
| `SettingsProvider` | 5 处 | `hdmi_control_enabled`、`hdmi_control_auto_wakeup_enabled` 等 —— **标准 Android HDMI-CEC 设置项**，与显示无关 |
| `HmxSystemUI` | 2 处 | `SOURCE_HDMI` —— MediaRouter 路由常量 |
| 其余 16 个 | 各 1 处 | 均为 `extservice` 子串误命中 |

**⇒ 没有任何应用自己渲染到 HDMI。**

---

## 二、这说明什么

DL3C 的第二屏是 **Android 标准的多显示（multi-display）**：

> 公开版省略原文的代码或命令示例。

- 应用**不需要知道**有第二块屏，用标准 `DisplayManager` / `Presentation` 就能往上面画
- 能力在 **HWC + 板级**，不在应用

DL3N 的 HWC 根本没有这条路 ⇒ **不是软件开关，是硬件/板级差异**。

---

## 三、对本车（DL3N）投屏的三条路

| 路线 | 可行性 | 说明 |
|---|---|---|
| **A. 走 HWC / HDMI** | ❌ **不可能** | 本车 HWC 无 HDMI 通路，且无 HDMI 硬件 |
| **B. VirtualDisplay + MediaCodec + socket** | ⚠️ 技术上可行，但**当前是死代码** | 就是原厂 `ClusterDisplayProvider` 的设计：虚拟显示 → H.264 → `ServerSocket(5151)`。已确认 `new ClusterDisplayProvider` 全系统零引用，且无 5151 客户端 |
| **C. 只推文本/图标（属性族）** | ✅ **现成可用** | `CANTX_CLU_TBT_*` 系列，仪表自己画界面。见 API 手册 §5 |

**⇒ 本车唯一可用的投屏是 C 路线（推数据，不推画面）。**

---

## 四、B 路线还能不能捡起来？（借鉴点）

能，但要清楚代价。原厂那套参数是完整的：

| 参数 | 值 |
|---|---|
| 分辨率 | 1280×720 |
| 码率 | 6,144,000 bps |
| 帧率 | 25 fps |
| 编码 | H.264 baseline / level 512 |
| 封装 | raw Annex-B |
| 传输 | `ServerSocket(5151)` |

**要复活它需要**：
1. 找到/写一个接收端（原厂没有客户端）
2. 自己实例化 `ClusterDisplayProvider`（原厂从没 `new` 过）
3. 处理 HWC 无 HDMI 时虚拟显示的性能开销（软编码 720p25 对 TCC803x 是负担）

**判断**：与其复活这条，不如直接用 C 路线 —— 仪表自己渲染导航箭头/距离/路名，效果一样，零性能开销。

---

## 五、DL3C 研究的真正收获

| 收获 | 说明 |
|---|---|
| **排除了硬件幻想** | 别指望"打开某个开关就有 HDMI"，物理上没有 |
| **确认 C 路线是唯一正解** | 不是权宜之计，是本车架构决定的 |
| **多车型适配提醒** | 若将来支持 DL3C，投屏可走标准多显示；DL3N 只能走属性族 —— **两条实现不能共用** |
| **HWC 差异可检测** | 运行时可用 `dumpsys SurfaceFlinger --display-id` 判断有无第二块屏 |

---

## 六、验证方法（实车）

> 公开版省略原文的代码或命令示例。

> 公开版省略原文的代码或命令示例。

本车预期：**无输出**。
