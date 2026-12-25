# 通过USB启动

即使你的AIPC已经无法进入Windows CE，甚至开机后屏幕没有任何显示，你仍然有机会借助AIPC OS复活它。

AK7802芯片内部固化了一段引导程序（BootROM），可以通过USB从另一台电脑加载并运行程序。这一功能不依赖NAND闪存中的任何数据。只要硬件仍然正常，即使原厂引导程序已经损坏，你也可以通过USB启动设备。

## 你需要准备些啥？

- 已写入AIPC OS镜像的SD卡
- 一台运行Windows或Linux的电脑
- 一根USB-A公对公数据线
- 金属镊子或导线（用于短接主板上的两个焊孔）
- 在电脑上安装[uv](https://docs.astral.sh/uv/getting-started/installation/)

由于AK7802的USB启动模式存在兼容性问题，macOS无法正常识别设备。

> [!NOTE]
> 如果你的电脑只有USB-C接口，请先通过扩展坞或转接头引出USB-A接口，再连接AIPC。
>
> 受USB-C协议限制，直接使用普通的USB-A转USB-C手机数据线连接AIPC与电脑，电脑将无法识别设备。

## 配置电脑

首次使用USB启动功能时，需要在电脑上进行一些准备工作。以后使用同一台电脑时，可以跳过本节。

### Windows

下载并运行[Zadig](https://zadig.akeo.ie/)，在菜单栏中勾选`Options` > `List All Devices`。

暂时保持Zadig窗口打开，待设备连接后再安装驱动。

### Linux

1. 创建`/etc/udev/rules.d/99-ak7802.rules`文件，写入以下内容：

   ```udev
   SUBSYSTEM=="usb", ATTRS{idVendor}=="0471", ATTRS{idProduct}=="0666", MODE="0666", TAG+="uaccess"
   ```

2. 重新加载udev规则：

   ```sh
   sudo udevadm control --reload-rules
   ```

## 进入USB启动模式

1. 将准备好的SD卡插入设备的SD卡槽。
2. 关闭设备，拔下电源适配器。
3. 打开机身底部的电池盖，取下电池（如有）。
4. 在电池仓中部露出的主板上，找到旁边印有`DL_JUMP`字样的两个焊孔。

   ![电池仓中DL_JUMP的位置](../images/dl-jump.webp)

   ![DL_JUMP焊孔特写](../images/dl-jump-closeup.webp)

5. 使用金属镊子或导线，同时接触两个焊孔的金属部分，将它们短接。
6. 保持短接状态，将USB数据线的一端插入设备**背面**的USB接口，另一端连接电脑。
7. 电脑检测到新USB设备后，即可解除短接。

> [!WARNING]
> 请务必使用机身背面的USB接口，切勿使用机身右侧的两个USB接口。

此时设备由USB供电，无需连接电源适配器。请保持USB数据线连接。

## 安装驱动（仅限Windows）

如果你使用的是Linux，或此前已经在这台电脑上安装过驱动，可以跳过本节。

1. 在Zadig的设备下拉列表中找到USB ID为`0471 0666`的设备。
2. 确认USB ID无误后，在右侧选择`WinUSB`。
3. 点击`Install Driver`（或`Replace Driver`），等待驱动安装完成。

## 进入AIPC OS启动菜单

在电脑上打开终端，执行以下命令：

```sh
uvx opennboot run
```

这条命令会通过USB将openNBOOT加载到设备的内存中运行，不会修改NAND中的任何数据。openNBOOT是AIPC OS项目开发的替代引导程序。

当终端显示`openNBOOT started.`时，设备应当随即进入**AIPC OS启动菜单**。

![AIPC OS启动菜单](../images/launch.png)

## 下一步

进入AIPC OS启动菜单后，继续阅读[保存原厂固件](backup-nand.md)。
