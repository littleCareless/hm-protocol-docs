> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F1 · CarPlay 侧的日夜模式

## 1. 结论
**无接口。** SIMF（本固件唯一的 CarPlay/iAP2 栈）没有提供任何"日夜/显示模式"相关元数据或消息，车机无法把光照结果告诉 CarPlay。

## 2. 依据
> 公开版省略原文的代码或命令示例。
iAP2 消息表（`libsimfapple.so` 中 `kIAP2Msg*`，共 38 条）中也**没有**任何显示/night 类消息，仅含：
`RouteGuidance*`、`DeviceHIDReport`、`NowPlayingUpdate`、`CallStateUpdate`、`VehicleStatusUpdates`、`VoiceOver*` 等。

## 3. 那 CarPlay 的夜间怎么变？
由 **iPhone 侧**决定（iOS 自动深色 / 手动外观）。车机若想影响，只能：
- 在第三方 CarPlay 模块上找它自己的夜间开关（常见做法：它自己读 CAN 光照或按时间）；
- 若模块暴露了广播/intent，可由我们按 557862913 的结果去触发（**需按实际模块确认，本固件内无实现**）。

## 4. 相关但无用的事实
- `VENDOR_CANRX_NIGHT_MODE` 在 CarPlay 相关代码里零引用；
- `VENDOR_SYSTEM_LCD_BRIGHTNESS_*`（背光）只调 LCD，与 CarPlay 渲染无关。
