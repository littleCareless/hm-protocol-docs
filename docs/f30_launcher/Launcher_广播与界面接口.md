> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# HumaxLauncher 广播与界面接口（127 条）

> 来源：`HumaxLauncher.apk` dex 内 `com.humaxdigital*` 字符串池，127 条 action。
> 价值：这是**媒体源切换与界面联动的实际使用方**——`f29` 里那 46 条广播，谁在发、谁在收，看这里。

## 一、分组统计

| 组 | 条数 | 说明 |
|---|---|---|
| A 其它（含 bluelink/driving/btaudio 等） | 68 | 见 CSV 明细 |
| **B 媒体** | 19 | 源切换、NowPlaying、AV 状态 |
| C 语音 | 3 | VR 显示/关闭 |
| D 小组件 | 8 | Clock/Calendar/USB Media 更新 |
| E 电动/车辆 | 2 | EV 主页、驾驶信息 |
| F 用户/授权 | 4 | 用户档案、百度授权 |
| G 蓝牙/电话 | 8 | BT 音频、通话、SOS |
| H 界面 | 5 | 分屏、菜单、侧边栏 |
| I 导航 | 7 | 百度/地图/天气 |
| J 系统/诊断 | 3 | 升级、电源、工程模式 |

## 二、媒体域重点（19 条）

| Action | 作用 |
|---|---|
| `ACTION_UPDATE_MENU_ITEMS` | 菜单项刷新（源可用性变化） |
| `ACTION_UPDATE_BLUETOOTH_A2DP_SINK` | 蓝牙 A2DP 状态变更 |
| `...btaudio` | 切蓝牙音频 |
| `...radio` / `...usbmusic` / `...qqmusic` / `...ximalaya` / `...tingban` | 各源拉起 |
| `...DN8C.ACTION_NOW_PLAYING_CHANGED` | 曲目变更（小组件/分屏刷新） |

## 三、与 `f29` 的关系

> 公开版省略原文的代码或命令示例。

⇒ **Launcher 是消费端**，不是协议源；要改"切源后 UI 不刷新"的问题，改这里。

## 四、可离线继续挖的点

| 项 | 说明 |
|---|---|
| 127 条 action 的**发送/接收方向** | 目前只知道字符串存在，未区分是 send 还是 register |
| 小组件更新链路（Clock/Calendar/USB Media） | 8 条 action 的触发时机 |
| bluelink 通话/SOS（4 条） | 与 TMS 域的关系（见 `f17_system`） |

## 五、完整清单

见 `Launcher_actions.csv`（分组 + Action 两列，127 行）。

## 六、方向拆分结果（本轮补充）

对 93 个可解析的常量定义做了用法分类（按 `addAction`/`IntentFilter` → 监听，`new Intent`/`setAction` → 发送）：

| 方向 | 条数 |
|---|---|
| 仅发送 | 10 |
| 仅监听 | 6 |
| **双向（既发又收）** | 8 |
| 引用（经变量传递，未在本行直接收发） | 69 |

**结论**：Launcher 主要扮演**监听方**（刷新 UI），少数 action 由它主动发出（如 `ACTION_OPEN_DROPLIST`、`ACTION_HOME_READY`）。
完整方向列已写入 `Launcher_actions.csv`（93 行，含方向列）。

> 局限：另有 34 条字符串来自资源/第三方库，未形成 Java 常量，未纳入方向统计。
