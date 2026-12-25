> 仅适用于 T3113C / DL3N 230717。本机自有车机研究记录。刷机和签名操作均未在公开环境验证，操作风险由使用者承担。

# T3113C 车机协议研究 · 公开选编

[230717 只读 SDK 与权限](docs/f222_sdk_230717/README.md) · [29 项固件调查](docs/f222_sdk_230717/survey.md) · [781 行信号表](docs/f222_sdk_230717/signals.csv) · [R5、回调与仪表](docs/f222_sdk_230717/events.md)

[230717 四大深度补盲（A7S / 非 CAN / 318 空映射 Rx / Android 旁路）](docs/f223_deep_audit_230717/README.md)

[DrivePlay v32 目的地、预计到达时间与实车验证缺口](docs/driveplay-v32.md)

[免责声明](DISCLAIMER.md) · [安全与隐私](SECURITY.md) · [贡献说明](CONTRIBUTING.md) · [许可](LICENSE)

记录来自特定车机版本。静态结构、字段枚举或模拟环境中的现象不能证明某辆车实际支持该功能。旧记录及推导可能存在错误。

[阅读顺序](docs/protocol-overview.md) · [勘误](docs/CORRECTIONS.md) · [未确认事项](docs/unknown/README.md)

本选编收录车机接口、仪表显示、媒体与车身联动的研究记录。部分文章省略代码和命令，文中的本地附件、旧版路径与未收录报告可能不可用。固件包、授权材料、操作脚本和归属不清的程序摘录不随选编分发。

CONFIRMED 表示直接证据，DERIVED 表示依据证据推导，UNKNOWN 表示没有足够证据。字段定义、静态调用关系和实车结果须分别判断。

原创研究文字采用 [CC BY-SA 4.0](LICENSE)，便于引用、翻译及继续研究，并要求保留署名、注明修改和按相同条件共享。事实数据、第三方名称及引文的权利归属不因本声明改变。

English summary — Selected notes on the T3113C head unit, with evidence labels, corrections and unresolved questions. Device procedures and third-party program listings are excluded.

## [CarLife](docs/carlife/README.md)

- [docs/20_carlife/CARLIFE_仪表推送核查.md](docs/20_carlife/CARLIFE_%E4%BB%AA%E8%A1%A8%E6%8E%A8%E9%80%81%E6%A0%B8%E6%9F%A5.md)
- [docs/20_carlife/CARLIFE_仪表映射报告.md](docs/20_carlife/CARLIFE_%E4%BB%AA%E8%A1%A8%E6%98%A0%E5%B0%84%E6%8A%A5%E5%91%8A.md)
- [docs/20_carlife/carlife_guiding_types.csv](docs/20_carlife/carlife_guiding_types.csv)
- [docs/20_carlife/carlife_navi_proto_fields.csv](docs/20_carlife/carlife_navi_proto_fields.csv)
- [docs/f1_daynight/CARLIFE.md](docs/f1_daynight/CARLIFE.md)
- [docs/f26_carlife_keys/CarLife按键映射全表.md](docs/f26_carlife_keys/CarLife%E6%8C%89%E9%94%AE%E6%98%A0%E5%B0%84%E5%85%A8%E8%A1%A8.md)
- [docs/f26_carlife_keys/carlife_keycode_enum.csv](docs/f26_carlife_keys/carlife_keycode_enum.csv)
- [docs/f26_carlife_keys/swc_to_carlife_map.csv](docs/f26_carlife_keys/swc_to_carlife_map.csv)
- [docs/f27_gaps/carlife_message_ids.csv](docs/f27_gaps/carlife_message_ids.csv)
- [docs/f2_swc_siri/CARLIFE.md](docs/f2_swc_siri/CARLIFE.md)
- [docs/f3_media/CARLIFE.md](docs/f3_media/CARLIFE.md)
- [docs/f4_tunnel/CARLIFE.md](docs/f4_tunnel/CARLIFE.md)

## [CarPlay](docs/carplay/README.md)

- [deep-research/CARPLAY_DEEP_ANALYSIS.md](deep-research/CARPLAY_DEEP_ANALYSIS.md)
- [docs/f1_daynight/CARPLAY.md](docs/f1_daynight/CARPLAY.md)
- [docs/f201_carplay_ultra/USB盒子与CarPlayUltra的协议边界.md](docs/f201_carplay_ultra/USB%E7%9B%92%E5%AD%90%E4%B8%8ECarPlayUltra%E7%9A%84%E5%8D%8F%E8%AE%AE%E8%BE%B9%E7%95%8C.md)
- [docs/f2_swc_siri/CARPLAY.md](docs/f2_swc_siri/CARPLAY.md)
- [docs/f3_media/CARPLAY.md](docs/f3_media/CARPLAY.md)
- [docs/f4_tunnel/CARPLAY.md](docs/f4_tunnel/CARPLAY.md)
- [docs/f50_projection_slot/为什么CarPlay与CarLife只能存在一个.md](docs/f50_projection_slot/%E4%B8%BA%E4%BB%80%E4%B9%88CarPlay%E4%B8%8ECarLife%E5%8F%AA%E8%83%BD%E5%AD%98%E5%9C%A8%E4%B8%80%E4%B8%AA.md)

## [iAP2](docs/iap2/README.md)

- [docs/40_iap2/IAP2_导航协议.md](docs/40_iap2/IAP2_%E5%AF%BC%E8%88%AA%E5%8D%8F%E8%AE%AE.md)
- [docs/40_iap2/iap2_maneuver_types.csv](docs/40_iap2/iap2_maneuver_types.csv)
- [docs/90_tables/iap2_to_mcan_suggested.csv](docs/90_tables/iap2_to_mcan_suggested.csv)

## [交叉核对](docs/checks/README.md)

- [closeout/PROJECT_STATUS.md](closeout/PROJECT_STATUS.md)
- [docs/CORRECTIONS.md](docs/CORRECTIONS.md)
- [docs/f127_review3/三次审查报告.md](docs/f127_review3/%E4%B8%89%E6%AC%A1%E5%AE%A1%E6%9F%A5%E6%8A%A5%E5%91%8A.md)
- [docs/f128_review4/四次审查报告_二进制结构层.md](docs/f128_review4/%E5%9B%9B%E6%AC%A1%E5%AE%A1%E6%9F%A5%E6%8A%A5%E5%91%8A_%E4%BA%8C%E8%BF%9B%E5%88%B6%E7%BB%93%E6%9E%84%E5%B1%82.md)
- [docs/协议二次核对报告.md](docs/%E5%8D%8F%E8%AE%AE%E4%BA%8C%E6%AC%A1%E6%A0%B8%E5%AF%B9%E6%8A%A5%E5%91%8A.md)
- [exchange/UNKNOWNS.md](exchange/UNKNOWNS.md)

## [协议与数据表](docs/protocol/README.md)

- [docs/00_MASTER/00_总报告.md](docs/00_MASTER/00_%E6%80%BB%E6%8A%A5%E5%91%8A.md)
- [docs/00_MASTER/10_五个未解_固件侧结论.md](docs/00_MASTER/10_%E4%BA%94%E4%B8%AA%E6%9C%AA%E8%A7%A3_%E5%9B%BA%E4%BB%B6%E4%BE%A7%E7%BB%93%E8%AE%BA.md)
- [docs/00_MASTER/95_三源对照_旧版.md](docs/00_MASTER/95_%E4%B8%89%E6%BA%90%E5%AF%B9%E7%85%A7_%E6%97%A7%E7%89%88.md)
- [docs/60_takeover/接管候选清单.csv](docs/60_takeover/%E6%8E%A5%E7%AE%A1%E5%80%99%E9%80%89%E6%B8%85%E5%8D%95.csv)
- [docs/70_eta/到达时间与剩余距离协议.md](docs/70_eta/%E5%88%B0%E8%BE%BE%E6%97%B6%E9%97%B4%E4%B8%8E%E5%89%A9%E4%BD%99%E8%B7%9D%E7%A6%BB%E5%8D%8F%E8%AE%AE.md)
- [docs/90_tables/11_property_matrix.csv](docs/90_tables/11_property_matrix.csv)
- [docs/90_tables/alignment_turn_types.csv](docs/90_tables/alignment_turn_types.csv)
- [docs/90_tables/can_all_vendor_props.csv](docs/90_tables/can_all_vendor_props.csv)
- [docs/90_tables/extra_setting_can_sync.csv](docs/90_tables/extra_setting_can_sync.csv)
- [docs/90_tables/mcan_other_codes.csv](docs/90_tables/mcan_other_codes.csv)
- [docs/90_tables/mcan_turn_codes.csv](docs/90_tables/mcan_turn_codes.csv)
- [docs/90_tables/tp_message_ids.csv](docs/90_tables/tp_message_ids.csv)
- [docs/90_tables/userprofile_setting_property_bind.csv](docs/90_tables/userprofile_setting_property_bind.csv)
- [docs/90_tables/usm_setting_can_sync.csv](docs/90_tables/usm_setting_can_sync.csv)
- [docs/f10_destination/目的地名_TP帧与接口核查.md](docs/f10_destination/%E7%9B%AE%E7%9A%84%E5%9C%B0%E5%90%8D_TP%E5%B8%A7%E4%B8%8E%E6%8E%A5%E5%8F%A3%E6%A0%B8%E6%9F%A5.md)
- [docs/f11_dictionary/all_vendor_props.csv](docs/f11_dictionary/all_vendor_props.csv)
- [docs/f11_dictionary/属性字典_CarLibTest.csv](docs/f11_dictionary/%E5%B1%9E%E6%80%A7%E5%AD%97%E5%85%B8_CarLibTest.csv)
- [docs/f120_gauge_data/油量水温转向灯可行性.md](docs/f120_gauge_data/%E6%B2%B9%E9%87%8F%E6%B0%B4%E6%B8%A9%E8%BD%AC%E5%90%91%E7%81%AF%E5%8F%AF%E8%A1%8C%E6%80%A7.md)
- [docs/f121_reader_skeleton/读取骨架与转向指示更正.md](docs/f121_reader_skeleton/%E8%AF%BB%E5%8F%96%E9%AA%A8%E6%9E%B6%E4%B8%8E%E8%BD%AC%E5%90%91%E6%8C%87%E7%A4%BA%E6%9B%B4%E6%AD%A3.md)
- [docs/f124_p0_fill/P0三项补齐_相机命令_动力域_USM映射.md](docs/f124_p0_fill/P0%E4%B8%89%E9%A1%B9%E8%A1%A5%E9%BD%90_%E7%9B%B8%E6%9C%BA%E5%91%BD%E4%BB%A4_%E5%8A%A8%E5%8A%9B%E5%9F%9F_USM%E6%98%A0%E5%B0%84.md)
- [docs/f125_p1_offline/P1七项离线复判与结论.md](docs/f125_p1_offline/P1%E4%B8%83%E9%A1%B9%E7%A6%BB%E7%BA%BF%E5%A4%8D%E5%88%A4%E4%B8%8E%E7%BB%93%E8%AE%BA.md)
- [docs/f129_protocol_pack/car_protocol.json](docs/f129_protocol_pack/car_protocol.json)
- [docs/f129_protocol_pack/car_snapshot.schema.json](docs/f129_protocol_pack/car_snapshot.schema.json)
- [docs/f129_protocol_pack/properties.csv](docs/f129_protocol_pack/properties.csv)
- [docs/f132_value_semantics/value_semantics.csv](docs/f132_value_semantics/value_semantics.csv)
- [docs/f132_value_semantics/取值语义总表.md](docs/f132_value_semantics/%E5%8F%96%E5%80%BC%E8%AF%AD%E4%B9%89%E6%80%BB%E8%A1%A8.md)
- [docs/f134_option_values/选项取值全表.md](docs/f134_option_values/%E9%80%89%E9%A1%B9%E5%8F%96%E5%80%BC%E5%85%A8%E8%A1%A8.md)
- [docs/f135_api_manual/开发者API手册.md](docs/f135_api_manual/%E5%BC%80%E5%8F%91%E8%80%85API%E6%89%8B%E5%86%8C.md)
- [docs/f138_dl3c_hdmi/DL3C扩展显示栈研究与借鉴.md](docs/f138_dl3c_hdmi/DL3C%E6%89%A9%E5%B1%95%E6%98%BE%E7%A4%BA%E6%A0%88%E7%A0%94%E7%A9%B6%E4%B8%8E%E5%80%9F%E9%89%B4.md)
- [docs/f140_rebuild_proof/差异性质验证_是重建不是改功能.md](docs/f140_rebuild_proof/%E5%B7%AE%E5%BC%82%E6%80%A7%E8%B4%A8%E9%AA%8C%E8%AF%81_%E6%98%AF%E9%87%8D%E5%BB%BA%E4%B8%8D%E6%98%AF%E6%94%B9%E5%8A%9F%E8%83%BD.md)
- [docs/f15_adas/adas_alerts.csv](docs/f15_adas/adas_alerts.csv)
- [docs/f16_sensors/sensors.csv](docs/f16_sensors/sensors.csv)
- [docs/f18_misc/杂项接口与投影服务.md](docs/f18_misc/%E6%9D%82%E9%A1%B9%E6%8E%A5%E5%8F%A3%E4%B8%8E%E6%8A%95%E5%BD%B1%E6%9C%8D%E5%8A%A1.md)
- [docs/f1_daynight/README.md](docs/f1_daynight/README.md)
- [docs/f1_daynight/protocol.csv](docs/f1_daynight/protocol.csv)
- [docs/f23_global_button/GLOBAL_BUTTON_扫描与投递.md](docs/f23_global_button/GLOBAL_BUTTON_%E6%89%AB%E6%8F%8F%E4%B8%8E%E6%8A%95%E9%80%92.md)
- [docs/f27_gaps/未解协议清单.md](docs/f27_gaps/%E6%9C%AA%E8%A7%A3%E5%8D%8F%E8%AE%AE%E6%B8%85%E5%8D%95.md)
- [docs/f27_gaps/离线补充清单.md](docs/f27_gaps/%E7%A6%BB%E7%BA%BF%E8%A1%A5%E5%85%85%E6%B8%85%E5%8D%95.md)
- [docs/f28_codriver/CoDriver_AIDL.md](docs/f28_codriver/CoDriver_AIDL.md)
- [docs/f30_launcher/Launcher_actions.csv](docs/f30_launcher/Launcher_actions.csv)
- [docs/f30_launcher/Launcher_广播与界面接口.md](docs/f30_launcher/Launcher_%E5%B9%BF%E6%92%AD%E4%B8%8E%E7%95%8C%E9%9D%A2%E6%8E%A5%E5%8F%A3.md)
- [docs/f33_settings/CarSettingsHumax_说明.md](docs/f33_settings/CarSettingsHumax_%E8%AF%B4%E6%98%8E.md)
- [docs/f35_vendor_api/厂商API清单.md](docs/f35_vendor_api/%E5%8E%82%E5%95%86API%E6%B8%85%E5%8D%95.md)
- [docs/f36_vendor_consts/vendor_constants.csv](docs/f36_vendor_consts/vendor_constants.csv)
- [docs/f36_vendor_consts/厂商常量总表.md](docs/f36_vendor_consts/%E5%8E%82%E5%95%86%E5%B8%B8%E9%87%8F%E6%80%BB%E8%A1%A8.md)
- [docs/f37_tms/TMS事件ID全表.md](docs/f37_tms/TMS%E4%BA%8B%E4%BB%B6ID%E5%85%A8%E8%A1%A8.md)
- [docs/f37_tms/tms_events.csv](docs/f37_tms/tms_events.csv)
- [docs/f37_tms/tms_ids.csv](docs/f37_tms/tms_ids.csv)
- [docs/f38_sdk_consts/sdk_constants.csv](docs/f38_sdk_consts/sdk_constants.csv)
- [docs/f38_sdk_consts/厂商SDK常量全表.md](docs/f38_sdk_consts/%E5%8E%82%E5%95%86SDK%E5%B8%B8%E9%87%8F%E5%85%A8%E8%A1%A8.md)
- [docs/f39_usm/usm_props.csv](docs/f39_usm/usm_props.csv)
- [docs/f43_tp_system/tp_system_consts.csv](docs/f43_tp_system/tp_system_consts.csv)
- [docs/f44_camera/camera_consts.csv](docs/f44_camera/camera_consts.csv)
- [docs/f44_camera/摄像头与全景域全表.md](docs/f44_camera/%E6%91%84%E5%83%8F%E5%A4%B4%E4%B8%8E%E5%85%A8%E6%99%AF%E5%9F%9F%E5%85%A8%E8%A1%A8.md)
- [docs/f45_remaining/remaining_consts.csv](docs/f45_remaining/remaining_consts.csv)
- [docs/f45_remaining/剩余域收尾.md](docs/f45_remaining/%E5%89%A9%E4%BD%99%E5%9F%9F%E6%94%B6%E5%B0%BE.md)
- [docs/f4_tunnel/REACHABILITY.md](docs/f4_tunnel/REACHABILITY.md)
- [docs/f4_tunnel/README.md](docs/f4_tunnel/README.md)
- [docs/f4_tunnel/protocol.csv](docs/f4_tunnel/protocol.csv)
- [docs/f52_simf_api/SIMF_Admeta_API全表.md](docs/f52_simf_api/SIMF_Admeta_API%E5%85%A8%E8%A1%A8.md)
- [docs/f52_simf_api/admeta_java_api.csv](docs/f52_simf_api/admeta_java_api.csv)
- [docs/f52_simf_api/simf_internal_api.csv](docs/f52_simf_api/simf_internal_api.csv)
- [docs/f215_baidu_cluster_verify/百度仪表映射冲突复核_方法清单与SIDE_STREET.md](docs/f215_baidu_cluster_verify/%E7%99%BE%E5%BA%A6%E4%BB%AA%E8%A1%A8%E6%98%A0%E5%B0%84%E5%86%B2%E7%AA%81%E5%A4%8D%E6%A0%B8_%E6%96%B9%E6%B3%95%E6%B8%85%E5%8D%95%E4%B8%8ESIDE_STREET.md)
- [docs/f216_driveplay_next4/DrivePlay_v32后续四项调研.md](docs/f216_driveplay_next4/DrivePlay_v32%E5%90%8E%E7%BB%AD%E5%9B%9B%E9%A1%B9%E8%B0%83%E7%A0%94.md)
- [docs/f221_adb_usb_role/ADB_USB状态切换深度调查.md](docs/f221_adb_usb_role/ADB_USB%E7%8A%B6%E6%80%81%E5%88%87%E6%8D%A2%E6%B7%B1%E5%BA%A6%E8%B0%83%E6%9F%A5.md)
- [f218 仪表显示与 VHAL 通道复核](docs/f218_cluster_vhal/README.md)
- [f219 目的地文字队列与 DL3C 仪表信号](docs/f219_cluster_transport/README.md)
- [f220 仪表推送库、MICOM 通信边界与驻车验证](docs/f220_cluster_library/README.md)
- [docs/f5_frames/CAPTURE.md](docs/f5_frames/CAPTURE.md)
- [docs/f5_frames/IMPLEMENT.md](docs/f5_frames/IMPLEMENT.md)
- [docs/f5_frames/README.md](docs/f5_frames/README.md)
- [docs/f5_frames/enums.csv](docs/f5_frames/enums.csv)
- [docs/f5_frames/frames.csv](docs/f5_frames/frames.csv)
- [docs/f5_frames/properties_platform.csv](docs/f5_frames/properties_platform.csv)
- [docs/f5_frames/平台接口格式解析工具链.md](docs/f5_frames/%E5%B9%B3%E5%8F%B0%E6%8E%A5%E5%8F%A3%E6%A0%BC%E5%BC%8F%E8%A7%A3%E6%9E%90%E5%B7%A5%E5%85%B7%E9%93%BE.md)
- [docs/f6_datasources/数据源喂养方案.md](docs/f6_datasources/%E6%95%B0%E6%8D%AE%E6%BA%90%E5%96%82%E5%85%BB%E6%96%B9%E6%A1%88.md)
- [docs/f81_svm_black_screen/全景触发后自家APK黑屏崩溃.md](docs/f81_svm_black_screen/%E5%85%A8%E6%99%AF%E8%A7%A6%E5%8F%91%E5%90%8E%E8%87%AA%E5%AE%B6APK%E9%BB%91%E5%B1%8F%E5%B4%A9%E6%BA%83.md)
- [docs/四功能对照总表.md](docs/%E5%9B%9B%E5%8A%9F%E8%83%BD%E5%AF%B9%E7%85%A7%E6%80%BB%E8%A1%A8.md)

## [应用研究](docs/research/README.md)

- [deep-research/ANDROID_AUTO_DEEP_ANALYSIS.md](deep-research/ANDROID_AUTO_DEEP_ANALYSIS.md)
- [deep-research/CUSTOMIZATION_OPPORTUNITIES.md](deep-research/CUSTOMIZATION_OPPORTUNITIES.md)
- [deep-research/SECONDARY_DEVELOPMENT_ROADMAP.md](deep-research/SECONDARY_DEVELOPMENT_ROADMAP.md)

## [无线连接](docs/wifi/README.md)

- [docs/f199_wifi_hw/板载WiFi硬件与焊接可行性.md](docs/f199_wifi_hw/%E6%9D%BF%E8%BD%BDWiFi%E7%A1%AC%E4%BB%B6%E4%B8%8E%E7%84%8A%E6%8E%A5%E5%8F%AF%E8%A1%8C%E6%80%A7.md)
- [docs/f200_wifi_footprint/空焊盘识别_万用表五步法.md](docs/f200_wifi_footprint/%E7%A9%BA%E7%84%8A%E7%9B%98%E8%AF%86%E5%88%AB_%E4%B8%87%E7%94%A8%E8%A1%A8%E4%BA%94%E6%AD%A5%E6%B3%95.md)

## [百度地图](docs/baidu/README.md)

- [docs/30_baidu/BAIDU_仪表映射报告.md](docs/30_baidu/BAIDU_%E4%BB%AA%E8%A1%A8%E6%98%A0%E5%B0%84%E6%8A%A5%E5%91%8A.md)
- [docs/30_baidu/baidu_turn_types.csv](docs/30_baidu/baidu_turn_types.csv)
- [docs/baidu2mcan.csv](docs/baidu2mcan.csv)
- [docs/f1_daynight/BAIDU.md](docs/f1_daynight/BAIDU.md)
- [docs/f2_swc_siri/BAIDU.md](docs/f2_swc_siri/BAIDU.md)
- [docs/f3_media/BAIDU.md](docs/f3_media/BAIDU.md)
- [docs/f4_tunnel/BAIDU.md](docs/f4_tunnel/BAIDU.md)

## [车身与仪表](docs/body-linkage/README.md)

- [docs/50_body_linkage/联动矩阵与覆盖度.md](docs/50_body_linkage/%E8%81%94%E5%8A%A8%E7%9F%A9%E9%98%B5%E4%B8%8E%E8%A6%86%E7%9B%96%E5%BA%A6.md)
- [docs/50_body_linkage/车身联动与隧道模式.md](docs/50_body_linkage/%E8%BD%A6%E8%BA%AB%E8%81%94%E5%8A%A8%E4%B8%8E%E9%9A%A7%E9%81%93%E6%A8%A1%E5%BC%8F.md)
- [docs/60_takeover/车身功能开发切入点清单.md](docs/60_takeover/%E8%BD%A6%E8%BA%AB%E5%8A%9F%E8%83%BD%E5%BC%80%E5%8F%91%E5%88%87%E5%85%A5%E7%82%B9%E6%B8%85%E5%8D%95.md)
- [docs/80_swc/方向盘按键与Siri触发.md](docs/80_swc/%E6%96%B9%E5%90%91%E7%9B%98%E6%8C%89%E9%94%AE%E4%B8%8ESiri%E8%A7%A6%E5%8F%91.md)
- [docs/90_tables/can_cluster_props.csv](docs/90_tables/can_cluster_props.csv)
- [docs/CLUSTER_MAPPING_3SOURCES.md](docs/CLUSTER_MAPPING_3SOURCES.md)
- [docs/f118_hvac_protocol/原厂空调读取协议二次识别.md](docs/f118_hvac_protocol/%E5%8E%9F%E5%8E%82%E7%A9%BA%E8%B0%83%E8%AF%BB%E5%8F%96%E5%8D%8F%E8%AE%AE%E4%BA%8C%E6%AC%A1%E8%AF%86%E5%88%AB.md)
- [docs/f122_cluster_video/全景高低配与仪表投屏链路.md](docs/f122_cluster_video/%E5%85%A8%E6%99%AF%E9%AB%98%E4%BD%8E%E9%85%8D%E4%B8%8E%E4%BB%AA%E8%A1%A8%E6%8A%95%E5%B1%8F%E9%93%BE%E8%B7%AF.md)
- [docs/f12_body/body_controls.csv](docs/f12_body/body_controls.csv)
- [docs/f12_body/body_status.csv](docs/f12_body/body_status.csv)
- [docs/f131_cluster_theme/仪表主题切换协议.md](docs/f131_cluster_theme/%E4%BB%AA%E8%A1%A8%E4%B8%BB%E9%A2%98%E5%88%87%E6%8D%A2%E5%8D%8F%E8%AE%AE.md)
- [docs/f13_hvac/hvac_controls.csv](docs/f13_hvac/hvac_controls.csv)
- [docs/f141_cluster_video_check/仪表影像接入核查_复核与补充.md](docs/f141_cluster_video_check/%E4%BB%AA%E8%A1%A8%E5%BD%B1%E5%83%8F%E6%8E%A5%E5%85%A5%E6%A0%B8%E6%9F%A5_%E5%A4%8D%E6%A0%B8%E4%B8%8E%E8%A1%A5%E5%85%85.md)
- [docs/f25_swc_keys/方向盘按键接收指南.md](docs/f25_swc_keys/%E6%96%B9%E5%90%91%E7%9B%98%E6%8C%89%E9%94%AE%E6%8E%A5%E6%94%B6%E6%8C%87%E5%8D%97.md)
- [docs/f2_swc_siri/README.md](docs/f2_swc_siri/README.md)
- [docs/f2_swc_siri/TAKEOVER.md](docs/f2_swc_siri/TAKEOVER.md)
- [docs/f2_swc_siri/protocol.csv](docs/f2_swc_siri/protocol.csv)
- [docs/f41_cluster_verify/cluster_props_verify.csv](docs/f41_cluster_verify/cluster_props_verify.csv)
- [docs/f41_cluster_verify/仪表域交叉验证.md](docs/f41_cluster_verify/%E4%BB%AA%E8%A1%A8%E5%9F%9F%E4%BA%A4%E5%8F%89%E9%AA%8C%E8%AF%81.md)
- [docs/f42_hvac_audio/hvac_audio_consts.csv](docs/f42_hvac_audio/hvac_audio_consts.csv)
- [docs/f72_swc_full/方控全量清单.md](docs/f72_swc_full/%E6%96%B9%E6%8E%A7%E5%85%A8%E9%87%8F%E6%B8%85%E5%8D%95.md)
- [docs/f84_cluster_distance_rate/仪表距离刷新频率.md](docs/f84_cluster_distance_rate/%E4%BB%AA%E8%A1%A8%E8%B7%9D%E7%A6%BB%E5%88%B7%E6%96%B0%E9%A2%91%E7%8E%87.md)

## [音频与媒体](docs/audio/README.md)

- [原车旋钮、音源与 14 个音量组](docs/audio/volume-routing.md)

- [docs/f24_audio_channels/声道与总线对照.md](docs/f24_audio_channels/%E5%A3%B0%E9%81%93%E4%B8%8E%E6%80%BB%E7%BA%BF%E5%AF%B9%E7%85%A7.md)
- [docs/f29_media_control/MediaService_方法表.csv](docs/f29_media_control/MediaService_%E6%96%B9%E6%B3%95%E8%A1%A8.csv)
- [docs/f29_media_control/USB媒体服务接口.md](docs/f29_media_control/USB%E5%AA%92%E4%BD%93%E6%9C%8D%E5%8A%A1%E6%8E%A5%E5%8F%A3.md)
- [docs/f29_media_control/USB扫描与元数据.md](docs/f29_media_control/USB%E6%89%AB%E6%8F%8F%E4%B8%8E%E5%85%83%E6%95%B0%E6%8D%AE.md)
- [docs/f29_media_control/媒体广播全表.csv](docs/f29_media_control/%E5%AA%92%E4%BD%93%E5%B9%BF%E6%92%AD%E5%85%A8%E8%A1%A8.csv)
- [docs/f29_media_control/媒体广播全表.md](docs/f29_media_control/%E5%AA%92%E4%BD%93%E5%B9%BF%E6%92%AD%E5%85%A8%E8%A1%A8.md)
- [docs/f3_media/README.md](docs/f3_media/README.md)
- [docs/f3_media/protocol.csv](docs/f3_media/protocol.csv)
- [docs/f7_audio/audio_buses.csv](docs/f7_audio/audio_buses.csv)
- [docs/f7_audio/audio_cmd_codes.csv](docs/f7_audio/audio_cmd_codes.csv)
- [docs/f7_audio/audio_payloads.csv](docs/f7_audio/audio_payloads.csv)
- [docs/f7_audio/las_table.csv](docs/f7_audio/las_table.csv)
- [docs/f7_audio/volume_channels.csv](docs/f7_audio/volume_channels.csv)

## 构建离线检索页

在 Git 克隆目录运行 `python3 scripts/build.py`（Python 3.9+，无需安装依赖）。用浏览器打开 `build/index.html`，可按路径或正文筛选已跟踪的 Markdown、CSV 和 JSON 文件。页面按原文展示，保留证据标记，文内 Markdown 链接以文本显示。
