# 确认设备

AIPC OS适用于搭载安凯（Anyka）AK7802芯片的设备。

2009年前后，许多7英寸Windows CE上网本采用了相同的模具，内部的硬件却变化多端。即使是同一品牌的不同批次，也可能混用AK7802、WM8505或其他芯片。仅凭外观、机身标签或品牌名称无法确认兼容性。

在开始之前，需要先确认设备的处理器型号。

## 在Windows CE中确认芯片

1. 开机，进入Windows CE桌面。
2. 依次打开“开始”>“设置”>“控制面板”>“系统”（英文系统为`Start > Settings > Control Panel > System`）。
3. 在“常规”（`General`）页面查看“处理器”（`Processor`）一栏：
   - 包含`AKARM`、`AKCHIP`或`AK7802`（例如`AKARM, ARM920-AKCHIP`、`AKARM, ARM926-AKCHIP`、`ARM926-AK7802`）：设备搭载AK7802，支持AIPC OS，可以继续下一步。
   - 显示`WM8505`、VIA或WonderMedia相关型号：设备搭载WonderMedia WM8505，请参阅下方说明。
   - 显示其他处理器：我们目前还无法确认你的设备是否兼容AIPC OS。请暂时不要继续操作。

> [!TIP]
> **如果你的设备搭载了WM8505**
>
> AIPC OS不支持这款处理器。不过，这些与AIPC同时代的上网本也有自己的Linux发行版：[WMT OS](https://wmt-os.org/)。

## 如果设备已无法进入Windows CE

目前尚无可靠的免拆机识别方法。如需拆机确认芯片型号，可参考[这个视频](https://www.youtube.com/watch?v=Oewc4Zi_t5E)。

如果已确认设备搭载AK7802，即使原厂系统已经损坏，你仍然可以使用AIPC OS。请继续操作，并在后续步骤中选择USB启动方式。

## 已知机型参考

国内常见的“AIPC”以及“买无线网卡送笔记本电脑”等仅属于当年电视购物广告的宣传名称，实际售出的设备通常没有任何品牌标识。此外，以下国内外型号与代工编号也曾用于搭载AK7802的设备：

- 卓尼斯（Zenithink）ZT-N670
- Disgo 3000（Disgo Net Browser 3000）
- Augen E-Go OE-A736（仅限该子型号）
- CnM Book / CnM Book Silver（CNMB/7S/E2）
- Jay-tech Mini-Netbook（仅早期Windows CE 5.0批次）
- Sylvania Netbook（仅少数批次，大多数为WM8505）
- FirstView PC703（不含PC-706）
- 其他常见出口及贴牌型号：EPC-702、GCX-L-001、7" WiFi SmartBook、VNet Netbook

该列表仅供参考，最终仍必须以系统内显示的型号或拆机确认为准。

选购或鉴别二手设备时，标称248 MHz至266 MHz的主频，以及配套资料或刷机工具中出现`anyka`字样，也可作为辅助线索。

## 下一步

确认设备搭载AK7802后，继续阅读[准备SD卡](prepare-sd-card.md)。
