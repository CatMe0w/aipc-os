# Backing up the NAND

The AIPC has been out of production for many years, and the NAND flash in the remaining units is aging. Even if yours no longer boots, it may still contain valuable data from the original factory installation.

We strongly recommend backing up the NAND before continuing and keeping a copy on another device. This will make it easier to restore the original system later and help preserve a small piece of computing history.

## Navigating the boot menu

You can use the keyboard to do everything in the AIPC OS boot menu.

- In the left sidebar, use the up and down arrow keys to switch between pages. Press Enter (or the right arrow key) to move to the panel on the right.
- In the right panel, use the up and down arrow keys to select an item. Press Enter (or Space) to confirm, or Esc (or the left arrow key) to return to the sidebar.

![The left sidebar and the right panel](../images/tools.png)

While in the boot menu, you can safely remove and reinsert the SD card without turning off your device, as long as no backup or other read or write operation is in progress.

## Making a backup

1. Make sure you're in the AIPC OS boot menu and the SD card is inserted.
2. Press Esc to return to the left sidebar.
3. Select `Tools` and press Enter.
4. Select `Back up NAND` and press Enter.
5. When prompted with `Back up the NAND?`, press the right arrow key to select `Back up`, then press Enter.

   ![The confirmation prompt with Back up selected](../images/back-up-nand.png)

6. Wait for the backup to finish.

> [!WARNING]
> Do not turn off your device or remove the SD card during the backup. If you need to cancel, hold down Esc.

## Checking your backup

Once the backup is complete, a `Backup complete` dialog will appear showing where the backup was saved.

You'll find the backup in the `backup` directory on the `AIPCBOOT` partition of your SD card, with a filename such as `backup_nand-xxxxxxxx-xxxxxxxx.img.lz4`.

Press Enter to close the dialog. Back on the `Tools` page, you should see a new `Restore ...` entry below `Back up NAND`.

> [!NOTE]
> Keep the original filename. AIPC OS uses it to verify the integrity of the backup when restoring it.

If you ever need to restore your system from a backup, see [Restoring the stock firmware](restore-wince.md).

## Next steps

To have your device enter the boot menu automatically at power-on, continue to [Autobooting AIPC OS](autoboot.md).

Otherwise, skip ahead to [Getting started with AIPC OS](next-steps.md).
