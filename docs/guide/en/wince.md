# Using Windows CE

Alongside Linux, you can still run the original copy of Windows CE that shipped with your device.

AIPC OS provides custom firmware (CFW) for Windows CE that can work around some boot issues caused by aging hardware. It also offers a few extra features.

Each time you boot Windows CE with CFW enabled, AIPC OS patches the stock firmware in memory. These changes are never written to the NAND, so you can always choose to boot Windows CE without any modifications.

::: details How does WinCE CFW work?

As Windows CE boots, AIPC OS loads the stock firmware into memory, locates the code that needs patching, applies the patches, and hands control back to Windows CE.

The design draws inspiration from the iOS jailbreak [checkra1n](https://checkra.in/). The pattern matching code and the on-screen console also come from checkra1n's [pongoOS](https://github.com/checkra1n/PongoOS).

:::

## Booting Windows CE

On the `Launch` page of the AIPC OS boot menu, you'll find two Windows CE boot entries:

- `Windows CE (CFW)`: Boot with custom firmware enabled. We recommend this option for most users.
- `Windows CE (unmodified)`: Boot stock Windows CE directly from the NAND without applying any patches.

Select the entry you want to use and press Enter.

> [!NOTE]
> If you select `Windows CE (unmodified)` or disable `Power hold` in the CFW settings, you may see a `Hold the power key` prompt.
>
> If so, hold down the power key until the Windows CE boot screen appears, then release it.

## Configuring custom firmware

In most cases, you can leave the default settings as they are.

To adjust the CFW settings, go to `WinCE CFW` in the AIPC OS boot menu. Use the up and down arrow keys to select a feature and press Enter to turn it on or off.

![The WinCE CFW page](../images/wince-cfw.png)

Your settings are saved to the SD card automatically.

### Fixes

- **`Power hold`** (on by default): Keeps the device powered on while Windows CE boots, so you don't have to hold down the power key.
- **`Skip battery check`** (on by default): Skips the stock bootloader's low battery check. This can prevent the device from shutting down immediately after power-on due to an aging battery or an incorrect battery reading.
- **`RTC stall fix`** (off by default): Works around a boot hang caused by a faulty real-time clock (RTC).

> [!TIP]
> If Windows CE consistently gets stuck at `BackLight Initializing... OK` and never reaches the desktop, try enabling `RTC stall fix`.
>
> If your device boots normally, there's no need to enable this option.

### Extras

- **`Diagnostics`** (off by default): Displays live diagnostic information, including interrupt activity, in the upper-right corner of the screen. Intended primarily for developers.
- **`EBOOT menu`** (off by default): Enables the hidden EBOOT maintenance menu in the stock firmware.

> [!WARNING]
> The EBOOT maintenance menu includes factory tools for erasing partitions, rewriting the partition table, and testing the entire NAND. Some of these operations will erase data on the NAND.
>
> If you'd like to explore this menu, make sure you [back up the NAND](backup-nand.md) first.

## Troubleshooting

### `Failed to patch EBOOT` at startup

There are differences between versions of the stock firmware, and some CFW features may be incompatible with yours.

If the error message names a specific CFW component, try disabling it on the `WinCE CFW` page and booting Windows CE again.

You can also select `Windows CE (unmodified)` to skip all patches.

### Neither boot entry works

While custom firmware can work around some hardware faults, it still relies on the original system stored in the NAND.

If the original system itself is damaged, see [Restoring the stock firmware](restore-wince.md) for instructions on restoring a NAND backup or reinstalling the stock firmware.
