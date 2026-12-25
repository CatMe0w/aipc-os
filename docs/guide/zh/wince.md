# 使用Windows CE

除了Linux，你仍然可以在AIPC上使用它出厂时搭载的Windows CE。

AIPC OS为Windows CE提供了自制固件（Custom Firmware，简称CFW），可以绕过部分因硬件老化引起的启动故障，也提供了一些额外的功能。

每次启动时，AIPC OS都会在内存中修补原厂固件。这些修改不会写入NAND，你随时可以选择启动未经修改的Windows CE。

::: details WinCE CFW是如何工作的？

AIPC OS在Windows CE启动时，将原厂固件加载到内存中，寻找需要修改的代码并进行修补，随后将控制权交还给Windows CE。

这套机制借鉴了iOS越狱工具[checkra1n](https://checkra.in/)的设计，其中的特征匹配逻辑和屏幕控制台也来自checkra1n的[pongoOS](https://github.com/checkra1n/PongoOS)。

:::

## 启动Windows CE

在AIPC OS启动菜单的`Launch`页面中，可以看到两个Windows CE启动项：

- `Windows CE (CFW)`：启用自制固件。大多数情况下推荐使用。
- `Windows CE (unmodified)`：不做任何修补，直接启动NAND中的原厂Windows CE。

选中要使用的启动项，按Enter即可启动。

> [!NOTE]
> 如果你选择了`Windows CE (unmodified)`，或在CFW设置中关闭了`Power hold`，屏幕上可能会出现`Hold the power key`提示。
>
> 此时请按住电源键，直到出现Windows CE启动画面后再松开。

## 配置自制固件

通常情况下，保留默认设置即可。

如果需要调整CFW的功能，进入AIPC OS启动菜单的`WinCE CFW`页面。使用上下方向键选择条目，按Enter开启或关闭对应的功能。

![WinCE CFW页面](../images/wince-cfw.png)

所有设置都会自动保存到SD卡中。

### 修复项（`Fixes`）

- **`Power hold`**（默认开启）：在Windows CE启动期间维持供电，无需一直按住电源键。
- **`Skip battery check`**（默认开启）：跳过原厂引导程序的低电量检查，避免因电池老化或电量读数异常导致设备开机后立即关机。
- **`RTC stall fix`**（默认关闭）：绕过实时时钟（RTC）故障引起的启动卡死问题。

> [!TIP]
> 如果你的Windows CE每次启动都会停留在`BackLight Initializing... OK`画面，无法进入桌面，请尝试开启`RTC stall fix`。
>
> 如果设备能够正常启动，则无需开启此项。

### 附加功能（`Extras`）

- **`Diagnostics`**（默认关闭）：在屏幕右上角实时显示中断等诊断信息，主要供开发者使用。
- **`EBOOT menu`**（默认关闭）：启用原厂固件中隐藏的EBOOT维护菜单。

> [!WARNING]
> EBOOT维护菜单中包含擦除分区、重写分区表、全盘NAND测试等工厂维护功能，部分操作会清除NAND中的数据。
>
> 如果你希望探索这个菜单，请务必事先[保存原厂固件](backup-nand.md)。

## 常见问题

### 启动时提示`Failed to patch EBOOT`

不同版本的原厂固件之间存在一些差异，部分CFW功能可能与你的固件版本不兼容。

如果错误提示中指出了具体的CFW组件，可以尝试在`WinCE CFW`页面中关闭对应的功能，然后重新启动Windows CE。

你也可以直接选择`Windows CE (unmodified)`，跳过所有修补。

### 两种启动方式都无法进入Windows CE

自制固件可以绕过部分硬件故障，但仍然依赖NAND中的原厂系统。

如果原厂系统本身已经损坏，请参阅[恢复原厂系统](restore-wince.md)，尝试还原NAND备份或重新安装原厂固件。
