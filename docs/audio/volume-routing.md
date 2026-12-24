# 凯酷 T3113C 原车旋钮、音源与音量组

适用 DL3N 230717，Android 9。本文为自有样本的离线协议记录。核查版本的 system、vendor SHA-256 前缀为 80d072f9、860768de。两份同版本样本的主音频 HAL 与策略 XML 分别相同。不同地区、编译版本、资源覆盖和运行时服务可能改变结果。未在实车验证。

**14 个配置组、10 条逻辑输出、19 个音频上下文、20 个模式值（含未知）**。其中一个编号在不同层可能有不同含义。以 CarLife 音乐为例，焦点标签对应模式 8，查组用 Usage 1，经过 Context 1 进入组 0，媒体播放目标为 bus0。调组 0 还会影响该组的其他绑定项。

- [20 个模式与查组路径 CSV](mode-routing.csv)
- [音源标签对照](../f7_audio/las_table.csv)
- [输出总线及应用用途](../f24_audio_channels/声道与总线对照.md)

## 从输入到实际增益

1. **输入**。InputHalService 订阅 HW_KEY_INPUT。CarInputService 区分自定义处理、主屏和仪表。CarMainService 中 KeyBlockProcess 识别音量加、减和静音键 24、25、164。用户切换、影音关闭和设置页会影响放行。仍需实车区分面板旋钮、方向盘以及长按连发，不能从按键值反推物理报文。
2. **焦点**。CarAudioServiceEx 的 setGainSource 从焦点请求携带的 AudioAttributes 中选取认可的标签，把对应编号写入 audio.current.source 并通知底层。无有效标签可落到 0。仅在 AudioTrack 设置用途，不能保证焦点对象有相同标签。
3. **选组**。基础 CarAudioService 的音量策略回调读取一次模式，再将调节请求交给扩展服务。扩展的 getCurrentAudioMode 优先使用 getNaviVoice 返回的 9 或 14，否则读取 audio.current.source。基础层对 selectOutputSource 的 6、7、9、14 另有分支。两层日志的模式可能不同，实际加减看扩展回调。
4. **写入**。扩展层对模式 0 不执行普通加减。有效模式通过 AUDIOMODE_TO_CONTEXT 查上下文，再按配置顺序查组。在范围内每个有效回调增减一档，flags 为 4097，含显示位。静音另有用户、强制媒体、电话相关判断。导航组 1 和语音组 6 对非正目标值归一到 1。
5. **反馈**。setGroupVolume 先派发 onGroupVolumeChanged，再写组增益。收到回调后需异步回读。HmxSystemUI 的 VolumeControlService 再查当前模式和 getVolumeForLas，显示时可能已经切源。安静模式、倒车提示、设置页、切换用户及蜂鸣都可能影响弹窗。客户端 setVolumeForLas 以 flags 0 写入，未必弹窗。
6. **记忆**。CarVolumeGroup 按组号加驾驶员编号乘 100 生成持久化键的索引。初始化时组 1、2 为 20，其余 15，分别写入偏移 0、100、200。没有按投屏协议区分的维度。不要直接写设置数据库。

## 实际组绑定

CarService 的 audioUseDynamicRouting 资源为 true。CarVolumeGroupsHelper 以 car_volume_groups.xml 的顺序从零编号。旧版 VG 常量与此配置不一致，例如常量名 VG_CARLIFE_MEDIA 的数值 5 在实际 XML 中是系统音。

|组|Context|逻辑输出 bus|HAL 参数索引|
|---:|---|---|---|
|0|1、7、15|0 媒体、6 通知|14|
|1|2|1 导航|—|
|2|5|4 通话|—|
|3|6|5 闹钟|—|
|4|9|8 蓝牙|—|
|5|8|7 系统音|—|
|6|11、3|2 语音|10|
|7|12|—|11|
|8|13|—|12|
|9|14、4|3 铃声|13|
|10|10、16|9 紧急呼叫|15|
|11|17|—|16|
|12|18|—|17|
|13|19|—|18|

**静态依据**。audiocontrol 1.0 服务的 getBusForContext 查表结果在 Context 1 至 19 范围内为编号减一。CarAudioService.setupVolumeGroups 对 11 及以上的上下文按无设备绑定处理。CarVolumeGroup 对有设备项按最小增益加步长乘档位调用音频端口增益接口，对无设备项用 getDeviceGainInfo_N 和 setCurrentGainIndex_N 参数。索引 10–18 没有对应的独立 PCM 端口。配置的 100 mB 是 1 dB，不能直接换算车内声压。

**交叉检查**。服务端的模式表和 HmxSystemUI 样本内 CarAudioManagerEx.getVolumeGroupIdforLas 通过 Usage 查组的结果在 0–19 一致。CSV 的 usage 是查组用途，播放器所用标准枚举可能不同。客户端内嵌类与运行时系统库是否完全一致仍需核对。新增模式也不能假定会落入组 0。

## 自研应用接入与验证

本版清单中 CAR_CONTROL_AUDIO_VOLUME 为 normal，CAR_CONTROL_AUDIO_SETTINGS 为 signature|privileged。前者用于查组、调组和回调。扩展入口是 CarEx 的 audio 管理器，内部使用 extended_audio。普通 Car 只能保证基础接口路径存在于样本。实际应用应记录授权结果、绑定异常、组数和回调注册状态。缺少扩展接口时不要把 Android STREAM_MUSIC 当作组 0。

CarLife 使用媒体、导航、语音三轨，分别为 Usage 1、12、16，对应模式 8、9、10。语音使用瞬时焦点。导航还按提示类型控制播报起止，部分配置配合底层压低。单纯请求瞬时焦点不等于完成原厂导航仲裁。CarPlay 仅找到六套音量默认值相关名称，未确认专属模式或组。HiCar 同样未确认。通话若由蓝牙承载，应单独验证。不要借用其他应用的标签或覆盖系统静音策略。

停车低音量测试时先采原厂基准，再分别用普通媒体、导航、语音轨对照。记录轨道用途、焦点返回值、实际路由、播放进度、模式、组、回调和延迟回读。分别核对旋钮、方向盘、原车弹窗、实际可听变化和结束后的音源恢复。按组写入须单独确认，避免与其他控制者并发。遇到切用户、来电或服务断开应停止测试。不要触发紧急呼叫。公开反馈仅提供脱敏摘要，不提交设备日志、标识、二进制或厂商代码。

## 可复核样本

|组件|SHA-256 前缀|观察点|
|---|---|---|
|CarService|f0d6ee11df15cf31|权限、资源、上下文和分组|
|CarServiceExtension|d4d68295a10b5356|焦点标签、模式优先级、加减|
|CarMainService|542cff47caeeb3b3|按键拦截条件|
|HmxSystemUI|21d0a4cc517322c3|客户端查组和显示条件|
|HumaxCarlife|ec6185fcfcdd341b|三轨及播报生命周期|
|audiocontrol 服务|799ae1d94c9f1a9c|上下文索引表|
