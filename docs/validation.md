# 刷后校验与实机验收

**先核对下载文件，再核对写入内容。** `SHA256SUMS` 记录整个 update 文件的摘要，不能直接拿来比对板上 system。每次验收记录版本、板型、写入模式、实际改写的分区及测试范围。

## 1. 确定比较对象

| 检查对象 | 比较基准 | 通过条件 |
|---|---|---|
| 下载的 `.img` | 同版 [SHA256SUMS](../firmware/README.md) | 文件名、长度和完整摘要一致 |
| system、vendor | 同版 sparse 展开后的原始镜像 | 镜像与分区大小相同，整分区摘要一致 |
| boot、recovery 等短镜像 | 写入时使用的裸镜像 | 只读回镜像覆盖的字节数，长度与摘要一致 |
| OEM 等可写文件系统 | 原镜像及刷后回读 | 逐一解释差异，不能仅因可写就忽略不符 |

[首版实测记录与八个参考摘要](../firmware/v2026.12.20-194543/README.md)仅适用于该版。自行构建或使用其他版本时，请使用对应版本展开后的裸镜像作为比较基准。在 macOS 的展开目录执行以下命令，Linux 也可用 `sha256sum`。

```bash
wc -c system.raw vendor.raw oem.raw
shasum -a 256 system.raw vendor.raw oem.raw
```

## 2. 从板端读回

以下示例针对测试版 Android 9，需已授权 USB ADB 且具备读取块设备的权限。将 SERIAL 替换为实际序列号。设备身份不符、权限不足或读取报错时停止，结果记为未验证。不要为此开启网络 ADB。

```bash
adb devices -l
adb -s SERIAL shell getprop ro.product.device
adb -s SERIAL shell getprop ro.build.fingerprint
adb -s SERIAL shell getprop sys.boot_completed
adb -s SERIAL shell 'su 0 blockdev --getsize64 /dev/block/by-name/system'
adb -s SERIAL shell 'su 0 blockdev --getsize64 /dev/block/by-name/vendor'
adb -s SERIAL shell 'su 0 sha256sum /dev/block/by-name/system'
adb -s SERIAL shell 'su 0 sha256sum /dev/block/by-name/vendor'
```

首版在实测布局下预期 system 为 2684354560 字节、vendor 为 536870912 字节。两条摘要均须完整匹配。桌面未出现但 ADB 已可用时，也可先读取摘要排查启动故障。

以首版 boot 为例，在 macOS 或 Linux 新建的空目录中只读回前 20406272 字节。先确认命令成功和文件长度，再比较摘要。其他短镜像按各自长度处理。使用 `shell -T` 禁用伪终端，避免文本处理影响二进制数据。

```bash
adb -s SERIAL shell -T 'su 0 head -c 20406272 /dev/block/by-name/boot' > boot.readback
wc -c boot.readback
shasum -a 256 boot.readback
```

## 3. 摘要不符时定位差异

- **先排除比较错误。** 核对版本、目标设备、分区长度、sparse 展开和末尾对齐。如果维护工具读回全为 `0xCC`，改用上面的板端读取方式。
- **确定异常范围。** 在本机预留空间，用下例下载只读分区副本。确认字节数后，按 8 MiB 对齐比较。输出是从 0 开始的区间编号，不能直接当作刷写地址。
- **保留原始证据。** 记录首次和重启后的摘要。只在分区布局、备份和目标范围均已核实的情况下按板厂说明恢复。恢复后须重新计算整个 system 的摘要，不能只抽查曾经报错的库。

```bash
adb -s SERIAL shell -T 'su 0 cat /dev/block/by-name/system' > system.readback
```

将以下内容保存为 `compare.py`，在两份文件所在目录执行 `python3 compare.py`。运行前确认 ADB 读取成功。分区副本和设备日志保留在本地，不要提交到公开仓库。

```python
from pathlib import Path

src, dst = Path("system.raw"), Path("system.readback")
if not src.stat().st_size or src.stat().st_size != dst.stat().st_size:
    raise SystemExit("Invalid image or readback length")
size = 8 * 1024 * 1024
bad = []
with src.open("rb") as original, dst.open("rb") as device:
    for i, data in enumerate(iter(lambda: original.read(size), b"")):
        if data != device.read(len(data)):
            bad.append(i)
print("Different 8 MiB blocks:", bad)
raise SystemExit(1 if bad else 0)
```

**OEM 的特殊情况。** 可写 ext4 文件系统挂载后可能更新超级块。首版两次启动后的 OEM 差异仅在首个 4096 字节内的 8 个字节。复核时用板端首块和原镜像其余部分拼接计算摘要，确认与板端全量摘要一致，再检查首块内每个变化字段的含义。其他位置有差异或字段无法解释时，保持未通过状态。

## 4. 启动、应用和重启

在仓库根目录运行 `tools/inspect-device.sh SERIAL`，检查 API 28、启动完成和无 TCP 5555 监听。检查桌面、HDMI 实际时序、网络和后台服务。保留数据升级时，刷前和刷后分别保存以下命令的输出，逐包核对。

```bash
adb -s SERIAL shell pm list packages -3 --show-versioncode
adb -s SERIAL shell pm path PACKAGE_NAME
adb -s SERIAL shell sha256sum APK_PATH
adb -s SERIAL shell cat /proc/sys/kernel/random/boot_id
```

将 PACKAGE_NAME 和 APK_PATH 分别替换为包名和 `pm path` 返回的每个路径（去掉 `package:`）。逐一核对 base APK 与所有分包。比较 `dumpsys package PACKAGE_NAME` 中机主用户的安装状态、启用状态和数据目录 inode。包和目录一致仍需单独验证应用功能与登录状态。

在允许中断服务时重启，确认启动 ID 改变，再重复分区摘要和应用检查。清空安装、保留数据升级、普通重启和断电冷启动应分别登记。

## 5. 每版验收清单

每个版本单独记录验收结果，见[版本索引](../firmware/README.md)。离线解包和实机测试分别记录，不继承上一版的通过结论。每次测试记录板卡版本、镜像摘要、外设、输入条件、持续时间和实际结果。无法执行的项目注明原因。

- [ ] 按[镜像记录](../firmware/README.md)核对摘要。备份数据，备齐同板恢复镜像、驱动与 Loader。
- [ ] 记录实际写入范围并完成读回校验，分别记录首次启动、断电冷启动和热重启。
- [ ] 按[调试手册](debug.md)核对版本、USB 授权、启动完成标志和 TCP 5555 监听，重启后重复检查。
- [ ] 用支持目标时序的显示器核对 HDMI 输出和逻辑密度。对照截图、窗口弹出和连续鼠标移动时的画面与欠载计数。
- [ ] 核对双声道音频、风扇、温度和看门狗，监测持续负载下的稳定性。
- [ ] 对比主控和 NPU 实际内存频率，重复固定输入推理，记录耗时与结果差异。
- [ ] 检查蓝牙输入重连、IPv6 路由撤回后的 IPv4 连通性，以及相机拔出和原端口重插。
- [ ] 在可清空的测试板上演练恢复，复查启动、显示及 USB。未完成恢复验证时保留未通过状态。

首版逐项判据见[29 项改动](changes.md)。公开反馈只附脱敏后的最小复现信息。
