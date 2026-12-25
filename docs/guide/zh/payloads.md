# 运行其他裸机程序

除了Linux和Windows CE，AIPC OS还可以直接运行裸机程序（Payload）。

裸机程序自行接管设备的硬件，无需操作系统提供运行环境，随AIPC OS一同提供的[DOOM](doom.md)就是一个这样的例子。

## 添加裸机程序

AIPC OS启动菜单会自动列出SD卡`AIPCBOOT`分区中`aipc-boot/payloads`目录下的文件，无需手动添加启动项。

默认情况下，你可以在这个目录中找到两个程序：

- `doom.elf`：裸机版DOOM。
- `gdbstub.elf`：用于通过USB连接GDB进行调试的程序，主要供开发者使用。

如果你获得了其他适用于AIPC的裸机程序，只需将其复制到这个目录中即可。

## 运行程序

在AIPC OS启动菜单的`Payloads`页面中选中要运行的程序，按Enter。

## 返回启动菜单

裸机程序运行期间，设备由程序本身控制，退出方式也取决于各个程序的实现。

例如，在DOOM中选择`Quit Game`退出游戏后，设备会自动返回AIPC OS启动菜单。

如果程序没有提供退出功能，在确认没有正在进行的读写操作后，可以关机再重新启动设备。

## 开发自己的裸机程序

如果你也想为AIPC编写程序，可以从AIPC OS项目中已有的裸机程序入手。

- [DOOM](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/doom)：了解如何在AIPC上显示图像、读取键盘输入和实现计时。
- [gdbstub](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/gdbstub)：通过USB与电脑上的GDB通信。
- [裸机公共库](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/lib)：AIPC OS中多个裸机程序共用的硬件驱动和基础功能。

有关内存布局、程序加载方式和返回启动菜单的约定，请参阅[开发者文档](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/aipc-boot#payload-abi)。
