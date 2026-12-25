# Updating AIPC OS

AIPC OS and Afterglow are maintained separately.

- **AIPC OS**: Use the AIPC OS update package to update the boot menu, Linux kernel, Windows CE custom firmware, DOOM, and other bundled programs.
- **Afterglow**: Use the `apt` package manager to update Linux applications, system utilities, and libraries.

You can update either one independently, without waiting for a new release of the other.

## Updating AIPC OS

When a new version of AIPC OS is released, you can update the files on your SD card without writing the entire image again.

Updating AIPC OS leaves your personal files and Linux system configuration intact. It also preserves your custom boot entries and any NAND backups you've made.

1. Download the latest `aipc-os-update.zip` from [GitHub Releases](https://github.com/CatMe0w/aipc-os/releases/latest).
2. If you're running Linux, shut it down first. Remove the SD card from your device and insert it into your computer's card reader.
3. Open the `AIPCBOOT` partition on the SD card.
4. Extract the entire contents of `aipc-os-update.zip` to the root of the `AIPCBOOT` partition. When prompted, choose to replace all existing files with the same names.
5. Safely eject the SD card and insert it back into your device.

> [!NOTE]
> Do not use `aipc-os-sdcard.img.xz` to update AIPC OS. Writing the full image will erase all data on the SD card.

## Updating Afterglow

If you use Linux, you can update the software packages on your system at any time using Afterglow's package manager.

Boot into Linux, connect to a network, and run:

```sh
sudo apt update && sudo apt full-upgrade
```

> [!NOTE]
> The Linux kernel for the AIPC is maintained by the AIPC OS project and isn't updated along with Afterglow's packages. To update the kernel, use the AIPC OS update package described above.
