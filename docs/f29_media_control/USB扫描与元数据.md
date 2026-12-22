> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# USB 扫描规则与元数据字段（UsbMedia）

> 来源：`com.humaxdigital.usbmedia`（MyMusic / UsbMusic 共用实现）。
> 刷新了此前"未解"的两项：**支持格式清单**、**扫描深度/上限**、**元数据字段**。

## 一、支持的音频格式（9 种）

> 公开版省略原文的代码或命令示例。

## 二、支持的视频格式（10 种）

> 公开版省略原文的代码或命令示例。

> 另有 `.mxmf`、`.imy`、`.mid`（铃声类）出现在字符串池，属系统音资源而非媒体库。

## 三、扫描规则（关键阈值）

| 项 | 值 | 常量 |
|---|---|---|
| **目录最大深度** | **15 层** | `MusicState.FOLDER_MAX_DEPTH = 15` |
| 最近播放列表上限 | 100 | `MAX_RECENT_MEDIA_LIST = 100` |
| 数据库数量上限 | 5 | `MAX_DB_NUMBER = 5` |
| 文件/文件夹名字符上限 | 100 | `FILE_FOLDER_STRING_MAX_LENGTH = 100` |
| 封面图读取上限 | 1 MiB | `MAX_READ_LIMIT_PER_IMG = 1048576` |

深度超限行为（`createFolderList`）：
> 公开版省略原文的代码或命令示例。
⇒ **第 15 层之后的文件不会被收录**，且不报错、只打 verbose 日志。

## 四、元数据字段（`MediaData`）

| 字段 | 类型 | 说明 |
|---|---|---|
| `mId` | long | MediaStore 行 ID |
| `mTitle` | String | 标题 |
| `mTitleForCompare` | String | 用于排序/去重的归一化标题 |
| `mDisplayName` | String | 显示名（含扩展名） |
| `mArtist` / `mArtistId` | String / long | 艺人 |
| `mAlbum` / `mAlbumId` | String / long | 专辑 |
| `mDuration` | long | 时长（ms） |
| `mFilePath` | String | 绝对路径 |
| `mLastModified` | long | 修改时间 |
| `mThumbnail` | byte[] | 封面（内嵌/生成的位图字节） |
| `mAlbumArtWidth` / `mAlbumArtHeight` | int | 封面尺寸 |
| `mSupportedFormat` | boolean | 是否在白名单内 |

## 五、扫描流程（推断 + 证据）

> 公开版省略原文的代码或命令示例。

## 六、对"统一媒体控制"的意义

1. **白名单是硬限制**：`.ape`、`.dsd`、`.opus` 等不在列表 → 插上也不会出现在库里；
2. **15 层深度**：深层目录（如 `Music/艺人/专辑/CD1/CD2/disc/...`）容易超限，建议扁平化；
3. **元数据靠 MediaStore**：扫描依赖系统媒体库，若 MediaStore 未索引（如 exFAT 大容量盘首次挂载），会出现"文件在但库里没有"。

## 七、方法表

`MediaService` 共 **190 个 public 方法**，已导出为 `MediaService_方法表.csv`（方法 / 返回 / 参数），
含播放控制、列表构建、状态查询、监听器注册四类。

## 八、仍未解

| 项 | 原因 |
|---|---|
| MediaStore 扫描触发时机（挂载即扫 vs 空闲扫） | 需实车观察首次插盘耗时 |
| 大容量盘（>32 GB、exFAT）索引完整性 | 需实车 |
| 排序规则（按标题/路径/时间） | 代码里有多套比较器，未确认默认值 |
