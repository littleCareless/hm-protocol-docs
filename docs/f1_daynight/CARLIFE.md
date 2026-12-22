> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F1 · CarLife 侧的日夜模式

## 1. 结论
**收到不处理。** CarLife 注册了夜间传感器监听，回调里只有一行日志，既不上报手机也不切自己主题。

## 2. 依据（`com.humaxdigital.carlife.vehicledata.CarDataListener`）

> 公开版省略原文的代码或命令示例。
协议侧：`CarLifeTypes` / 协议字段里**没有** day/night 字段（grep `DAY|NIGHT` 无业务命中）。
⇒ CarLife 的深色/浅色由**手机端 CarLife App** 决定。

## 3. 若要打通
- 在 `CarDataListener` 的夜间分支里调用 CarLife 的 UI 主题接口（或其协议扩展字段，需要 CarLife SDK 支持）；
- 或退一步：只用它来控制**车机侧浮层/OSD**的配色（`CarLifeNotification` / `CarLifeActivity` 主题）。

## 4. 附带发现
同一回调里 `287310853`（低油量）也是只打日志 —— 说明该 APK 的 sensor 订阅基本是"登记了但不消费"。
