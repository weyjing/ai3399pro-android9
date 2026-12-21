# 板型、接口与配套工具

仅适用于源创 AI3399Pro 的 Android 9.0 HDMI 配置。先从板厂配套资料中找到以下原件，核对电路板丝印、硬件版本和正反面布局。首页展示厂商正反面标识图的缩略版，图片权利归原权利人所有。其余厂商附件请从板厂获取。

| 用途 | 厂商文件或目录 | 核对重点 |
|---|---|---|
| 板型 | `Ai3399pro-硬件规格书_20181106.pdf`、`RK3399pro正面标识图.png`、`RK3399pro反面标识图.png` | 电源要求、HDMI 输出、OTG 数据口 |
| 接线 | `ai3399pro-20191204 接口原理图.pdf` | 引脚、电平和地线，区分主控与 NPU |
| 系统 | `rk3399pro-Android9-使用指导文档-20210914.pdf` | Android 9 产品配置 |
| Windows 驱动 | `DriverAssitant_v4.5.zip` | 安装后检查设备识别状态 |
| Windows 升级 | Android9 目录的 `AndroidTool_Release_v2.65` 和 `Android开发工具手册_v1.2.pdf` | 选择 3399pro Android 9 版本 |
| 恢复 | `RK镜像烧写说明及异常问题分析.pdf`、`手动进入MASKROM操作.pdf` | 仅使用 AI3399PRO 对应图示 |
| NPU | `RK3399PRO_NPU上电启动.pdf` | 独立处理器的启动阶段 |

主控 CP2102 串口为 115200 8N1，独立 NPU 串口为 1500000 8N1。串口用于观察启动日志，OTG 数据口用于 USB 调试与升级。先确认电脑能稳定接收日志，再按[刷机指南](../docs/flash.md)准备恢复环境。
