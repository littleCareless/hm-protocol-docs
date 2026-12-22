> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# CUSTOMIZATION_OPPORTUNITIES · 二次开发能力清单 (Task H)

> Phase Next X · Task H。基于以上研究，**优先找「基于现有组件实现新功能/改善原有功能」**。
> **不重写已有功能**；不绕授权；不改安全校验。

---

## 0. 一句话

**「低改造成本 / 高确定性」的机会：配置级（改 config 值）→ 扩展配置字段 → 复用公开接口
（ContentProvider / Broadcast / IConfigService）→ 加菜单项。**
**「不要做」：重写 CarPlay/AA/菜单；改 lxm 授权；动 siwmdk/sysmodule 安全校验。**

---

## 1. 机会表（按成本低→高，合法）

### A. 只改「配置值」（零代码，最高确定性）

| 机会 | 改什么 | 依据 |
|---|---|---|
| **TTL 设置** | `TTLSettings.ttl_value`（默认 65）+ ipv4_fix/ipv6_fix/ipv6_disable | LXM SettingsTTLActivity（已存在页）|
| **CarPlay 音频修正** | `AudioSettings.carplayCallMicFix1` / `carplayCallVolFix1`（默认 true）| SettingsAudio |
| **全屏投影** | `ProjectionConfig.fullscreen` | SettingsAdvanced |
| **USB hub 兼容** | `UsbSettings.usb_hub_compatibility` | SettingsAdvanced |
| **AA 屏幕分辨率** | `screen_width`/`screen_height`/`screen_dpi`（默认 800/480/160）| AA Settings SharedPreferences |
| **AA 帧率/音质** | `framerate_restrict_to_30` / `use_aac_for_media_stream` | AA Settings |
| **实时/自动** | `auto_start_projection` / `wifi_auto_start` | AA Settings |
| **热键映射** | `HotKeyModel.{key,keyDisplay,actionNormal,actionLong}` | LXM hotkey |
| **本地化** | `LanguageFix.forceClusterEN/ZH` | SettingsLocalization |
| **Cluster 天气** | `ClusterSettings.send_weather` | SettingsAdvanced |
| **VR 识别文本** | `VRSettings.show_recognized_text` | SettingsAdvanced |
| **菜单布局** | `MenuSettings.crow/ccol/ipage_min/max/pages` | MenuSettings |
| **应用级 AppSettings** | autorun/clock/delay/fullscreen/microphone/voiceCmd… | AppSettings |

**⇒ 都是「改一个 config 字段」→ 不需要重写页面（页面已存在）**。

### B. 用公开接口（API）而不改内部

| 接口 | 怎么用 | 依据 |
|---|---|---|
| **`IConfigService`（1004/1003）** | 直接读/写 lxm 的 config 对象（需同进程/同 uid）| BRIDGE_ARCHITECTURE |
| **ProjectedDB ContentProvider** | `content://com.humaxdigital.projected/device_list` 读/写投影设备（需 READ/WRITE_DATABASE 权限）| PROJECTED_DB_ANALYSIS |
| **AA 广播** | `AndroidAutoBroadcastAction/Manager`（`AndroidAutoReceiver` 等）| AA |
| **CarPlay 广播** | `CarPlayIntentReceiver` / `ACTION_CARPLAY` | CarPlay |
| **系统 Settings.Global** | 部分设置 | — |

### C. 扩展（扩展字段/加菜单项）

| 机会 | 成本 | 注意 |
|---|---|---|
| 给 LXM 菜单**加新设置页**（仿 SettingsXxxActivity）| 中 | 需 lxm 授权（重打包 lxm-app-menu.dex）|
| **`MenuSettings.pages` 加菜单项** | 中 | 可编程（`setPackage(page,row,col,pkg)`）|
| AA `SettingsActivity` 加项（SharedPreferences key）| 低-中 | AA 可重打包（`AndroidAuto-45-test.apk` 已能 build）|
| 新 `ProjectionView` 分辨率 | 中 | ProjectionViewFactory |
| `supported_systems` 扩 | 低 | DB 列 |

### D. 不要做（不行/不允许）

| ❌ | 理由 |
|---|---|
| 重写 CarPlay/AA/菜单 | 已有完整实现 → REUSE |
| 改 `lxm.bridge.License` / `IConfigService` 校验 | 绕授权 |
| 改 `CustomBridge.escalate` / siwmdk | 安全/特权边界 |
| 把 156B 空壳当「无实现」 | 已发现真实现 |

## 2. 能力矩阵（第二版 = 已实现 → 可改）

| 能力 | 已存在 | 已理解 | 可配置 | 可合法改 | 可合法扩 | 依赖硬件 | 依赖授权 | 尚未确认 |
|---|---|---|---|---|---|---|---|---|
| CarPlay | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | Cinemo | 真车 |
| Android Auto | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — | 真车 |
| LXM 菜单（25 Activity）| ✅ | ✅ | ✅ | ✅ | ✅ | | **lxm 授权** | |
| App 管理（5 Activity）| ✅ | ✅ | ✅ | ✅ | ✅ | | lxm 授权 | |
| ProjectedDB | ✅ | ✅ | ✅ | ✅ | ✅ | | — | |
| sysmodule | ✅ | ✅ | | | | | lxm 授权 | |
| bridge | ✅ | ✅ | | | | | lxm | |
| siwmdk.ko | ✅ | 部分 | | | | | | ? |
| IConfigService | ✅ | ✅ | ✅ | ✅ | ✅ | | lxm | |

## 3. 「优先」排序（推荐）

1. **配置级**（A）：改配置值就能「改善原有功能」— 零代码，确定性最高
2. **公开接口**（B）：ContentProvider / 广播 — 不用碰内部
3. **扩展**（C）：加菜单项 / AA 设置项 — 要重打包（合法授权下）

## 4. 证据（绝对）

- `LXM_MENU_DEEP_ANALYSIS.md`（页/配置/默认值）
- `ANDROID_AUTO_DEEP_ANALYSIS.md`（Settings keys）
- `PROJECTED_DB_ANALYSIS.md`（provider）
- `BRIDGE_ARCHITECTURE.md`（IConfigService）
- `out/fw-thirdparty-reuse/COMPONENT_REUSABILITY_MATRIX.md`
