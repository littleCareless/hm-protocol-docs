> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 全景（SVM）触发后自家 APK 黑屏 / 崩溃 —— 原因与修法

> 结论：**这不是你 app 的"偶发 bug"，而是这台车机的全景实现方式导致的必然 lifecycle 冲击。**
> 固件侧已确认：全景 = `CameraSvmActivity`（系统应用，全屏 Activity），你的 app 会走
> `onPause → onStop →（可能被 LMK 杀）→ 回来重建`，黑屏是渲染管线没重建，崩溃是恢复路径里的空引用。

---

## 一、固件侧到底发生了什么（`已确认`）

| 项 | 值 |
|---|---|
| 全景应用 | `com.humaxdigital.automotive.camera`（**system uid，priv-app**） |
| 全景 Activity | **`.view.CameraSvmActivity`** |
| 同类 | `.view.CameraAhdActivity`（AHD 摄像头）、`.view.CameraCalActivity`（标定） |
| 启动者 | 同应用 `.Service.EventService`（CAN/按键事件驱动） |
| 启动 flags | `0x20000000` NEW_TASK ＋ `0x00010000` NO_ANIMATION ＋ `0x04000000` **CLEAR_TASK** ＋ `0x00020000` MULTIPLE_TASK |
| 启动时写的状态 | `Settings.Global` **`android.extension.car.CAMERA_IS_STARTED = 1`** |
| 退出时写回 | `CAMERA_IS_STARTED = 0`（倒车另有 `CAMERA_IS_REARCAMON`） |
| 全景视图模式 | `CAM_SVM_VIEWMODE`、`CAM_SVM_DISP_*`（2D/3D/左右视等） |
| 渲染方式 | 内部用 `DisplayManager.createVirtualDisplay`（推导：摄像头数据经虚拟显示合成） |
| 期间按键 | `KeyBlockProcess` 拦截（仅 INFO 165 放行） |

### 关键：SVM 是"普通全屏 Activity"，不是悬浮层

⇒ 你的 app 会被**正常地** stop 掉，Surface 被销毁，不是被"盖一层"。
（`CLEAR_TASK` 只作用于 SVM 自己新建的 task，不会清你的任务栈，你的 app 还在 recents 里。）

---

## 二、你的 app 经历的完整状态序列

> 公开版省略原文的代码或命令示例。

---

## 三、黑屏 + 崩溃的三种真实原因（附判定方法）

### 原因 A：进程被 LMK 杀了，回来自动重建成"空壳"（最常见）

> 公开版省略原文的代码或命令示例。

**特征**：回来时 logcat 出现 `Start proc ... for activity`（新进程）。
**为什么黑**：`onCreate` 里如果依赖静态单例 / 上次的状态，会拿到 null → 界面空白。
**为什么崩**：之后某个回调里 NPE。

### 原因 B：Surface 销毁后没有正确重建（SurfaceView / GLSurfaceView / TextureView）

> 公开版省略原文的代码或命令示例。

**特征**：`surfaceDestroyed` 之后**没有**对应的 `surfaceCreated`，或 EGL 报 `EGL_BAD_SURFACE` / `context lost`。
**为什么黑**：Surface 已失效，还在往旧 surface 画 → 什么都不显示。
**为什么崩**：往已销毁的 surface 提交 buffer → `IllegalStateException`。

### 原因 C：硬件资源被全景抢走（Camera / MediaCodec / 硬解）

> 公开版省略原文的代码或命令示例。

**特征**：回来时出现 `CAMERA_ERROR`、`Failed to initialize camera`、`OMX_ErrorInsufficientResources`。
**为什么黑**：解码器/摄像头申请失败，没有画面。
**为什么崩**：初始化失败后没判空就继续用。

> 如果你的 app 只是**显示类**（导航/音乐/视频封面），大概率是 A 或 B；
> 如果涉及**视频播放或摄像头**，很可能是 C。

---

## 四、官方集成点：这两个广播必须接（`已确认`）

固件里存在专门的全景生命周期广播：

| 广播 action | 语义 | 谁在用 |
|---|---|---|
| **`com.humaxdigital.automotive.camera.ACTION_CAM_STARTED`** | 全景/摄像头**开始** | CarMainService、HmxSystemUI、HumaxBluelink |
| **`com.humaxdigital.automotive.camera.ACTION_CAM_STOPED`** | 全景/摄像头**结束** | CarMainService、CarMediaAppHumax、HmxSystemUI |
| `...ACTION_CAM_START_REQUEST` | 请求启动 | BaiduAdapterService、HumaxLauncher |
| `...ACTION_CAM_STOP_REQUEST` | 请求结束 | BaiduAdapterService |

> 注意拼写就是 **`STOPED`**（少一个 P），别写成 `STOPPED`。

**官方做法就是：收到 STARTED 主动释放资源，收到 STOPED 主动重建。**
你的 app 抄这个模式即可，比被动等 `onStop` 稳得多。

### 注册代码

> 公开版省略原文的代码或命令示例。

---

## 五、修法（按原因对症）

### 通用：渲染管线必须"可销毁 / 可重建"

> 公开版省略原文的代码或命令示例。

**要点**：`Surface` 只在 `surfaceCreated` 之后才有效，**任何持有 `Surface` 的字段在 `surfaceDestroyed` 时必须置空**。

### 针对原因 A（进程被杀）

> 公开版省略原文的代码或命令示例。

### 针对原因 B（Surface 未重建）

> 公开版省略原文的代码或命令示例。

如果自己管 EGL：`surfaceDestroyed` 里 `eglMakeCurrent(EGL_NO_SURFACE)` + `eglDestroySurface`，
`surfaceCreated` 里 `eglCreateWindowSurface` + `eglMakeCurrent`。**Context 可以保留，Surface 必须重建。**

### 针对原因 C（硬件资源抢不到）

> 公开版省略原文的代码或命令示例。

**关键**：SVM 释放摄像头/解码器需要时间（几百 ms），你回来就申请必然失败。
**建议在收到 `ACTION_CAM_STOPED` 之后再延迟 300~500ms 重建。**

### 兜底：Activity 重进时强制重建

> 公开版省略原文的代码或命令示例。

---

## 六、三条自检清单（改完逐条过）

| # | 检查 | 通过标准 |
|---|---|---|
| 1 | 全景期间进程是否活着 | `logcat` 无 `Start proc ... for activity <你的包>` |
| 2 | 回来是否重建了渲染 | `logcat` 有 `surfaceCreated` 且无 `EGL_BAD_SURFACE` |
| 3 | 硬件资源是否抢到 | 无 `CAMERA_ERROR` / `OMX_ErrorInsufficientResources` |

---

## 七、顺带说明：为什么"系统自带 app 不出这个问题"

`HmxSystemUI`、`CarMediaAppHumax` 这些系统应用都**注册了 `ACTION_CAM_STARTED/STOPED`**
并在这两个回调里做资源释放/重建（这也是我们能从它们 dex 里找到这两个 action 的原因）。

你的 app 没有接这个广播，就只能被动等 `onStop`，于是踩坑。

---

## 八、证据索引

| 项 | 位置 |
|---|---|
| 全景 Activity | `HumaxCamera.apk` → `com/humaxdigital/automotive/camera/view/CameraSvmActivity.java` |
| 启动 flags | 同应用 `Service/EventService.java:1005` 附近（`addFlags(536870912/65536/67108864/131072)`） |
| 状态写入 | `CameraSvmActivity.java:1149-1166`（`CAMERA_IS_STARTED` / `CAMERA_IS_REARCAMON`） |
| 视图模式 | 同文件 `:959-1010, 1220, 1356`（`CAM_SVM_VIEWMODE`） |
| 虚拟显示 | 同 APK dex 中 `DisplayManager.createVirtualDisplay` |
| 广播 action | 全镜像 dex 扫描：`ACTION_CAM_STARTED` / `ACTION_CAM_STOPED` / `ACTION_CAM_START_REQUEST` / `ACTION_CAM_STOP_REQUEST` |
| 按键拦截 | `CarMainService` → `input/KeyBlockProcess.java:607` 附近（`cameraOn`/`rearCamOn`） |
