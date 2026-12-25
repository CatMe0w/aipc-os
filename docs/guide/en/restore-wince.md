# Restoring the stock firmware

If your device no longer boots into Windows CE or you'd like to restore the original system to an earlier state, you can use the AIPC OS boot menu to restore a NAND backup or reinstall the stock firmware.

Even if you only plan to use stock Windows CE, you can use AIPC OS to flash the firmware without installing the flashing utility that came with the factory firmware package.

> [!WARNING]
> Both restoring a NAND backup and reinstalling the stock firmware will **erase all data on the NAND**.
>
> Before continuing, [back up the NAND](backup-nand.md) and copy the backup to your computer for safekeeping. Even if the original system is damaged, the backup may still contain recoverable data.

## Choosing a recovery method

If you made a NAND backup while your device was still working, we recommend [restoring from that backup](#restoring-from-a-nand-backup) first. This will restore the system, settings, and personal files as they were when you made the backup.

If you don't have such a backup, you can [reinstall the stock firmware](#reinstalling-the-stock-firmware) instead.

> [!NOTE]
> If you made your first NAND backup after your device stopped booting, restoring it is unlikely to fix the original problem. Keep the backup and try reinstalling the stock firmware instead.

::: details Can I use a NAND backup from another device?

Yes, but there are a few things to consider.

- **Hardware revision**: Netbooks from different production runs may look identical but have different hardware. Whenever possible, use a backup from a device with the same hardware revision as yours.
- **NAND capacity**: Both devices must have the same NAND capacity. AIPC OS won't let you restore a backup if the capacities don't match.
- **Bad blocks**: NAND flash may have a few bad blocks straight from the factory, and more can develop over time. This is normal for NAND flash. The locations of bad blocks vary from chip to chip. If any data in the backup would have to be written to a bad block on your device, that data can't be restored.

Before writing to the NAND, AIPC OS automatically checks the capacity and looks for bad block conflicts. However, it can't guarantee that firmware from another device will work with your hardware.

If you have a factory firmware package for your device, we recommend using it instead.

:::

## Restoring from a NAND backup

1. Copy the backup you want to restore to the `backup` directory on the `AIPCBOOT` partition of your SD card. Keep the original filename, which should look something like `backup_nand-xxxxxxxx-xxxxxxxx.img.lz4`.
2. Insert the SD card into your device and enter the AIPC OS boot menu.
3. Go to `Tools` and select the `Restore ...` entry matching your backup's filename.

   ![The Tools page with the backup selected](../images/tools-restore.png)

4. When prompted with `Restore this backup?`, double-check that you've selected the right backup, then select `Restore`.
5. Wait for AIPC OS to verify and restore the backup.
6. When the `Restore complete` dialog appears, press Enter to close it.

### Warnings during verification

Before writing to the NAND, AIPC OS verifies the backup file and checks your device for bad blocks.

- `Checksum mismatch`: The contents of the backup don't match the checksum. This is common with poor-quality SD cards. We recommend canceling the restore, switching to another SD card, and copying the backup from your computer again.
- `File name mismatch`: The filename doesn't match the checksum. This is expected if you've renamed the backup file. AIPC OS can no longer use the filename as an additional integrity check. If you're sure you have the right file, you can select `Restore anyway` to continue.
- `Bad blocks`: Some of the data in the backup would fall on bad blocks on your device and can't be restored. You may see this warning even when restoring a backup from the same device, as new bad blocks can develop as the NAND ages. You can still select `Restore anyway` to continue, but the missing data may prevent Windows CE from booting.

## Reinstalling the stock firmware

Different production runs of the AIPC shipped with different firmware versions. Differences in version numbers often reflect changes in hardware, so newer isn't necessarily better.

We don't yet fully understand how firmware versions correspond to hardware revisions.

If you know which firmware version your device originally shipped with, look for a package with the same version number. If you can't find an exact match, try the closest version you can find.

### Preparing the firmware files

1. Extract the factory firmware package and locate the following three files, usually found in the `nboot` directory:
   - `nboot.bin`
   - `eboot.nb0`
   - `xip.nb0`
2. In some packages, `nboot.bin` may have a name such as `nboot64_ddr_V5.0.bin` or `nboot_ddr_V5.0.bin`. If so, rename it to `nboot.bin`.
3. Create a directory named `factory` at the root of the `AIPCBOOT` partition on your SD card and copy all three files into it.

You don't need any of the other files in the package.

### Installing the firmware

1. Insert the SD card into your device and enter the AIPC OS boot menu.
2. Go to `Tools` and select `Install factory firmware <version>` under `Factory firmware`.

   ![The Tools page with the factory firmware selected](../images/tools-factory.png)

3. Check the firmware version, then select `Install`.
4. Wait for the installation to finish.
5. When the `Installation complete` dialog appears, press Enter to close it.

> [!NOTE]
> Before writing to the NAND, AIPC OS checks the format of the firmware package and whether it supports your device's NAND chip.
>
> If the new firmware appears to be intended for different hardware, you'll see a warning in the confirmation dialog. You can still proceed with the installation, but the new firmware may not boot.

> [!IMPORTANT]
> Reinstalling the stock firmware will also remove openNBOOT if you've previously installed it.
>
> Before restarting your device, we recommend staying on the `Tools` page and [installing openNBOOT](autoboot.md) again.
>
> That way, even if the new firmware fails to boot, you can still access the AIPC OS boot menu with the SD card inserted. You can then try another firmware package or restore a backup without having to short the holes on the motherboard again.
