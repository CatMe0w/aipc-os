# AIPC OS

AIPC OS brings mainline Linux 7.x, a custom bootloader, WinCE CFW, and bare-metal DOOM to the AIPC netbook (Zenithink ZT-N670 / Disgo 3000).

The device is a retro Windows CE 5.0 handheld built on the undocumented Anyka AK7802 SoC, and every driver and bootloader here was reverse-engineered from scratch.

Installation guides and documentation: https://aipc-os.catme0w.org/

| Linux | DOOM | [AOSC OS Afterglow](https://aosc.io/afterglow) |
| --- | --- | --- |
| ![Booting Linux](https://github.com/user-attachments/assets/9385af0d-8bfa-4284-a66e-5d4783e4fc9a) | ![Booting DOOM](https://github.com/user-attachments/assets/d2f49c3f-eb05-4561-8703-38333c41fbfc) | ![Booting AOSC OS Afterglow](https://github.com/user-attachments/assets/81570855-eae7-431d-87ad-99dd01d00ed2) |

## Building from source

Clone the repository with its submodules and sync the Python workspace first:

```sh
git clone --recursive https://github.com/CatMe0w/aipc-os
cd aipc-os
uv sync
```

### Bare-metal images

Builds `openNBOOT`, `aipc-boot`, WinCE CFW, `gdbstub`, DOOM, and the host USB stubs. Requires `arm-none-eabi-gcc` with newlib (on macOS, install the official [Arm GNU Toolchain](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads) because Homebrew's package lacks newlib).

```sh
make
```

### Linux kernel

Requires a Linux host and `arm-linux-gnueabi-gcc`. See [kernel/README.md](kernel/README.md) for patch development.

```sh
make kernel
```

Produces `kernel/build/zImage`.

### SD card image

Requires a Linux host with `sudo`, `genimage`, `mtools`, `dosfstools`, `e2fsprogs`, and `zip`. Build the bare-metal images and kernel first, then run:

```sh
make sdcard
```

Produces `sdcard/build/images/aipc-os-sdcard.img` and `sdcard/build/images/aipc-os-update.zip`.

## License

See [LICENSE](LICENSE). Tools and scripts are MIT. Kernel patches, DOOM, and HaRET are GPLv2. Documentation is CC-BY-SA 4.0. Talks are CC-BY 4.0.
