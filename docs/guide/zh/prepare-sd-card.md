# 准备SD卡

AIPC OS的引导程序和系统文件均存放在SD卡上。除非你选择在后续步骤中配置自动启动，否则整个过程不会修改设备中的原厂固件。

无论你的设备能否正常进入Windows CE，准备SD卡的步骤都是相同的。

## 你需要准备些啥？

- 一张容量不小于4 GB的SD卡（或搭配SD卡套的microSD卡）
- 一台带读卡器的电脑（Windows、macOS或Linux）
- 最新版本的`aipc-os-sdcard.img.xz`，可从[GitHub Releases](https://github.com/CatMe0w/aipc-os/releases/latest)下载

> [!NOTE]
> 发布页面中同时提供的`aipc-os-update.zip`用于更新已有的AIPC OS系统，首次安装请下载`aipc-os-sdcard.img.xz`。

## 写入镜像

> [!WARNING]
> 写入镜像会清空SD卡上的全部原有数据，请事先备份需要保留的文件。

### Windows与macOS（使用Etcher）

[Etcher](https://etcher.balena.io/)支持直接写入`.img.xz`格式的压缩镜像，无需手动解压。

1. 将SD卡插入电脑读卡器。
2. 打开Etcher，选择下载好的`aipc-os-sdcard.img.xz`。
3. 在目标设备列表中选中SD卡。
4. 开始写入，等待写入与校验完成。

> [!WARNING]
> 写入完成后，Windows可能会提示“格式化磁盘”，这是正常现象，Windows无法识别其中的Linux分区。
>
> 请直接点击取消，切勿格式化。

### Linux与macOS（使用`dd`）

如果你习惯使用命令行，也可以使用`dd`写入镜像。

#### Linux

使用`lsblk`查看磁盘列表，确认SD卡对应的设备路径。如果系统自动挂载了SD卡上的分区，请先卸载这些分区。

将下方的`/dev/sdX`替换为SD卡的实际设备路径。写入目标应为整张SD卡（如`/dev/sdb`），而非其中的某个分区（如`/dev/sdb1`）。

```sh
xz -dc aipc-os-sdcard.img.xz | sudo dd of=/dev/sdX bs=4M status=progress conv=fsync
```

#### macOS

使用`diskutil list`查看磁盘列表，确认SD卡对应的磁盘编号。

将下方的`diskN`替换为实际的磁盘编号（如`disk4`）。

```sh
diskutil unmountDisk /dev/diskN
xz -dc aipc-os-sdcard.img.xz | sudo dd of=/dev/rdiskN bs=4m
diskutil eject /dev/diskN
```

写入过程中，`dd`默认不会显示进度。按下Control + T可以查看当前进度。

## 确认写入结果

重新插拔SD卡。正常情况下，电脑应能识别到一个名为`AIPCBOOT`的分区。

确认无误后，安全弹出SD卡。

> [!NOTE]
> 如果你发现SD卡的容量变小了，不必担心。
>
> 为了兼容容量较小的SD卡，镜像中只划分了1 GB的启动分区和2 GB的Linux根分区。首次启动Linux时，根分区会自动扩展，利用SD卡上的剩余空间。

## 下一步

SD卡准备就绪，接下来请根据设备当前的状态选择启动方式：

- 如果设备可以正常进入Windows CE，继续阅读[通过HaRET启动](boot-haret.md)（推荐）。
- 如果设备已无法进入Windows CE，继续阅读[通过USB启动](boot-usb.md)。
