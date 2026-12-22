> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F2 · 百度侧的方控行为（KeyReceiver）

## 1. 接收方式
`BaiduAdapterService/com/humaxdigital/automotive/baiduadapterservice/KeyReceiver.java`
- 监听 `android.intent.action.GLOBAL_BUTTON`，取 `android.intent.extra.KEY_EVENT`
- **若 `VRStatusManager.getCarlifeShown()` 为真则直接 return**（投影时让路）

## 2. 语音键（231）行为
> 公开版省略原文的代码或命令示例。
前置拦截（任一命中即 OSD 提示/拒绝）：电源态、倒车影像、用户切换、协议弹窗、蓝链接未激活、DuerOS 授权、降级/工厂模式、防盗模式。
⇒ **短按和长按都归 DuerOS**，没有留给投影应用的空档。

## 3. 其它键行为（`KeyReceiver` 第二段）
`5/6/164/166/167/274/275` + `110`：**仅用于"取消/关闭 VR 对话框"**
> 公开版省略原文的代码或命令示例。
注意：百度并不用 274/275 切歌 —— 切歌由媒体 App 自己收广播处理。

## 4. 对 Siri 方案的影响
- 语音键 231：百度会先消费（且它先于我们的接收器？取决于 `priority`）；
- 想独占长按：在 `global_keys.xml` 里把 `priority` 调高，或 `skipDefaultAction="true"`；
- 代价：百度 VR 的"短按唤起"会一并被拦（可自行在短按里转发 `VOICE_SEARCH_HANDS_FREE` 还原）。
