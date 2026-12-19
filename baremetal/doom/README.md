# AIPC DOOM

Bare-metal DOOM port for the AIPC netbook, based on [doomgeneric](https://github.com/ozkl/doomgeneric). Bundled as `doom.elf` on the SD card image.

## Requirements

Requires `arm-none-eabi-gcc` with newlib. On macOS, Homebrew's `arm-none-eabi-gcc` lacks newlib, so install the official [Arm GNU Toolchain](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads) instead (auto-detected by `baremetal/lib/common.mk`).

## Building with retail WADs

`make` from the repository root builds shareware DOOM (`wad/DOOM1.WAD`). To build a retail version, copy the WAD file into `wad/` and pass `WAD=`:

| WAD file in `wad/` | `WAD=` |
| --- | --- |
| `DOOM.WAD` | `doom1` |
| `DOOM2.WAD` | `doom2` |
| `TNT.WAD` | `tnt` |
| `PLUTONIA.WAD` | `plutonia` |

```sh
make -C baremetal/doom WAD=doom2
```

To boot a build directly over USB boot mode, run `./boot.sh [wad] [1.88|1.58.2]` from `baremetal/doom/` (defaults to shareware and DDR sequence `1.88`).

Memory layout and the log slot (`0x301A0000`, `opennboot log --slot doom`) are documented in [baremetal/README.md](../README.md).
