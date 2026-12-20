# SD card image

Build recipe for the AIPC OS SD card image and HaRET warm-boot files. Supports both boot paths: `haret.exe` from stock Windows CE, and [aipc-boot](../baremetal/aipc-boot/) via [openNBOOT](../baremetal/opennboot/) on power-on.

## Defaults and requirements

- Minimum SD card size: 4 GB.
- Default login: `root` / `root`.

## Partition layout

| Partition | Type | Size | Linux mount | Contents |
| --- | --- | --- | --- | --- |
| Boot | FAT32 | 1 GB | `/boot` | Bootloaders, kernel, and payloads |
| Rootfs | ext4 | 2 GB (expanded on first boot) | `/` | [AOSC OS Afterglow](https://aosc.io/afterglow) |

## Building

Run `make sdcard` from the repository root after building bare-metal images (`make`) and the kernel (`make kernel`). Outputs in `sdcard/build/images/`:

- `aipc-os-sdcard.img`: full SD card image with default configuration.
- `aipc-os-update.zip`: boot partition archive excluding `aipc-boot/entries.ini` for non-destructive updates.
