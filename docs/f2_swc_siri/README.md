> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F2 · 方控切歌 + Siri 唤醒 —— 三端对照

## 结论一句话
**方向盘按键是"显式广播 + XML 声明"机制，我自己就能接管**：切歌键（274/275）三端都靠应用层广播拿走；语音键（231）当前被百度 DuerOS 独占，**长按在投影场景下无人认领** —— 这正是接 Siri 的口子。

## 三点对照表

| 环节 | CarPlay | 百度地图 | CarLife |
|---|---|---|---|
| 切歌键 274/275 | ❌ 无宿主，不接收 | ✅ `KeyReceiver` 收到（但只用于取消 VR） | ✅ `HardKeyReceiver` → `sendHardKeyCodeEvent(274/275)` 透传手机 |
| 语音键 231 | ❌ 无宿主 | ✅ 短按+长按都调 `CdAsrManager.clickVrButton()`（DuerOS） | ✅ `HardKeyReceiver` → `sendHardKeyCodeEvent(231)` 透传手机 |
| 长按（≥800ms） | ❌ | ✅ 被识别（`isLongPress()`），用于取消对话框 | ⚠️ 未单独处理长按 |
| Siri 触发 | 需 iAP2 HID（`SendHIDReport`，Consumer 0x0C/0xCF） | 不适用 | 不适用 |

## 按键到达路径（三端共同前提）

> 公开版省略原文的代码或命令示例。

键值：`274 下一曲 / 275 上一曲 / 231 语音 / 5 接听 / 6 挂断 / 24·25 音量 / 164 静音 / 166·167 播放暂停 / 110 模式 / 3 Home / 26 电源 / 91 快退 / 165 上一首`

## 接管方案（推荐 A，免 root）
自己写接收器 + `global_keys.xml` 声明 `KEYCODE_VOICE_ASSIST`、`detectLongPress="true"`，在长按回调里触发 Siri。详见 `TAKEOVER.md`。

## 依据索引
- `CARPLAY.md`（SIMF HID、Siri 的正确触发面）
- `BAIDU.md`（`KeyReceiver` 全文行为）
- `CARLIFE.md`（`HardKeyReceiver` 透传）
- `TAKEOVER.md`（完整实现骨架 + XML schema）
- `protocol.csv`
