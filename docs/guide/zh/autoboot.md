# 自动启动AIPC OS

默认情况下，每次重启设备后都需要通过HaRET或USB进入AIPC OS启动菜单。如果你希望省去这一步，可以安装openNBOOT。这是AIPC OS项目开发的替代引导程序，安装后会取代设备的原厂引导程序。

安装后，设备将根据开机时是否插入SD卡选择启动方式：

- 插入准备好的SD卡，直接进入AIPC OS启动菜单。
- 不插入SD卡，仍可照常启动NAND中的原厂Windows CE。

本步骤为可选项。如果只想尝鲜AIPC OS，或希望完整保留NAND中的原厂数据，可以直接跳过本页，前往[开始使用](next-steps.md)。

## 安装openNBOOT

> [!WARNING]
> 这是首次启动指南中唯一会改写NAND的步骤。
>
> 安装openNBOOT会覆盖NAND中的原厂引导程序（block 0），但不会改动Windows CE系统本身。请确保你已按照上一页的说明[保存原厂固件](backup-nand.md)。

安装前，AIPC OS还会自动将原厂引导程序单独备份到SD卡的`backup`目录中，以便日后卸载openNBOOT。

1. 确认设备已进入AIPC OS启动菜单，且SD卡已插入。
2. 在`Tools`页面中选中`Install openNBOOT`，按Enter。
3. 屏幕弹出`Install openNBOOT?`确认提示后，选择`Install`并按Enter。
4. 等待屏幕弹出`Installation complete`提示，按Enter关闭提示窗口。

## 验证安装结果

保持SD卡插在设备中。按Esc返回左侧导航栏，进入`Power`页面选择`Restart`重启设备。

如果设备直接进入了AIPC OS启动菜单，说明自动启动已生效。

> [!TIP]
> 默认情况下，开机进入启动菜单后，设备会在15秒后自动启动Linux。按下Esc或方向键可取消倒计时。
>
> 你可以在`Settings`页面中更改默认启动项和倒计时时间。

> [!NOTE]
> 现在，SD卡的`backup`目录中应当已有两份备份，分别是完整的NAND备份和原厂引导程序的备份。
>
> 建议将`AIPCBOOT`分区中的整个`backup`目录复制到电脑上妥善保存。请保留备份文件的原始文件名，还原时需要通过文件名校验备份的完整性。

::: details 如何恢复原厂引导程序？

如果日后不再需要自动启动，可以卸载openNBOOT，恢复设备原有的启动方式。

1. 确认原厂引导程序的备份文件仍在SD卡的`backup`目录中。如果目录中有多份不同的引导程序备份，请只保留这台设备对应的一份。
2. 在AIPC OS启动菜单中进入`Tools`页面，选择`Restore original bootloader`。
3. 屏幕弹出`Restore original bootloader?`确认提示后，选择`Restore`。
4. 等待屏幕弹出`Restore complete`提示。

卸载后，你仍然可以通过HaRET或USB进入AIPC OS启动菜单。

:::

## 下一步

继续阅读[开始使用](next-steps.md)。
