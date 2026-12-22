> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F3 · CarLife 的音乐信息

## 结论
**有调用但等于没发**：CarLife 传给 TP 的是 `type=2` + **空串 `""`**，且 `sendTPTitle` 对 `type != 12` 直接 return ⇒ 一帧都不会产生。

## 1. 调用链（全 `已确认`）
> 公开版省略原文的代码或命令示例。

## 2. 手机侧的音乐信息去哪了
CarLife 会收到 `onNowPlayingInfo` 类回调吗？——本 APK 的 `ICarLifeCallbacks` 中与媒体相关的方法**未做任何上报处理**
（`onNavNextTurnInfo` 都是 log-only，媒体同理）。
⇒ CarLife 的音乐显示完全在投影画面里，**不经过仪表**。

## 3. 若要打通
1. 在 CarLife 媒体回调处取 title/artist；
2. 用 `type=2`（CAN TP 1264）发字符串，**必须先摘掉 `sendTPTitle` 的 type 守卫**；
3. 清空时 `sendClearTpSignal(2)`。
