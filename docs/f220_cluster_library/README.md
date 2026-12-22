# f220 仪表推送库与 MICOM 通信边界

> T3113C / DL3N 230717 自有车机离线研究。刷机、签名及车端显示未在公开环境验证，操作风险由使用者承担。本轮没有刷写、连接车辆或发送总线消息。

## CONFIRMED　发送端

两份 230717 安装包的独立 MICOM 文件均为 HIUF，6,628,168 字节，SHA-256 为 ea3b59d047b214ad4d5e451c1cc7f4359a4b7acccc1e6ad0c00d242db26eb267。两份属于同一样本。包头不能证明当前安装的 MCU 版本。以下位置为原厂 Android 通信库文件偏移，VHAL 另标。未取得 MICOM 内部执行路径或独立仪表程序。

1. [f219 信号表](../f219_cluster_transport/dl3c-signals.csv) 的 39 行已复现。PAL_CAN_GetType 在 0x227a0 读取共享状态，运行车型仍需日志确认。DI_SYSTEM_RequestMicomVersion 在 0x146f0–0x1473e 走模块 8。目的地数据走模块 3。查询入口不能替代版本响应。
2. 目的地应用载荷为 F4、索引和 UTF-16BE。VHAL 0x4472e0 之后，长度 0 不转发，声明 4 字节而总长 11 或 13 均拒绝，4/12、256/264、495/503 均到达下一调用。PAL 0x22c48 拒绝 495，允许 1–494。两应用保留最多 127 个 UTF-16 码元，避免截断代理对。
3. DI_CAN_SendTpData 在 0x12832 写大端 ID 和 16 位长度。0x1286a 经 PLT 调用 DI_IPCC_Write，后者在 0x109d8 写三个描述字节和大端 32 位长度，0x10a1c 调用 HLIB_SOCKET_Write。以下是离线分段复现，分配与复制使用本地缓冲，未调用 socket。

|应用载荷|DI 头|IPC 头|含两层头的长度|
|---|---|---|---|
|F4 00 00 00|0000049b0004|0004030000000a|17|
|主标题加 127 个汉字|0000049b0100|00040300000106|269|

4. 0x1286e–0x12888 正常释放后返回 0，未传递 socket 写入结果。0x22e96–0x22ea4 仅在 DI 返回 0 时置等待标记，模拟返回 1 和 -1 不置位。0x22bd0–0x22be2 等待时暂缓取下一项。待发同 ID 替换、发送完成和屏幕显示是三个不同事件。未证明 SendDone 等于仪表渲染确认，也未从这里得到箭头超时时间。

## DERIVED　两款应用的处理

- 奥风从 NaviHook 到 CluBridge，再到 ClusterAccess。结束即清，只有报告失败的字段会在 3 秒后重试一次。新引导取消旧任务。见 aufn-carplay 的 modwork/clu/com/juyou/app/clu 和 driveplay/tests/Replay.java。
- KiaPlay 从 KiaClusterBridge 到 KiaClusterPush、KiaClusterOutput 和差分写入器。成功写过主标题才清主标题。辅助字段按使用记录清，失败字段最多补试三个 tick，新引导取消。见 kiaplay 的 shared/src/{main,test}/java/com/shilapi/xcertplay/hud。未确认的 iAP2 目的地字段保持空缺。
- 导航结束后用无效距离与归零时分处理估算，真实到达 0 米保留。成功仅指调用层报告成功。减少延迟误清不能保证多应用互斥。两款应用没有共享锁。

## 复现

在本目录使用 Python 3，依赖 unicorn 和 capstone，自备对应原厂样本。脚本检查样本哈希或表项，输出文件须不存在。距离探针需要含原厂 DistanceInfo 的隔离 Android 类路径，[结果](distance.txt)各列为输入米、单位、整数、小数。

```sh
python3 verify_sender.py --vhal "$VHAL" --lib "$LIBAUTOMOTIVE" --output reproduced.csv
cmp reproduced.csv ../f219_cluster_transport/dl3c-signals.csv
python3 verify_turns.py "$VHAL" "$BOOT_DIS"
```

[发送端回放](verify_sender.py) · [环岛枚举检查](verify_turns.py) · [距离探针](DistanceProbe.java) · [发送端结果](sender.txt) · [f218](../f218_cluster_vhal/README.md)

## UNKNOWN　驻车验证记录

在安全停车、无驾驶操作时使用正常导航或已有演示功能。每次只改一项。记录应用版本、匿名来源、最后更新、结束、重试和屏幕变化的相对时间。无输入或无日志时记为未测，避免保存地址和车辆标识。

|场景|区分条件与记录|
|---|---|
|ETA|分别到达、取消、拔线。比较真实 0 米、缺少下一次 ETA 和结束清理后的空白、残留或 00:00。|
|标题|先确认应用确实发送名称，再比较短中文、长中文、英文、代理对及空标题。分别记录截断、滚动和残留。|
|箭头|区分正常结束与没有结束事件的静默。记录 3、10、30、60 秒，仍显示只给时间下界。|
|仲裁|先单应用，再 A→B 和 B→A。分别在 3 秒内和之后切换，观察旧路线退出是否误清新路线。|
|辅助信息|有对应输入再逐项看限速、电子眼、隧道。车道位置字段不能证明可画车道，第二转向未确认。|
|环岛|96–107、192–205 为已核对的枚举范围。记录来源实际给出的方向和图标，百度映射子集不能代表完整显示能力。|

## 原厂基准回归 · 奥风 v32.7 / KiaPlay HUD r5

CONFIRMED　以百度 Mapauto 调用的 NavigationCluster 为导航基准。boot.dis 51063–51364 的有效主目的地分支先写 0x21406839、33、32、31、34、35、38、37（后七项仅列低字节），再发 type 12 标题。两应用在同次更新同时有估算与名称时遵循这一顺序，保留各自的缺字段处理。CarLife [回调和服务端核查](../20_carlife/CARLIFE_仪表推送核查.md) 仅支持音源模式结论，不借用 1264 发导航。

CONFIRMED　updateAssistInfo 使用 DistanceInfo 计算警示距离。KiaPlay 现在把 1950 米编码为 2.0 公里。限速子组按信息类型、单位、类型、限速值写入，警告子组按弯道、非测速、超速写入。各子组返回实际调用结果。该变更没有新增手机端数据源，也不假定所有辅助信号同时到达。
