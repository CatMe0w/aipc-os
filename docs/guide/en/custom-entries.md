# Custom boot entries

AIPC OS lets you customize your Linux boot entries. You can change kernel parameters or keep multiple kernel versions on the same SD card.

If you only want to change the default boot entry or the length of the autoboot countdown, you can do so directly on the `Settings` page of the boot menu. See [Getting started with AIPC OS](next-steps.md) for details.

## Creating a custom configuration file

Open the `AIPCBOOT` partition on your SD card and look for `entries.default.ini` in the `aipc-boot` directory. This file contains the default boot entries that come with AIPC OS.

Make a copy of this file in the same directory and name it `entries.ini`. Open `entries.ini` in a text editor to start making changes.

> [!NOTE]
> If `entries.ini` already exists, you can edit it directly.
>
> When you update AIPC OS, `entries.default.ini` is replaced with the default configuration from the new release, while `entries.ini` is left untouched. Don't edit `entries.default.ini` directly.

## Anatomy of a boot entry

Here's the default Linux boot entry as an example:

```ini
[Linux]
type=linux
kernel=/linux/zImage
description=Afterglow 20260929 armv5te, with Linux 7.3.11
cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw
```

Each boot entry begins with a name in square brackets. This is the name you'll see in the boot menu.

| Key | Required | Description |
| --- | --- | --- |
| `type` | Yes | The type of boot entry. Currently, only `linux` is supported. |
| `kernel` | Yes | The path to the Linux kernel image, relative to the root of the `AIPCBOOT` partition. |
| `description` | No | The text displayed when you select this entry. |
| `cmdline` | No | The parameters passed to the Linux kernel at boot. |

You can define multiple boot entries in the same file. They appear on the `Launch` page in the order they're listed in the file.

The configuration file can be up to 4 KB in size and contain up to 8 boot entries.

> [!NOTE]
> The two Windows CE boot entries are built into the AIPC OS boot menu and aren't affected by this configuration file.

## Changing Linux kernel parameters

If you'd like to see fewer log messages while Linux boots, you can add `quiet` to the end of the existing `cmdline`:

```ini
cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw quiet
```

Separate individual parameters with spaces.

Now take a look at the recovery mode entry in the default configuration:

```ini
[Linux (recovery mode)]
type=linux
kernel=/linux/zImage
cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw systemd.unit=rescue.target
```

Notice that recovery mode uses the same kernel image as a normal boot. The only difference is the extra `systemd.unit=rescue.target` parameter, which tells the system to boot into rescue mode.

You can use the same approach to create multiple boot entries for a single kernel, each with a different set of parameters.

## Adding another Linux kernel

If you'd like to try a newer Linux kernel while keeping the version you know works, you can create a separate boot entry for the old kernel.

1. Before updating AIPC OS, open the `linux` directory on the `AIPCBOOT` partition.
2. Make a copy of `zImage` and name it `zImage.old`.
3. Add the following to the end of `entries.ini`:

   ```ini
   [Linux (previous kernel)]
   type=linux
   kernel=/linux/zImage.old
   description=Previous Linux kernel
   cmdline=console=tty0 root=/dev/mmcblk0p2 rootfstype=ext4 rootwait rw
   ```

4. Save the file and follow the instructions in [Updating AIPC OS](updating.md).

The next time you enter the AIPC OS boot menu, select `Linux` to boot the new kernel or `Linux (previous kernel)` to boot the one you kept.

Both entries share the same Afterglow installation on your SD card. Your user accounts, files, and installed software will be the same whichever kernel you choose.

> [!NOTE]
> If you're using a kernel you compiled yourself, make sure it supports the AK7802 platform and has the appropriate device tree blob (DTB) appended to `zImage`.

## Restoring the default boot entries

Delete `entries.ini` from the `aipc-boot` directory or rename it to something else. The next time you boot, AIPC OS will use the default configuration in `entries.default.ini` again.

You can also use this method to restore the default boot entries if any entries go missing or you encounter an `Invalid entry` error after editing the configuration.
