# Autobooting AIPC OS

By default, you need to use HaRET or USB to enter the AIPC OS boot menu after every restart. To skip this step, you can install openNBOOT, a replacement bootloader developed by the AIPC OS project.

With openNBOOT installed, your device checks for an SD card at power-on:

- With your AIPC OS SD card inserted, it takes you directly to the boot menu.
- Without an SD card, it boots stock Windows CE from the NAND as usual.

This step is optional. If you just want to try out AIPC OS or would prefer to leave the original contents of the NAND intact, you can skip this page and go straight to [Getting started with AIPC OS](next-steps.md).

## Installing openNBOOT

> [!WARNING]
> This is the only step in the first boot guide that writes to the NAND.
>
> Installing openNBOOT overwrites the original bootloader in block 0 of the NAND, but leaves Windows CE itself untouched. Make sure you've [backed up the NAND](backup-nand.md) as described on the previous page.

Before installing openNBOOT, AIPC OS also saves a separate copy of the original bootloader in the `backup` directory on your SD card, so you can uninstall openNBOOT later.

1. Make sure you're in the AIPC OS boot menu and the SD card is inserted.
2. On the `Tools` page, select `Install openNBOOT` and press Enter.
3. When prompted with `Install openNBOOT?`, select `Install` and press Enter.
4. Wait for the `Installation complete` dialog to appear, then press Enter to close it.

## Checking the installation

Leave the SD card inserted. Press Esc to return to the left sidebar, go to `Power`, and select `Restart` to restart your device.

If your device boots directly into the AIPC OS boot menu, autoboot is working.

> [!TIP]
> By default, the boot menu automatically starts Linux after 15 seconds. Press Esc or any arrow key to cancel the countdown.
>
> You can change the default boot entry and the length of the countdown on the `Settings` page.

> [!NOTE]
> The `backup` directory on your SD card should now contain two backups: a full NAND backup and a backup of the original bootloader.
>
> We recommend copying the entire `backup` directory from the `AIPCBOOT` partition to your computer for safekeeping. Keep the original filenames. AIPC OS uses them to verify the integrity of the backups when restoring them.

::: details How do I restore the original bootloader?

If you no longer need autoboot, you can uninstall openNBOOT to restore the original boot behavior.

1. Make sure the original bootloader backup is still in the `backup` directory on your SD card. If the directory contains several different bootloader backups, keep only the one from this device.
2. In the AIPC OS boot menu, go to `Tools` and select `Restore original bootloader`.
3. When prompted with `Restore original bootloader?`, select `Restore`.
4. Wait for the `Restore complete` dialog to appear.

You can still enter the AIPC OS boot menu using HaRET or USB after uninstalling openNBOOT.

:::

## Next steps

Continue to [Getting started with AIPC OS](next-steps.md).
