> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F4 · CarPlay 侧与隧道模式

## 结论
**完全无关**：CarPlay 侧既没有隧道信息，也没有车身控制接口。

## 依据
1. `libsimf*` 全库无隧道/车身类 API（只有 `RouteGuidance`、`VehicleStatusUpdates` 等 iAP2 消息名）；
2. 本固件无 CarPlay 宿主，连 `kIAP2MsgVehicleStatusUpdates` 都没有订阅实现；
3. 隧道属性 `VENDOR_CANTX_NAVI_TUNNEL_EXIST/DISTANCE/ROAD_CLASS` 在 CarPlay 相关代码中零引用。

## 影响
用 CarPlay 导航时（第三方模块场景），**不会**触发原厂的隧道自动关窗/内循环 —— 因为那条链只认百度 SDK 回调（且本身也未接入）。
