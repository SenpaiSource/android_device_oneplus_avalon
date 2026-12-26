#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils:../../../hardware/oplus/extract-utils-ext python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils_oplus import (
    add_generated_thermal_engine_config,
)

namespace_imports = [
    'hardware/oplus',
    'vendor/oneplus/sm8650-common',
    'vendor/qcom/common/vendor/adreno/u',
]


def lib_fixup_odm_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'odm' else None

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'android.hardware.vibrator-V2-ndk.so',
        'vendor.aac.hardware.richtap.vibrator-V2-ndk.so',
    ): lib_fixup_odm_suffix,
    (
        'com.qti.sensor.s5k3p9',
        'libhwconfigurationutil',
        'libPanelChaplin',
    ): lib_fixup_vendor_suffix,
}

blob_fixups: blob_fixups_user_type = {
    'odm/etc/camera/CameraHWConfiguration.config': blob_fixup()
        # Expose AUX cameras
        .regex_replace('SystemCamera =  0;  0;  0;  0;  1;', 'SystemCamera =  0;  0;  0;  0;  0;'),
    (
        'odm/lib64/libCOppLceTonemapAPI.so',
        'odm/lib64/libSuperRaw.so',
        'odm/lib64/libYTCommon.so',
        'odm/lib64/libyuv2.so',
    ): blob_fixup()
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    (
        'odm/lib64/libHIS.so',
        'odm/lib64/libOGLManager.so',
        'odm/lib64/libOPAlgoCamAiBeautyFaceRetouchCn.so',
        'odm/lib64/libOPAlgoCamFaceBeautyCap.so',
    ): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_acquire')
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_lockPlanes')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),
    'odm/lib64/libarcsoft_high_dynamic_range_v4.so': blob_fixup()
        .clear_symbol_version('remote_handle_close')
        .clear_symbol_version('remote_handle_invoke')
        .clear_symbol_version('remote_handle_open')
        .clear_symbol_version('remote_register_buf_attr')
        .clear_symbol_version('remote_register_buf'),
    'vendor/etc/libnfc-nci.conf': blob_fixup()
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/etc/libnfc-nxp.conf': blob_fixup()
        .regex_replace('(NXPLOG_.*_LOGLEVEL)=0x03', '\\1=0x02')
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/etc/init/vendor.qti.camera.provider-service_64.rc': blob_fixup()
        .regex_replace(
        r'(service vendor\.camera-provider .*?\n)',
        r'\1    setenv JE_MALLOC_ZERO_FILLING 1\n'),
    'vendor/lib64/libcamera2ndk_vendor.so': blob_fixup()
        .replace_needed('android.frameworks.cameraservice.device-V1-ndk.so', 'android.frameworks.cameraservice.device-V3-ndk.so')
        .replace_needed('android.frameworks.cameraservice.service-V1-ndk.so', 'android.frameworks.cameraservice.service-V3-ndk.so'),
    'odm/lib64/libsharebuffer_impl.so': blob_fixup()
        .replace_needed('libui.so', 'libui-stock.so'),
    'odm/lib64/hw/camera.oemlayer.so': blob_fixup()
        .replace_needed('libui.so', 'libui-stock.so')
        .sig_replace(
            '08 05 40 b9 08 7d 01 53 e9 8b 40 f9 29 05 40 b9 08 05 49 6b e8 1b 03 b9 e8 87 40 f9 08 09 40 b9 08 7d 01 53 e9 8b 40 f9 29 09 40 b9 29 7d 01 53 08 01 09 4b e8 1f 03 b9',
            'e9 8b 40 f9 08 05 40 b9 29 05 40 b9 08 01 09 4b 08 7d 01 53 08 79 1f 12 e8 1b 03 b9 e8 87 40 f9 08 09 40 b9 29 09 40 b9 08 01 09 4b 08 7d 01 53 08 79 1f 12 e8 1f 03 b9',
        ),
    'odm/etc/camera/CameraOemConfiguration.config': blob_fixup()
        .regex_replace('Mode\\[0\\]\\s*=\\s*0x8001;\\s*0x0020;', 'Mode[0]     =      0x8001;       0x0035;')
        .regex_replace('Mode\\[1\\]\\s*=\\s*0x8009;\\s*0x0014;', 'Mode[1]     =      0x8009;       0x0035;')
        .regex_replace('Mode\\[2\\]\\s*=\\s*0x8019;\\s*0x0020;', 'Mode[2]     =      0x8019;       0x0035;')
        .regex_replace('Mode\\[3\\]\\s*=\\s*0x8030;\\s*0x0010;', 'Mode[3]     =      0x8030;       0x0035;')
        .regex_replace('(Mode\\[15\\]\\s*=\\s*0x8001;\\s*)0x0020;', '\\g<1>0x0035;')
        .regex_replace('(Mode\\[22\\]\\s*=\\s*0x8001;\\s*)0x0020;', '\\g<1>0x0035;')
        .regex_replace('(Mode\\[23\\]\\s*=\\s*0x8019;\\s*)0x0020;', '\\g<1>0x0035;')
        .regex_replace('(Mode\\[24\\]\\s*=\\s*0x8019;\\s*)0x0020;', '\\g<1>0x0035;'),
    'vendor/lib64/libui-stock.so': blob_fixup()
        .replace_needed('android.hardware.graphics.common-V4-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
}  # fmt: skip

module = ExtractUtilsModule(
    'avalon',
    'oneplus',
    namespace_imports=namespace_imports,
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
)

add_generated_thermal_engine_config(
    module,
    horae_target_config='system_ext/etc/horae/horae_SM7675.conf',
)
(
    module.blob_fixups.setdefault('vendor/etc/thermal-engine.conf', blob_fixup())
    .regex_replace(
        r'thresholds (?:35000 39000 41000|37000 40000 42000) 47000 51000',
        'thresholds 43000 45000 47000 49000 52000',
    )
    .regex_replace(
        r'thresholds_clr (?:33000 37000 40000|35000 38000 40000) 45000 49000',
        'thresholds_clr 41000 43000 45000 47000 50000',
    )
    .regex_replace(
        r'action_info (?:1478400\+1920000\+1766400|1593600\+2073600\+1900800)\+2147483647 1478400\+1920000\+1459200\+2147483647 1344000\+1593600\+1459200\+2147483647 1017600\+1190400\+1209600\+500000000 787200\+940800\+787200\+353000000',
        'action_info 1843200+2572800+2304000+2147483647 1843200+2361600+2150400+2147483647 1593600+2073600+1900800+2147483647 1228800+1593600+1459200+500000000 902400+1190400+1094400+353000000',
    )
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8650-common', module.vendor
    )
    utils.run()
