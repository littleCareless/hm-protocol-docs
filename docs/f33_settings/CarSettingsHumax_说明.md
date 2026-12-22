> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# CarSettingsHumax 核查结论（原生设置，无厂商定制）

> 这是个**否定性结论**，但很重要：省掉继续挖的时间。

## 一、结论

`CarSettingsHumax.apk`（15.6 MB，system/app）**就是 AOSP 车机 Settings**，没有厂商定制。

| 检查项 | 结果 |
|---|---|
| dex 内 `Humax` / `HUMAX` / `hkmc` 字符串 | **0 命中** |
| 包结构 | `android.car.settings` / `androidx.car.*` / `com.android.settingslib.*` |
| 特有 Settings 键（`android.extension.car.*`） | **0 个** |
| 典型内容 | `settingslib.development`（开发者选项）、蓝牙各 profile、PreferenceFragmentCompat |

⇒ **厂商设置项不在这个 App 里**，全部集中在 `HumaxEngineeringMode`（见 `f32_engmode`）。

## 二、对"遗漏排查"的意义

| 之前担心 | 实际 |
|---|---|
| 设置里可能有隐藏的开发者项/音量校准 | ❌ 没有，都是 AOSP 标准项 |
| 可能有未记录的 Settings 键 | ❌ 一个都没有 |
| 音量设置页在哪 | 不在 Settings，是独立 Activity（`com.humaxdigital.setup`，见 `f24_audio_channels` 的 `VOLUME_SETTINGS_REQ_*` 广播） |

## 三、剩下的设置类入口（已覆盖）

| 入口 | 文档 |
|---|---|
| 工程模式（诊断/标定/OTA 开关） | `f32_engmode/工程模式全表.md` |
| 音量设置页（独立 Activity） | `f24_audio_channels` + `f29_media_control` |
| 用户档案 / 授权 | `f17_system`（TMS 域） |
