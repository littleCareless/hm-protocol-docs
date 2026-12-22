> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# 百度地图 → 仪表映射：冲突项复核（f215）

本轮把百度地图这条链的两处**与固件实测冲突**的旧说法在固件里逐条查清：
**「旧报告声称写入的属性/方法，在运行中的平台类里到底存不存在」**。

## 0. 结论（CONFIRMED）

| # | 冲突点 | 裁定 |
|---|---|---|
| 1 | `f22`（仪表推送逻辑）说 Mapauto「调 9 个平台方法，其中 6 个在平台类里不存在，只 2 个存在」 | **错**：平台 `NavigationCluster` 的 30 个方法里，`NaviClusterUpdater` 调的那 7 个 **一个都不在**（`updateTBTInfo` / `updateTBTSubInfo` / `updateTBTCamDistanceInfo` / `updateTBTTrapInfoNew` / `updateSTD_NAVI_PE_00_Info` / `updateNaviWarnDist` / `updateTPFlexibleDestinationName`）。真正活的是另一条：`updateRouteInfo`(9参) / `updateTurnInfo` / `updateTunnelInfo` / `updateCompass` / `updateAssistInfo` / `updateNaviCamSettingStatus` |
| 2 | `557869058 TBT_SIDE_STREET`：属性表列 INT32，旧报告写「侧路名（字符串）」 | 类型由 id 位定：`0x21406802 & 0x00FF0000 = 0x00400000 → INT32`（编码位，非解码所得）。**写入也不行**：`CarClusterManager` 的 Tx 可写集 36 个里**没有它** → `checkIfWritable` false → `is not writable property!` 直接 return |
| 3 | `557869061 TBT_COMBINED_SIDE_STREET` 同 | 同上：不在 Tx 可写集，不可写；也不在平台类 30 个写属性里 |
| 4 | `557869088 TBT_BAR_GRAPH` | 同样不在 Tx 可写集，从未被写 |
| 5 | 「`updateRouteInfo` 写 8 个 ESTIMATE 属性 + 目的地名」 | **对**（`updateRouteInfo` 9 参确实写 8 个 `0x21406831–39`。只有 `wptIdx == 0` 且名称与缓存不同时才调用 `sendTpMessageToCluster(12, name, wptIdx)`。方法内偏移 `0195` 跳过非零索引，`01a3` 跳过同名，`01d2` 执行发送。索引范围 0..7 不代表该方法会给所有途经点发标题） |
| 6 | ETA 的 `ESTIMATE_TYPE` = 途经点索引 | 对：`0x21406839 = wptIdx`（`MAX_WPT_NUMBER=8`）|

## 1. 平台类 30 方法全表（boot.vdex）

- `system/framework/boot.vdex`（403,744 B）的 `Class descriptor: Lcom/hkmc/cluster/NavigationCluster;` **30 个方法**
  （22 direct + 8 virtual）：
  `sendClusterADASParser`, `updateAssistInfo`, `updateCompass`, `updateNaviCamSettingStatus`,
  `updateRouteInfo`（9 参 + 7 参重载）, `updateTunnelInfo`, `updateTurnInfo` …
- **`updateTBTInfo` 等 7 个方法在 boot.vdex 的 30 项里 0 命中**（`strings` 也 0 命中；
  全部 `boot*.vdex` 均无；`boot-android.extension.car.vdex` 也无）。

## 2. Mapauto 实际调的（反编译全量）

Mapauto（`Mapauto.apk`，sha256 `9703007ff6c34714bb9cbea9189f5972ed10accd478b011ce4be30aa0690e705`）：

```
com.hkmc.cluster.NavigationCluster -> 调用点：
  <init>(Context)
  updateAssistInfo(IIIZI)V
  updateCompass(FF)V
  updateNaviCamSettingStatus(B)V
  updateRouteInfo(IIIIIIZZLjava/lang/String;)V   ← ETA，9 参
  updateRouteInfo(IIIIZZLjava/lang/String;)V     ← 清空，7 参
  updateTunnelInfo(ZI)V      ×2
  updateTurnInfo(III)V
```

⇒ Mapauto 的**活**链走的正是这 5 个存在的平台方法；`NaviClusterUpdater` 那 7 个「待调用」的
invoke 会因为 `NoSuchMethodError` 被 `catch (Exception)` 吞掉。

## 3. 557869058 / 557869061 侧路名冲突的三层证据

1. **类型位**：`557869058 = 0x21406802`，`(v & 0x00FF0000) = 0x00400000 → VehiclePropertyType.INT32`
   （`VehicleProperty.java` 里它就是 `static final int 557869058`）。故 `properties.csv` 的 INT32 正确。
2. **可写集**：`android.extension.car.CarClusterManager` 构造器里造了三个 `ArraySet`：
   `mClusterVendorPropertyIds`(41) / `mClusterVendorRxPropertyIds`(36) / `mClusterVendorTxPropertyIds`(36)；
   `init(readable, writable)` 把 writable 交给 `CarPropertyManagerBase.mWritableIds`。
   **三张表里都没有 0x21406802 / 0x21406805**（也都没有 0x21406820）。
   ⇒ `setIntProperty(557869058, 0, v)` → `checkIfWritable` false → 只打 log、根本不发。
3. **谁写过**：boot 平台类的 `setIntProperty` 调用点里 0 次出现 0x21406802/0x21406805；
   `properties_platform.csv` 无它；`11_property_matrix.csv`「代码引用数」列 = 0。
   百度 SDK 的 `TurnInfo.sideStreet` 是 `int`（枚举），不是路名文本 —— 「sideStreet」这个英文词望文生义导致的旧错。

## 4. 本轮改到的地方

`f5_frames/README.md`、`f5_frames/frames.csv`（平台方法列）、`f22_cluster_push/仪表推送逻辑.md` §一/§三、
`f84_cluster_distance_rate/仪表距离刷新频率.md`、`30_baidu/BAIDU_仪表映射报告.md` §2、
`10_carplay/*`（2 处 侧路行）、`CLUSTER_MAPPING_3SOURCES.md`、`00_MASTER/00_总报告.md`、`00_MASTER/95_三源对照_旧版.md`、
`50_body_linkage/联动矩阵与覆盖度.md`、`60_takeover/车身功能开发切入点清单.md`、`f10_destination/..._核查.md`、
`CORRECTIONS.md`（第 5 条）。

## 5. 未确认

| # | 未确认 |
|---|---|
| 1 | 557869058 是否可能有别的载体叫「侧路名」——目前无任何证据 |
| 2 | `updateRouteInfo` 7 参重载（清空用）实际把 estHour/estMin 设为 -1 → 会早退（不写任何属性）→ 「导航结束清 ETA」无路径 |
