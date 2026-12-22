> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# F3 · 百度（百度音乐 / 地图）的音乐信息

## 结论
**能力有、调用无、通道关**。百度音乐对应的 `type=0 → CAN TP 1260` 完全没被使用；百度相关只上"音源"。

## 1. 实际发生的
- `CarTPMessageService.sendOpStateSignal(0)` → `setIntProperty(VENDOR_CANTX_HU_OPERATION_MODE, 0, 125 /*OP_STATE_BAIDU*/)`
- 即仪表只知道"当前是百度"，不知道在放什么。

## 2. 能力（未使用）
> 公开版省略原文的代码或命令示例。
但函数开头 `if (type != 12) return;` → 到不了这里。

## 3. 搜索结论
- `BaiduAdapterService` 内 `sendMessageForMediaNavi` / `sendTPTitle` 的**业务调用点：0**；
- 百度地图（Mapauto）3415 个类中无 TP/仪表写入（只有 `day_night_mode` 之类内部偏好）。

## 4. 若要打通
同 F3 README §若要打开：摘守卫 + 由播放器调 `sendTpMessageToCluster(0, title, area)`；
百度音乐若走 `Mapauto` 内播放器，需在其 `NowPlaying` 变化处插入。
