> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F2 · CarLife 侧的方控行为

## 1. 接收方式
`HumaxCarlife/com/humaxdigital/carlife/broadcast/HardKeyReceiver.java`
- 监听 `android.intent.action.GLOBAL_BUTTON`
- 命中后经 `TouchListenerManager.sendHardKeyCodeEvent(keyCode, keyEvent)` **把键码透传给手机**（CarLife 协议层）

## 2. 语音键（231）
> 公开版省略原文的代码或命令示例。
⇒ CarLife 把语音键当作"手机侧语音助手"的触发，交给手机决定（手机若是 CarLife+ 语音，则由其处理）。

## 3. 切歌键（274/275）
`HardKeyReceiver` 对 274/275 做同样的前置检查后 `sendHardKeyCodeEvent(...)` 透传手机；
若 `Utils.checkCarLifeIsLastMode(context)` 为真还会 `setMediaOSDEnabled(true)` 显示 OSD。

## 4. 与 Siri 的关系
CarLife 通道无法唤 Siri（它只走 CarLife 协议）。若同一台车既跑 CarLife 又跑 CarPlay，
接管长按时要注意 `CarLife` 会在投影态下抢按键 —— 建议只在 `CarPlay 投影态` 启用我们的接收器。
