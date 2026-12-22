> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# SECONDARY_DEVELOPMENT_ROADMAP · 二次开发路线图

> Phase Next X · 收口 · **第三方固件技术说明书 + 二次开发路线图**。
> 前提：合法授权（lxm 授权 / Cinemo）、不刷真车、不绕授权、不改安全校验。

---

## 0. 一句话

**路线 = 「先配置 → 再接口 → 再扩展 → 最后才重写」的四级阶梯。**
**当前能马上做（静态/离线可验证）的 = 配置级 + 接口级；扩展级要重打包（需授权）；重写不做。**

---

## 1. 阶段路线

### P0 · 配置级（现在就能做；**零代码**）
- 对象：LXM 的 30 个 config 类；AA 的 Settings SharedPreferences
            
- 方法：改 config 值（TTL 65 → X；audio fix；fullscreen；AA screen 800x480 → 1280x720 等）
- 判定：**合法**（用户自己的设置），**确定性最高**
- 依赖：A/B 级（用现成 UI `SettingsTTLActivity` 等）

### P1 · 公开接口级（不改内部，用 API）
- `IConfigService` (1004 get/1003 set) —— lxm 的配置服务
- `content://com.humaxdigital.projected/device_list`（ProjectedDB ContentProvider）
- AA 的 broadcast（AndroidAutoBroadcastAction/Manager）
- CarPlay `ACTION_CARPLAY` 广播 / `CarPlayIntentReceiver`
- 判定：需权限/跨进程，但**不改任何代码**

### P2 · 扩展级（重打包，需合法授权）
- AA：`SettingsActivity` 加设置项 / new ProjectionView 分辨率
- LXM：`MenuSettings.pages` 加菜单项；仿 SettingsXxxActivity 加页
- 判定：**需 lxm 授权**（重打包 lxm-app-menu.dex）；AA 不受 lxm 授权
- 工具：`AndroidAuto-45-test.apk` 构建（Phase VII）/ fw_pipeline（Phase IX preflight）

### P3 · 「不做」
- 重写 CarPlay/AA/LXM 菜单（已有完整实现）
- 改 lxm License / IConfigService 校验 / CustomBridge.escalate / siwmdk

## 2. 依赖与门槛

| 门槛 | 含义 |
|---|---|
| **lxm 授权** | LXM 菜单、sysmodule、IConfigService 需（`License.bundle=FULL`）|
| **Cinemo SDK** | CarPlay 的 native（商业）|
| **硬件** | USB/BT/Audio/Video/GPS/sensors |
| **真车** | 所有 L1+ 验证 |
| **构建** | 已有 fw_pipeline + preflight（Phase IX）；AA 测试 APK（Phase VII）|

## 3. 建议下一步（优先级）

1. **P0 配置**：列一组「有意义的 config 值」→ 给出配置清单（TTL / audio fix / AA 分辨率…）
2. **P1 接口**：写一个「只读」的 ProjectedDB provider 查询 demo（不加权限动系统）
3. **P2 扩展**：等授权 → 做 AA `SettingsActivity` 加项（最省改动）
4. **真车**：等设备连接 → 把 P0 的配置在真车上验

## 4. 研究结论索引（本轮）

12 份文档见同目录：
- `COMPLETE_FEATURE_CATALOG.md` · `LXM_MENU_DEEP_ANALYSIS.md` · `SYSMODULE_FUNCTION_MAP.md`
- `BRIDGE_ARCHITECTURE.md` · `BOOT_RUNTIME_ARCHITECTURE.md` · `KERNEL_MODULE_RESPONSIBILITIES.md`
- `CARPLAY_DEEP_ANALYSIS.md` · `ANDROID_AUTO_DEEP_ANALYSIS.md` · `PROJECTED_DB_ANALYSIS.md`
- `CUSTOMIZATION_OPPORTUNITIES.md` · `SECONDARY_DEVELOPMENT_ROADMAP.md` · `CHECKPOINT.md`

## 5. 证据（绝对）

- 同目录其他 11 份文档
- 上一阶段：`out/fw-thirdparty-reuse/` `out/fw-functional-validation/` `out/fw-projection-integration/`
