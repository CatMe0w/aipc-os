# Preparing the SD card

The AIPC OS bootloader and system files are stored on the SD card. Unless you choose to set up autoboot later in this guide, the original firmware on your device will remain untouched.

The steps for preparing the SD card are the same whether or not your device can still boot into Windows CE.

## What you need

- An SD card with at least 4 GB of storage (or a microSD card with an SD adapter)
- A computer running Windows, macOS, or Linux with an SD card reader
- The latest `aipc-os-sdcard.img.xz` from [GitHub Releases](https://github.com/CatMe0w/aipc-os/releases/latest)

> [!NOTE]
> The release page also offers `aipc-os-update.zip`, which is for updating an existing AIPC OS installation. If you're setting up AIPC OS for the first time, download `aipc-os-sdcard.img.xz`.

## Writing the image

> [!WARNING]
> Writing the image will erase all data on the SD card. Back up any files you want to keep before continuing.

### Windows and macOS (using Etcher)

[Etcher](https://etcher.balena.io/) can write compressed `.img.xz` images directly. You don't need to extract the image first.

1. Insert the SD card into your computer's card reader.
2. Open Etcher and select the `aipc-os-sdcard.img.xz` file you downloaded.
3. Select your SD card from the list of available drives.
4. Start writing the image and wait for Etcher to finish writing and verifying it.

> [!WARNING]
> Once the image has been written, Windows may prompt you to format the drive. This is normal, as Windows doesn't recognize the Linux partition.
>
> Click `Cancel`. **Do not format the drive.**

### Linux and macOS (using `dd`)

If you prefer the command line, you can also use `dd` to write the image.

#### Linux

Run `lsblk` to list the available drives and identify the device path of your SD card. If any partitions on the card were mounted automatically, unmount them first.

Replace `/dev/sdX` below with the actual device path of your SD card. Make sure you write to the entire card (e.g. `/dev/sdb`), not an individual partition (e.g. `/dev/sdb1`).

```sh
xz -dc aipc-os-sdcard.img.xz | sudo dd of=/dev/sdX bs=4M status=progress conv=fsync
```

#### macOS

Run `diskutil list` to list the available drives and identify your SD card.

Replace `diskN` below with the disk identifier of your SD card (e.g. `disk4`).

```sh
diskutil unmountDisk /dev/diskN
xz -dc aipc-os-sdcard.img.xz | sudo dd of=/dev/rdiskN bs=4m
diskutil eject /dev/diskN
```

By default, `dd` doesn't display progress on macOS. Press Control + T to check how much data has been written.

## Checking the SD card

Remove and reinsert the SD card. Your computer should now recognize a partition named `AIPCBOOT`.

Once you've confirmed that the partition is there, safely eject the SD card.

> [!NOTE]
> Don't worry if your SD card appears to have shrunk.
>
> To accommodate smaller SD cards, the image contains only a 1 GB boot partition and a 2 GB Linux root partition. The first time you boot Linux, the root partition will automatically expand to fill the remaining space on the card.

## Next steps

Your SD card is ready. How you boot AIPC OS depends on whether Windows CE still works.

- If your device can still boot into Windows CE, continue to [Booting with HaRET](boot-haret.md) (recommended).
- If your device can no longer boot into Windows CE, continue to [Booting over USB](boot-usb.md).
