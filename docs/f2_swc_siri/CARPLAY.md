> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F2 · CarPlay 侧的方控与 Siri

## 1. 现状
**本固件没有 CarPlay 宿主**（`CarPlay.apk` 为 37 KB 壳，空壳包（代码段 156 B）=156 B、`无代码定义），因此 CarPlay 侧不接收任何方向盘键，也不存在"CarPlay 自己处理 Siri"的代码。

## 2. Siri 的正确触发面（iAP2 栈）
SIMF 没有 `StartVoiceRecognition` 消息，Siri 走 **HID**：

| 能力 | 符号/常量 | 位置 |
|---|---|---|
| 发 HID 报告 | `SimfApple::SimfIAP::SendHIDReport` | `libsimfapple.so` |
| 启动原生 HID | `SimfIAP::StartNativeHID` / `StopHID` | 同上 |
| 消息名 | `kIAP2MsgDeviceHIDReport`、`kIAP2MsgStartNativeHID` | 同上 |
| HID 描述符元数据 | `ADMETA_METANAME_IAP_HID_REPORT_DESCRIPTOR`、`..._COMPONENT_FUNCTION`、`..._VENDOR_ID/PRODUCT_ID` | `libsimfsdk.so` |

Siri 的按键语义 = **Consumer Page `0x0C`，usage `0xCF`（Voice Command）按下/释放**（Apple CarPlay HID 约定）。

## 3. 若你的 CarPlay 是第三方模块
它通常自己实现 HID 或自有 intent。排查顺序：
> 公开版省略原文的代码或命令示例。
找到"语音/麦克风"入口后，用 `TAKEOVER.md` 的长按回调去调它即可。

## 4. 切歌
同理：CarPlay 的 now-playing 控制（下/上一曲）一般由 HID Consumer usage `0xB5/0xB6`（ScanNextTrack/ScanPreviousTrack）或 MFi 控制通道完成；本固件内无实现。
