> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F1 · 光照传感器切换白天/黑夜 —— 三端对照

## 结论一句话
**车机自家的日夜判定完整可用，但三端（CarPlay / 百度 / CarLife）都没有真正消费它**：百度有完整代码但回调无人订阅；CarLife 收到传感器只打日志；CarPlay 在 SIMF 栈里根本没有日夜接口。

## 三点对照表

| 环节 | CarPlay | 百度地图 | CarLife |
|---|---|---|---|
| 是否读取车机日夜 | ❌ 无接口 | ✅ 有两套（`AutoLight` + `DISPLAY_MODE_TYPE`） | ⚠️ 收到 sensor 事件但只 log |
| 是否有日夜协议/字段 | ❌ SIMF 全库无 `night/dark/display` 元数据 | ⚠️ 内部偏好 `day_night_mode`（`h(boolean)`），无车机驱动调用 | ❌ 协议无 day/night 字段 |
| 实际是否跟随 | ❌ 由 iPhone 决定 | ❌ 由用户/手机决定 | ❌ 由手机决定 |
| 能否被我们接管 | 需第三方模块自身开关 | 可改 `Mapauto` 或在其进程内调 `h(boolean)` | 需改 `HumaxCarlife` 主题 |

## 车机侧数据源（三端共同的上游）

| 项 | 标识 | 说明 |
|---|---|---|
| 夜间传感器 | `VENDOR_CANRX_NIGHT_MODE` = **557862913**（`0x21405001`） | `CarSensorEventEx.NightModeData.isNightMode` |
| 自动灯光 | `VENDOR_CANRX_AUTO_LIGHT_MODE` = **557858819** | `0 DEFAULT / 1 DEACTIVATED / 2 ACTIVATE / 3 INVALID`，`==2` 视为暗 |
| 用户偏好 | `Settings.System["android.extension.car.DISPLAY_MODE_TYPE"]` | `0 自动 / 1 白天 / 2 夜间` |

判定（两处实现等价）：
> 公开版省略原文的代码或命令示例。

## 依据索引
- `CARPLAY.md` §1–2（SIMF 无接口、iAP2 消息表无显示类消息）
- `BAIDU.md` §1–3（`VideoSetupManager` / `AutoLight` / `VideoSetupListener` 空转）
- `CARLIFE.md` §1（`CarDataListener:221-226` 只 log）
- `protocol.csv`（ID/键值全表）
