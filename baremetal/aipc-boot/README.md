# aipc-boot

GUI bootloader (`BOOT.BIN`) loaded from the SD card by [openNBOOT](../opennboot/) or HaRET. Boots Linux, bare-metal payloads, and Windows CE (with or without [CFW](../cfw/)).

Build from the repository root with `make` (bundles CFW and openNBOOT into `build/BOOT.BIN`). Set `AIPC_BOOT_VERSION` to override the version displayed on the Info page (defaults to `dev`).

## Configuration

Files live on the first FAT32 partition of the SD card.

### `aipc-boot/entries.ini`

Optional. To customize boot entries, copy `aipc-boot/entries.default.ini` file to `aipc-boot/entries.ini` and edit the copy. `entries.ini` replaces the default entries entirely.

Each section defines one Linux boot entry whose menu title is the section name. Entries missing `type=linux` or `kernel` are rejected.

| Key | Required | Value |
| --- | --- | --- |
| `type` | yes | `linux` |
| `kernel` | yes | Path to a zImage with appended DTB, from the card root |
| `cmdline` | no | Kernel command line passed via ATAG (requires `CONFIG_ARM_ATAG_DTB_COMPAT`) |
| `description` | no | Help line shown under the focused entry |

### `aipc-boot/settings.ini`

Rewritten on every setting change in the menu, so hand-written comments are not preserved. Missing or invalid keys fall back to defaults.

| Section | Key | Default | Value |
| --- | --- | --- | --- |
| `[boot]` | `default` | First item | Title of the autoboot entry |
| `[boot]` | `timeout` | `15` | Autoboot delay in seconds (positive integer) |
| `[display]` | `backlight` | `100` | Backlight percentage (`10` to `100`) |
| `[display]` | `theme` | `light` | `light` or `dark` |
| `[cfw]` | Component ID | Component default | `on` or `off` |

## Payload ABI

Bare-metal ARM ELF payloads in `aipc-boot/payloads/` are loaded by `PT_LOAD` segment to their physical addresses and invoked as an AAPCS function with MMU and caches disabled. Segments outside DDR or overlapping aipc-boot (`0x33000000` to `0x33800000`) or the framebuffers are rejected.

Payloads that return to the menu must return in SVC mode with MMU and caches disabled and must preserve `0x33000000` to `0x33800000`.

## Memory map and log

Shared DDR addresses are listed in [baremetal/README.md](../README.md).

aipc-boot logs to UART and to the uncached DDR window at `0x301B0000`, switching to UART-only before loading a zImage or payload. Read the window after a restart via `opennboot log --slot aipc-boot` in USB boot mode, or `monitor md32 0x301B0000 256` in a standalone [gdbstub](../gdbstub/) loaded as `BOOT.BIN`. Starting `gdbstub.elf` from the Payloads page overwrites the previous log because aipc-boot clears `0x301B0000` on startup.

## Third-party code

- [LVGL](third_party/lvgl/) and [FatFs](third_party/fatfs/)
- IBM Plex ([OFL.txt](fonts/OFL.txt)) and Tabler Icons ([LICENSE.tabler](fonts/LICENSE.tabler))
