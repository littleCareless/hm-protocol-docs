> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# USB 媒体服务接口（MediaService）

> 类：`com.humaxdigital.usbmedia.MediaService`（MyMusic 与 UsbMusic 共用同一实现）
> 提供方式：**`LocalBinder`（同进程 Binder）**，不是 AIDL，也不是 MediaBrowserService。

## 一、为什么不是标准媒体接口

| 猜测 | 实测 |
|---|---|
| `MediaBrowserService` | ❌ 未继承 |
| `MediaSession` | ❌ 包内无自建会话（仅 androidx 依赖） |
| AIDL | ❌ `onBind` 返回 `LocalBinder` |

⇒ 外部控制**只能走广播**（见 `媒体广播全表.md`）或同进程调用。

## 二、播放控制 API（节选）

| 方法 | 说明 |
|---|---|
| `playMediaPlayer()` / `pauseMediaPlayer()` / `stopMediaPlayer()` | 基础三键 |
| `playCurrentMediaItem()` | 播放当前项 |
| `playSongWithAlbum(...)` / `playSongWithArtist(...)` / `playSongWithSongs(...)` | 按专辑/艺人/歌曲集播放 |
| `playSongInFolder(...)` | 按文件夹播放 |
| `hideFilesAndPlayNextMedia()` | 隐藏并播下一个 |
| `stopScheduleSeekbarUpdate()` | 停止进度条刷新 |

状态查询：`isPlayingMusic()`、`isPausedMusic()`、`isMuteState()`、`getAvMode()`、`isAvOn()`、`isErrorOrBufferingStatus()`、`isStateBetweenMountedAndFirstPlay()` 等。

## 三、关键 Settings 键（跨应用共享状态）

| 键 | 含义 |
|---|---|
| `android.extension.car.LAST_MEDIA_MODE` | 最后媒体源 |
| `android.extension.car.USB_MUSIC_STATE` | U 盘音乐状态 |
| `android.extension.car.ADVANCED_SPLIT_SCREEN_NOWPLAYING` | 分屏 NowPlaying 组件 |
| `android.extension.car.VOLUME_SETTING_STATUS` | 音量设置页是否打开 |
| `android.extension.car.CAMERA_IS_REARCAMON` | 倒车影像是否激活 |
| `android.extension.car.SPLIT_SCREEN_ENABLED` / `SPLIT_SCREEN_BUTTON` | 分屏开关 |

## 四、对外广播（MediaService 自己会发/收）

`com.humaxdigital.dn8c.ACTION_NOW_PLAYING_CHANGED`（当前曲目变更）、
`com.humaxdigital.automotive.baiduadapterservice.USBMUSICRUN`（供百度语音调用播放）等。

## 五、双要素：为什么"统一媒体控制"要分两套

| 层 | 机制 | 谁用 |
|---|---|---|
| 源切换 | 广播 `ACTION_LAST_MODE_*` | MODE 键、Launcher、语音 |
| 曲目内控制 | `MediaService` 方法 / 各 App 自己的 MediaSession | App 内部、小组件 |

⇒ 想统一控制所有播放器，**必须两层都做**：广播切源 + 各 App 的播放接口。

## 六、未解项

| 项 | 说明 |
|---|---|
| `MediaService` 完整方法签名（255 个 public 声明） | 只抽了播放相关，其余（扫描/排序/播放列表）未逐条整理 |
| USB 扫描规则 | 目录深度、格式白名单、上限未查 |
| 元数据字段映射 | 封面/艺人/专辑展示字段未核 |
