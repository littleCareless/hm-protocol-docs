> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# CarLife 方向盘按键映射全表（可直接给 CarPlay 复用）

> 来源：`HumaxCarlife` 的 `broadcast/HardKeyReceiver` + `touch/TouchListenerManager.sendHardKeyCodeEvent`
> + `CarLifeTypes.CL_KEYCODE_e`（49 项枚举）。
> 一句话：**10 个车机键码里，只有 6 个真正映射到 CarLife 协议命令**，其余是状态机副作用或有意义地不处理。

## 一、SWC → CarLife 映射表

| 车机键码 | AOSP 名称 | 语义 | CarLife 处理 | 目标枚举 | 序号 |
|---|---|---|---|---|---|
| 3 | `HOME` | 主页 | 仅常量存在，未使用 | — | — |
| **5** | `CALL` | 接听 | UP 且 CarLife 在前台 → 发 `TEL` | `eCL_KEYCODE_TEL` | 28 |
| **6** | `ENDCALL` | 挂断 | UP：通话中→`PHONE_END`；VR 中→`VR_STOP` | `PHONE_END` / `VR_STOP` | 2 / 33 |
| **110** | `BUTTON_MODE` | 媒体源切换 | 不映射枚举，走状态机（`setModeKeyPressed` + mediaOSD） | — | — |
| **164** | `VOLUME_MUTE` | 音量静音键 | UP 且 CarLife 是最后源、未播放/未通话/无VR → 发 `MUSIC RUNNING` **起播** | `MUTE`（起播分支） | 18 |
| 166 | `CHANNEL_UP` | 上一台/上一曲 | 媒体播放中仅弹 OSD「不支持」 | — | — |
| 167 | `CHANNEL_DOWN` | 下一台/下一曲 | 同上 | — | — |
| **231** | `VOICE_ASSIST` | 语音 PTT | UP：按 VR 状态机发 `VR_START` 或 `VR_STOP` | `VR_START` / `VR_STOP` | 32 / 33 |
| **274** | `MEDIA_STEP_FORWARD` | SWC 下一曲 | UP 且在 CarLife 源 → 发 `SEEK_SUB` | `eCL_KEYCODE_SEEK_SUB` | **14** |
| **275** | `MEDIA_STEP_BACKWARD` | SWC 上一曲 | UP 且在 CarLife 源 → 发 `SEEK_ADD` | `eCL_KEYCODE_SEEK_ADD` | **15** |

### 三个必须注意的点

1. **方向是反的**：`274`（FORWARD，下一曲）→ `SEEK_SUB`(14)；`275`（BACKWARD，上一曲）→ `SEEK_ADD`(15)。
2. **166/167 是"故意不处理"**：只弹一次"不支持"提示，不发给手机。
3. **164 会"顺手起播"**：在"CarLife 是最后媒体源"且当前没在播时，按静音键等于**开始播放**（副作用，不是静音）。

## 二、门禁条件（哪些状态下不发命令）

`HardKeyReceiver` 在每个分支前都查状态机，不满足就 return：

| 条件 | 影响 |
|---|---|
| `isCarLifeInForeground()` | 5/6 的 TEL 与 PHONE_END 需要在前台 |
| `checkCarLifeIsLastMode(context)` | 164、274、275 需要 CarLife 是当前媒体源 |
| `isInCallingState()` | 通话中按 231/274/275 → 只弹 OSD |
| `isEmergencyMode()` | 紧急模式 → 一律不做 |
| `isSetupVolumeVisible()` | 设置音量页 → 274/275 不做 |
| `isCameraOn(context)` | 倒车影像 → 231 只弹提示 |
| `isAVInOFFState()` / `isPowerInOFFState()` / `isDisplayOFFState()` | 熄屏/关源 → 231 不做 |
| `isCarLifeVRShown()` | VR 显示中 → 231 变成 `VR_STOP`；110 会先发 IDLE 模块状态 |

## 三、`CL_KEYCODE_e` 完整枚举（49 项，序号即 SDK 侧取值）

| 序号 | 名称 | 序号 | 名称 |
|---|---|---|---|
| 0 | `HOME` | 25 | `MOVE_UP_RIGHT` |
| 1 | `PHONE_CALL` | 26 | `MOVE_DOWN_LEFT` |
| 2 | `PHONE_END` | 27 | `MOVE_DOWN_RIGHT` |
| 3 | `PHONE_END_MUTE` | 28 | **`TEL`** |
| 4 | `HFP` | 29 | `MAIN` |
| 5 | `SELECTOR_NEXT` | 30 | `MEDIA_START` |
| 6 | `SELECTOR_PREVIOUS` | 31 | `MEDIA_STOP` |
| 7 | `SETTING` | 32 | **`VR_START`** |
| 8 | `MEDIA` | 33 | **`VR_STOP`** |
| 9 | `RADIO` | 34–43 | `NUMBER_0` … `NUMBER_9` |
| 10 | `NAVI` | 44 | `NUMBER_STAR` |
| 11 | `SRC` | 45 | `NUMBER_POUND` |
| 12 | `MODE` | 46 | `NUMBER_DEL` |
| 13 | `BACK` | 47 | `NUMBER_CLEAR` |
| **14** | **`SEEK_SUB`** | 48 | `NUMBER_ADD` |
| **15** | **`SEEK_ADD`** | | |
| 16 | `VOLUME_SUB` | | |
| 17 | `VOLUME_ADD` | | |
| **18** | **`MUTE`** | | |
| 19 | `OK` | | |
| 20–24 | `MOVE_LEFT` … `MOVE_UP` | | |

> 注意：`VOLUME_SUB/ADD`(16/17) 在方向盘路径里**没有被使用**——音量键根本不进 App（见 `f25_swc_keys`）。

## 四、给 CarPlay 复用：怎么改

| 项 | CarLife 做法 | CarPlay 该怎么改 |
|---|---|---|
| 274 下一曲 | → `SEEK_SUB` | iAP2 用 `NextTrack`(0x000B) 或 `Maneuver` 里的 track 命令，**不要照抄 SUB 的方向语义** |
| 275 上一曲 | → `SEEK_ADD` | iAP2 `PreviousTrack`(0x000C) |
| 231 语音 | VR 状态机决定 START/STOP | iAP2 用 `VoiceRecognitionStart`/`End`（按会话状态切换） |
| 164 静音 | 兼作"起播" | 建议**只做静音**，别复制这个副作用 |
| 110 模式 | 状态机切源 | 同 CarLife：先判断自己是不是当前源再切 |
| 166/167 | 弹"不支持" | 若要支持"上一台/下一台"，需自行定义（iAP2 无对应） |

## 五、最小实现骨架（CarPlay 侧）

> 公开版省略原文的代码或命令示例。

## 六、验证

> 公开版省略原文的代码或命令示例。
对照本表即可确认哪个键走到了哪个枚举。

## 七、配套文件

- `swc_to_carlife_map.csv`：10 键 → 枚举映射（含条件列）
- `carlife_keycode_enum.csv`：49 项枚举与序号
