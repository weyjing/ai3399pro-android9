# 固件版本与校验

[GitHub Releases](https://github.com/weyjing/ai3399pro-android9/releases) 提供 AI3399Pro Android 9.0 HDMI 整包。下表按构建时间倒序排列。点击版本查看改动、SDK 提交和验证记录，下载以 Releases 中可见的附件为准。

| 版本 | 类型 | 主要变化 | 离线核验 | 实机验证范围 |
|---|---|---|---|---|
| [v2026.12.20-194543](v2026.12.20-194543/README.md) | 预发布 | [相对原厂的 29 项改动](../docs/changes.md) | 通过 | [保留数据升级、MaskROM 修复及重启通过](v2026.12.20-194543/README.md)，未测全新安装 |

## 下载与校验

从同一条 Release 下载完整的 `.img` 和 `SHA256SUMS`，放在同一目录，保留原文件名。先核对下载的清单与对应版本目录中的清单一致。第三方镜像和摘要可能被同时替换，请使用可信来源。

在仓库根目录运行以下命令，将路径换成下载的整包。工具按原文件名查找本仓库记录的版本，检查 RKFW 文件头和完整 SHA-256。成功会输出 `OK`、摘要和文件名。

```bash
python3 tools/verify-firmware.py ~/Downloads/update-ai-rk3399pro-android9.0-hdmi-20261220-194543.img
```

如果本地仓库尚无该版本，先更新仓库。也可在下载目录运行 Linux 的 `sha256sum -c SHA256SUMS` 或 macOS 的 `shasum -a 256 -c SHA256SUMS`。Windows 用户可在 PowerShell 运行 `Get-FileHash .\update-*.img -Algorithm SHA256`，与同版清单逐项比对。

本页的 SHA-256 用于下载整包。写入完成后需按[刷后校验指南](../docs/validation.md)将板端读回值与同版本展开镜像比对。

校验失败、版本不明或板型不匹配时请停止。校验通过只能确认内容与清单一致。回退时请取回旧版完整镜像和对应清单，备份数据并核对分区布局，避免混刷不同版本的分区。

## 版本记录

标签按镜像文件名中的构建时间命名，格式为 `vYYYY.MM.DD-HHMMSS`。每次构建使用独立目录，保留旧版清单和说明。镜像只放入 Release 附件。若镜像内容发生变化，分配新版本并说明原因。报告回归时请附上正常版本和异常版本的标签。
