# HDMI 整包刷机与恢复

**先查看[目标版本的实测范围](../firmware/README.md)。** 本指南用于 AI3399Pro Android 9.0 HDMI 整包。不要将 update.img 当作可直接写入磁盘的裸镜像。写入可能重建 GPT 并清空全部用户数据。请先将数据备份到另一台电脑，准备同板已验证的恢复镜像和对应 Loader。缺少备份、恢复路径或稳定供电时停止。

## 核对文件和板型

按[硬件和工具索引](../hardware/README.md)核对厂商资料。先阅读[镜像状态及校验方法](../firmware/README.md)。不要使用工具上次保存的分区地址、配置和文件路径。

1. 对照厂商的正反面标识图、接口原理图与规格书。确认板子是 AI3399Pro，使用 HDMI。不要套用其他板型、主控型号相同的电视盒或不同分区布局。
2. 仅选同一版本的 update-ai-rk3399pro-android9.0-hdmi-*.img 和 SHA256SUMS。在 Windows PowerShell 运行 `Get-FileHash .\update-*.img -Algorithm SHA256`，核对文件名和全部 64 位摘要。校验失败时重新取得文件。
3. 使用板厂的 Android 9 工具包，按驱动说明安装 DriverAssitant，打开 AndroidTool 2.65。先阅读工具手册和厂商提供的《RK镜像烧写说明及异常问题分析》。仅连接一块板，使用 OTG 数据连接，避免双路供电回灌。

## Loader 模式更新

系统可启动且 USB ADB 已授权时，先运行 `adb devices -l`，核对唯一目标，再运行 `adb -s SERIAL reboot bootloader`（将 SERIAL 换为目标序列号）。等 AndroidTool 识别一个 Loader 设备。若识别为 ADB、其他芯片或有多个目标，请停止。

进入「升级固件」页，选择「固件」并载入完整 update 镜像。核对工具显示的芯片与版本。确认可以清空设备后才执行「升级」。不要用「下载镜像」页的旧分区地址，不要手工擦除 Flash。写入和校验完成前保持连接。成功后等待首次启动，按[调试手册](debug.md)检查版本和设备功能。

## 无法进入 Android

保存串口日志，先区分无显示、Recovery 初始化和反复重启。根据《手动进入MASKROM操作》第 8 页下部和第 9 页的 AI3399PRO 图核对板型及专用触点。禁止猜测焊盘或使用其他型号的图片。恢复工具应只识别一个 Maskrom 设备。若不匹配，停止并核对 USB 数据通路和硬件版本。按厂商说明使用已验证的同板 Loader 和恢复整包。恢复后重复启动和 USB 检查。

本项目不包含旧版系统、原厂恢复整包或自动写盘命令。串口可读不代表已经进入 MaskROM。
