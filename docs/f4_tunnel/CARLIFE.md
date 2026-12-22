> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F4 · CarLife 侧与隧道模式

## 结论
**零实现**：CarLife 既不产出隧道信息，也不写隧道属性，更不驱动控制器。

## 依据
1. `grep "NAVI_TUNNEL"` 在 `HumaxCarlife` 全 APK → 0 命中（连常量引用都没有）；
2. 导航回调 `onNavNextTurnInfo` 只打日志（见 `f3_media/CARLIFE.md`），即使 CarLife 协议里有隧道字段也不会被使用；
3. `AutoTunnelController` 位于 `BaiduAdapterService`，CarLife 无法调用（跨进程且无公开接口）。

## 影响
用 CarLife 导航进出隧道时，**不会**自动关窗或切内循环。

## 若要支持
需要在 `HumaxCarlife` 侧：
1. 从 CarLife SDK 取隧道/剩余距离（若协议支持）；
2. 通过 `CarExClient` 写 `VENDOR_CANTX_WINDOW_OPEN` / `SUNROOF_GLASS_OPEN` / `HVAC_RECIRC`，
   或把信号通过广播交给已接线的 `AutoTunnelController`（需先让控制器被实例化）。
