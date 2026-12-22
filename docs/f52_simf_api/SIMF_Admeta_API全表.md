> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# SIMF / Admeta API 全表（能解的全解了）

> 按"能解什么解什么"执行的结果：**4312 个导出符号 → 562 个内部方法 + 1578 个 API 常量 + 125 个 JNI + 105 个 Java 方法**。
> 全部导出为 CSV，可直接查。

## 一、总量

| 资产 | 数量 | 文件 |
|---|---|---|
| 导出符号（6 库） | **4312** | `simf_symbols.csv` |
| `ADMETA_*` 常量 | **1578** | 见下四张表 |
| 内部 C++ 方法（demangle） | **562** | `simf_internal_api.csv` |
| JNI 入口 | **125** | `admata_jni.csv` |
| Java 绑定层方法 | **105**（18 类） | `admeta_java_api.csv` |

## 二、API 常量四张表

| 表 | 条数 | 含义 | 文件 |
|---|---|---|---|
| `ADMETA_CARPLAY_*` | **57** | **CarPlay 配件侧配置键**（显示/HID/音频/OEM 图标） | `admata_carplay.csv` |
| `ADMETA_OPTION_*` | **428** | SDK 配置项 | `admata_option.csv` |
| `ADMETA_METATYPE_*` | **575** | 属性类型 ID（`METATYPE_OF_<属性名>` 一一对应） | `admata_metatype.csv` |
| `ADMETA_METANAME_*` | **518** | 元数据字段名 | `admata_metaname.csv` |

### 2.1 METANAME 的分组（518 条）

| 组 | 条数 | 内容 |
|---|---|---|
| `VFS` | **152** | 虚拟文件系统/设备抽象 |
| `EXIF` | **132** | 图像元数据 |
| **`ANDROIDAUTO`** | **88** | Android Auto 元数据 |
| `IAP` | **67** | iAP2 协议字段 |
| `IMAGE` / `ALBUM` / `NOWPLAYING` / `REPLAYGAIN` / `BD` / `THUMB` / `AUDIO` | 21 | 媒体元数据 |

> **`ANDROIDAUTO` 88 条**再次说明：SDK 支持 AA，是本机没有宿主。

### 2.2 CARPLAY 57 条（最有价值的一张）

分四类：

**显示**
> 公开版省略原文的代码或命令示例。

**HID（触摸/按键）**
> 公开版省略原文的代码或命令示例。

**音频**
> 公开版省略原文的代码或命令示例。

**身份/OEM 图标**
> 公开版省略原文的代码或命令示例。

⇒ **这 57 条等于 CarPlay 配件端的"能力声明表"**：车机要告诉手机"我有几块屏、分辨率多少、触摸描述符、支持哪些音频类型"。

## 三、内部 C++ API（562 个方法，12 个接口）

| 接口 | 方法数 | 职责 |
|---|---|---|
| `ISimfIAP` | **90** | iAP2 协议（CarPlay 底层） |
| `ISimfPlayer` | **80** | 播放器（`GetPosition`/`GetDuration`/`NextChapter`/`InitPainter`…） |
| `ISimfPlayer2` | **75** | 播放器扩展 |
| `ISimfPlaylist` | **52** | 播放列表 |
| `ISimfConfig` | **30** | 配置 |
| `ISimfMetapool` | **28** | 元数据池 |
| `ISimfUTF8` | **26** | 字符串 |
| `ISimfFile` | **26** | 文件 |
| `ISimfVFS` | **23** | 虚拟文件系统（设备） |
| `ISimfWindow` | **22** | 显示窗口 |
| `ISimfOption` | **22** | 选项 |
| `ISimfDataPort` | **19** | 数据通道 |

方法签名示例（可直接看出语义）：

> 公开版省略原文的代码或命令示例。

## 四、JNI 桥（125 个）

`libsimfplugin.so` 导出，SWIG 生成：

> 公开版省略原文的代码或命令示例。

命名规律：`_1` = 下划线转义，`_1_1SWIG_nn` = 重载序号。**可与 Java 方法一一对应**。

## 五、Java 绑定层（18 类 105 方法）

| 类 | 方法数 |
|---|---|
| `IAdmetaMetapool` | 23 |
| `AdmetaIAPPowerUpdate` | 18 |
| `IAdmetaConfig` | 8 |
| `IAdmetaVFS` | 8 |
| `AdmetaMetaAttributes` | 7 |
| `IAdmetaDataPort` | 7 |
| `IAdmetaIAP` | 7 |
| `Admeta` | 6（`CreateDataPort`/`CreateVFS`/`CreateIAP`） |

入口三件套：

> 公开版省略原文的代码或命令示例。

## 六、这份表能怎么用

| 用途 | 用什么表 |
|---|---|
| 查日志里 `ADMETA_xxx` 是什么 | 四张常量表 |
| 判断某设备是否 CarPlay 设备 | `METANAME_VFS_USB_CARPLAY_SUPPORTED`、`METATYPE_OF_*` |
| 了解 CarPlay 配件能力声明格式 | `admata_carplay.csv`（57 条） |
| 了解投屏会话生命周期 | `simf_internal_api.csv` 里的 `ISimfVFS`/`ISimfDataPort` |
| 给对端描述"平台侧缺什么" | `ADMETA_CARPLAY_AUDIO_*` vs `f24` 的 LAS 缺失 |

## 七、仍然解不出的（如实标注）

| 项 | 原因 |
|---|---|
| 常量**取值** | 导出符号只有名字，值是编译期常量（在 `.rodata` 或内联），未逐个提取 |
| 方法**实现** | stripped，只有边界无内部符号 |
| `ISimfIAP` 90 个方法的**参数枚举** | 部分类型定义在未导出符号里 |
| Apple 认证流程 | 不在该层 |

> 注：常量取值可以进一步从 `.rodata` 段对齐提取，但那是"猜值"，可靠性低于直接读头文件——**不建议作为交付结论**。

## 八、文件清单

> 公开版省略原文的代码或命令示例。
