# 从开机到故障定位

## 建立基线

主控 CP2102 串口使用 115200 8N1，独立 NPU 串口使用 1500000 8N1。先对照接口图确认引脚和电平。若 Android 尚未启动，记录 BootROM、U-Boot、内核和 init 最后出现的阶段。进入系统后开启开发者选项中的 USB 调试，在设备上确认授权。只连接一个目标，先核对 adb devices -l。以下采集命令只读。

```bash
adb devices -l
adb shell getprop sys.boot_completed
adb shell getprop ro.build.fingerprint
adb shell uname -a
adb shell wm size
adb shell wm density
adb shell getprop service.adb.tcp.port
adb shell ss -lnt
adb shell dumpsys SurfaceFlinger > surface.txt
adb shell dumpsys media.camera > camera.txt
adb shell dumpsys audio > audio.txt
adb shell logcat -b all -d -v threadtime > android.log
```

sys.boot_completed 应为 1。核对 HDMI 模式和 240 DPI，区分物理值和用户覆盖值。确认没有 TCP 5555 监听，分别在启动、切换网络调试选项和重启后复测。不要公开原始日志、序列号、网络标识或崩溃转储。

## 刷写成功后仍停在开机动画

若 USB ADB 可用，先运行 `adb -s SERIAL logcat -b crash -d`，将 SERIAL 替换为板卡序列号。若多个进程同时报告 `CANNOT LINK EXECUTABLE`，记录库名和符号名，优先[核对板端分区](validation.md)。首版实测涉及 `app_process32`、`libstdc++.so` 和 `__stack_chk_guard`。其他链接错误也可能来自依赖或版本不匹配，不能仅凭报错认定硬件损坏。若无 ADB，按[板厂资料](../hardware/README.md)核对串口及 USB 模式。

## 按症状排查

| 表现 | 观察点 | 对照实验 |
|---|---|---|
| 黑屏或闪线 | 串口、SurfaceFlinger、内核 VOP、POST_BUF_EMPTY | 同一分辨率、弹窗与鼠标轨迹，对照截图前后计数 |
| HDMI 无声 | audio 输出设备和采样率、I²S 复位日志 | 普通播放与深缓冲都验证双声道 48 kHz |
| 相机等待或重连失败 | Camera2、camera provider、UVC 日志 | 无相机启动，插入、拔出、同一编号重插，检查预览和错误恢复 |
| 网络丢失 | adb shell ip addr 与 adb shell ip route | 对照 IPv6 默认路由撤回前后的有效 IPv4 租约 |
| NPU 重启或结果漂移 | USB 枚举、独立串口、推理结果 | 固定输入多次推理，对比频率、温度、错误和耗时 |
| 内核崩溃 | 首个异常栈、温度、风扇、看门狗 | 分离冷启动与热重启，保留异常之前的完整串口上下文 |

## 由崩溃地址回到源码

如果你维护 SDK，请先保存同一次构建的 work/sdk/kernel/vmlinux、out/target/product/rk3399pro/symbols、两个 Git 提交和镜像摘要。用符号文件的 Build ID 核对崩溃日志。对 Android 原生库使用 tombstone 中库相对 pc，选择正确的 lib 或 lib64。例子在 work/sdk 下执行，将 PC 改为实际相对地址。

```bash
LIB=out/target/product/rk3399pro/symbols/system/lib64/libsurfaceflinger.so
readelf -n "$LIB" | grep 'Build ID'
addr2line -C -f -e "$LIB" "$PC"
```

内核异常使用对应架构工具链的 addr2line 和 vmlinux，先处理地址随机化偏移。无法确认符号与运行镜像对应时，不要据此断言故障行。修复前后用同样负载、同样观察时间并保留失败样本。

运行 `tools/inspect-device.sh 设备序列号` 可只读检查 Android API 28、启动完成标志与 TCP 5555 监听状态。脚本只查询指定设备。若系统没有 ss 或无法读取监听列表，检查失败。请对照实物核对显示和音频。
