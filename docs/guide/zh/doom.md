# 运行DOOM

AIPC OS随附了一个裸机版DOOM。它直接运行在AIPC的硬件上，无需启动Linux或Windows CE。

SD卡镜像中包含的是DOOM共享版（Shareware），可以免费游玩第一章《Knee-Deep in the Dead》。

::: details 什么是裸机版DOOM？

按照常识，在一台电脑上运行游戏，需要先进入操作系统。

而这个版本的DOOM直接接管AIPC的硬件，自行处理屏幕显示、键盘输入和计时等工作。游戏运行期间，Linux和Windows CE都不存在。

这个移植版本基于[doomgeneric](https://github.com/ozkl/doomgeneric)开发。

:::

## 启动游戏

在AIPC OS启动菜单的`Payloads`页面中选中`doom.elf`，按Enter启动游戏。

> [!NOTE]
> 由于裸机版DOOM没有文件系统支持，目前无法保存游戏进度。

## 按键说明

| 操作 | 按键 |
| --- | --- |
| 前进与后退 | ↑ ↓ |
| 左右转向 | ← → |
| 开火 | 左Ctrl或右Ctrl |
| 开门与交互 | 空格键 |
| 奔跑 | 按住Shift |
| 左右平移 | 按住Alt并按←或→ |
| 切换武器 | 数字键1至7 |
| 查看地图 | Tab |
| 打开菜单与暂停 | Esc |

## 退出游戏

按Esc打开游戏菜单，选择`Quit Game`，按Y确认退出。

退出游戏后，设备会自动返回AIPC OS启动菜单。
