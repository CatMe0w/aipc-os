# SD card image

Build recipe for the AIPC OS SD card image and HaRET warm-boot files. Supports both boot paths: `haret.exe` from stock Windows CE, and [aipc-boot](../baremetal/aipc-boot/) via [openNBOOT](../baremetal/opennboot/) on power-on.

## Defaults and requirements

- Minimum SD card size: 4 GB.
- Default login: `root` / `root`.
- Root filesystem URL and SHA256 are pinned in [rootfs.lock](rootfs.lock).

## Partition layout

| Partition | Type | Size | Contents |
| --- | --- | --- | --- |
| 1 | FAT32 | 128 MB | Bootloaders, kernel, and payloads |
| 2 | ext4 | 3 GB | [AOSC OS Afterglow](https://aosc.io/afterglow) |

## Building

Run `make sdcard` from the repository root after building bare-metal images (`make`) and the kernel (`make kernel`). Outputs in `sdcard/build/images/`:

- `aipc-os-sdcard.img`: full SD card image with default configuration.
- `aipc-os-update.zip`: partition 1 archive excluding `aipc-boot/entries.ini` for non-destructive updates.
