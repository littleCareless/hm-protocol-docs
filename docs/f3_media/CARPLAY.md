> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F3 · CarPlay 的音乐信息

## 结论
**无宿主 + 无实现 + 通道被关**，三重落空。

## 1. 无宿主
`CarPlay.apk` / `AndroidAuto.apk` 均为 37 KB 壳（空壳包（代码段 156 B）=156 B、`无代码定义），不存在 CarPlay 渲染/媒体上报代码。

## 2. 设计通道
`VendorCanTpId.ID_TX_CLU_CARPLAY = 1266`，`sendTPTitle` 的 `case 3` 映射到它 —— 但同函数在 `type != 12` 时提前 return，**1266 永不发出**。

## 3. NowPlaying 在 iAP2 里有，但没接
`libsimfapple.so` 存在 `kIAP2MsgNowPlayingUpdate` / `kIAP2MsgMediaLibraryUpdate` 等消息名 —— 说明 SDK **能收 iPhone 的正在播放信息**，
但本固件没有任何 Java 代码订阅并使用它（`SimfIAP` 的 RouteGuidance/NowPlaying 回调均为 log-only stub）。

## 4. 若要打通
1. 让 CarPlay 宿主把 NowPlaying（title/artist/album/时长）取到；
2. 摘掉 `sendTPTitle` 的守卫，用 `type=3` 发到 CAN TP 1266；
3. 或改用 `now playing` 类属性（需自建，本固件无）。
