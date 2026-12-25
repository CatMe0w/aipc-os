# 自定义启动项

AIPC OS允许你自定义启动菜单中的Linux启动项。你可以修改Linux内核的启动参数，也可以在同一张SD卡上放置多个版本的Linux内核。

如果只是想更改默认启动项或自动启动倒计时的时长，可以直接在启动菜单的`Settings`页面中调整，详见[开始使用](next-steps.md)。

## 创建自定义配置文件

打开SD卡的`AIPCBOOT`分区，在`aipc-boot`目录下可以找到`entries.default.ini`文件，其中包含了AIPC OS提供的默认启动项。

将这个文件复制一份，放在同一目录下，命名为`entries.ini`。使用文本编辑器打开新建的`entries.ini`，即可开始编辑。

> [!NOTE]
> 如果已经存在`entries.ini`，直接编辑该文件即可。
>
> 更新AIPC OS时，`entries.default.ini`会被替换为新版本提供的默认配置，而`entries.ini`会保留。请勿直接修改`entries.default.ini`。

## 启动项的结构

以默认的Linux启动项为例：

```ini
[Linux]
type=linux
kernel=/linux/zImage
description=Afterglow 20260929 armv5te, with Linux 7.3.11
cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw
```

每个启动项以一对方括号开头，括号内的名称即为启动菜单中显示的名称。

| 配置项 | 必需 | 说明 |
| --- | --- | --- |
| `type` | 是 | 启动项的类型，目前仅支持`linux` |
| `kernel` | 是 | Linux内核文件的路径，相对于`AIPCBOOT`分区的根目录 |
| `description` | 否 | 选中该启动项时显示的说明文字 |
| `cmdline` | 否 | 传递给Linux内核的启动参数 |

你可以在同一个文件中定义多个启动项，它们会按照配置文件中的顺序显示在`Launch`页面中。

配置文件的大小不能超过4 KB，最多可以包含8个启动项。

> [!NOTE]
> Windows CE的两个启动项由AIPC OS启动菜单提供，不受此配置文件的影响。

## 修改Linux内核启动参数

如果你希望在启动Linux时减少屏幕上显示的日志，可以在原有的`cmdline`末尾加上`quiet`：

```ini
cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw quiet
```

各个启动参数之间以空格分隔。

再来看看默认配置中的恢复模式启动项：

```ini
[Linux (recovery mode)]
type=linux
kernel=/linux/zImage
cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw systemd.unit=rescue.target
```

可以发现，恢复模式与正常启动使用的是同一个内核文件，只是多了一个`systemd.unit=rescue.target`参数，使系统启动后进入救援模式。

你也可以参照这种方式，为同一个内核创建多个使用不同启动参数的启动项。

## 添加其他版本的Linux内核

如果你希望尝试新版本的Linux内核，同时保留当前能够正常工作的版本，可以为旧内核单独添加一个启动项。

1. 在更新AIPC OS之前，打开`AIPCBOOT`分区的`linux`目录。
2. 将其中的`zImage`复制一份，命名为`zImage.old`。
3. 在`entries.ini`末尾添加以下内容：

   ```ini
   [Linux (previous kernel)]
   type=linux
   kernel=/linux/zImage.old
   description=Previous Linux kernel
   cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw
   ```

4. 保存文件，按照[更新AIPC OS](updating.md)中的说明进行更新。

下次进入AIPC OS启动菜单时，选择`Linux`即可启动新内核，选择`Linux (previous kernel)`则会启动之前保留的内核。

这两个启动项共用SD卡上的同一套星霞OS系统，你的用户账户、文件和已安装的软件也都是相同的。

> [!NOTE]
> 如果你使用的是自行编译的内核，请确保内核支持AK7802平台，并已在`zImage`末尾附加对应的设备树（DTB）。

## 恢复默认启动项

删除`aipc-boot`目录下的`entries.ini`，或将其重命名为其他文件名。下次启动时，AIPC OS便会重新使用`entries.default.ini`中的默认配置。

如果修改配置后出现启动项缺失或`Invalid entry`等问题，也可以通过这种方式恢复默认启动项。
