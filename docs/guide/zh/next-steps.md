# 开始使用

恭喜！你的AIPC现在已经可以运行AIPC OS了。

在AIPC OS启动菜单的`Launch`页面中，你可以选择启动Linux、带有自制固件的Windows CE（`Windows CE (CFW)`）或未经修改的原厂Windows CE（`Windows CE (unmodified)`）。

在`Payloads`页面中，你还可以找到随AIPC OS一同提供的其他程序，包括DOOM。

选中要启动的系统或程序，按Enter即可启动。

## 调整启动菜单设置

进入启动菜单的`Settings`页面，使用上下方向键选择要调整的选项，按左右方向键修改。

![Settings页面](../images/settings.png)

- `Default entry`：默认启动的系统。
- `Auto boot after`：自动启动倒计时的时长，默认为15秒。
- `Brightness`：屏幕背光亮度。
- `Theme`：在浅色与深色主题之间切换。

所有设置都会自动保存到SD卡中。

> [!NOTE]
> 自动启动倒计时仅在安装了openNBOOT并通过SD卡开机时生效。通过HaRET或USB进入启动菜单时，设备会一直等待你的操作。

## 接下来做什么？

- [使用Linux](linux.md)：首次登录、连接网络以及配置SSH等。
- [使用Windows CE](wince.md)：了解Windows CE自制固件提供的功能。
- [运行DOOM](doom.md)：在你的AIPC上运行裸机版DOOM。

## 更新与恢复

- [更新AIPC OS](updating.md)：将SD卡上的AIPC OS更新至最新版本。
- [恢复原厂系统](restore-wince.md)：从NAND备份还原，或重新安装原厂Windows CE。

## 进阶使用

- [自定义启动项](custom-entries.md)：修改Linux内核启动参数，或在同一张SD卡上保留多个版本的内核。
- [运行其他裸机程序](payloads.md)：向启动菜单添加其他裸机程序，或了解如何编写自己的程序。
