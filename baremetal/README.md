# Bare metal

Bare-metal code for the Anyka AK7802. Only [openNBOOT](opennboot/) persists in NAND block 0. Everything else loads from SD or USB and clears on power-cycle. Build all images from the repository root with `make`.

## DDR memory map

DDR SDRAM is 64 MB at `0x30000000` to `0x33FFFFFF`.

| Address | Contents | Owner |
| --- | --- | --- |
| `0x30000000` | First-stage bootloader (at most 63 NAND pages) | Bootrom |
| `0x30008000` | Linux zImage (`AUTO_ZRELADDR` + `TEXT_OFFSET`) | Linux |
| `0x30036000` | SVC stack top | Stock nboot |
| `0x30037FD4` | EBOOT container (entry at `0x30038000`) | Stock nboot |
| `0x30110000` | End of running EBOOT image | Stock EBOOT |
| `0x30110000` to `0x301FFFFF` | Shared log pool and CFW slot (see below) | Shared |
| `0x30200000` | WinCE kernel, or DOOM when running DOOM | Stock EBOOT / DOOM |
| `0x309E0000` | Stack (top at `0x30A00000`) | DOOM |
| `0x30B00000` | IWAD (~4 MB shareware, up to ~14 MB retail) | DOOM |
| `0x30FFFF00` | IRQ stack top | Stock EBOOT |
| `0x31000000` to `0x32400000` | Factory firmware staging buffer during flashing | aipc-boot |
| `0x32000000` | Hardware probe image (results at `0x32008000`) | probes |
| `0x33000000` | SD payload (at most 10 MB) | openNBOOT |
| `0x33800000` | Payload stack top | openNBOOT / aipc-boot |
| `0x33A00000` | `gdbstub-0x33A00000.elf` loaded by aipc-boot | gdbstub |
| `0x33B00000` | Primary framebuffer (800x480 RGB565, LCD DMA base `0x03B00000`) | Stock EBOOT / aipc-boot / DOOM |
| `0x33C00000` | Secondary framebuffer | aipc-boot |
| `0x33ED3C00` | WinCE runtime framebuffer | Stock WinCE |

## Shared log pool

`0x30110000` to `0x301FFFFF` provides fifteen 64 KB windows allocated top-down:

| Window | Writer |
| --- | --- |
| `0x301F0000` | openNBOOT |
| `0x301E0000` | bootbin (openNBOOT test payload) |
| `0x301D0000` | gdbstub trace (previous run) |
| `0x301C0000` | gdbstub trace (current run) |
| `0x301B0000` | aipc-boot |
| `0x301A0000` | DOOM |
| `0x30190000` | CFW executable image, stack, and resident (see below) |
| `0x30180000` | CFW log |

This range sits between the end of EBOOT and the WinCE kernel load address, so logs survive a WinCE handoff. A Linux zImage overwrites this range, and WinCE reclaims everything above `0x33B00000` once running.

Any loader that writes past `0x30110000` must call `log_detach()` first to drop DDR logging while keeping UART output. Without it, `log_puts()` corrupts the loaded image.

Read any window from the host over USB boot mode with `opennboot log --slot <name>` or `opennboot log --all`.

## CFW slot (`0x30190000`)

EBOOT and WinCE map DDR at `0x80000000`, placing this 64 KB slot at `0x80190000`:

| Address | Contents |
| --- | --- |
| `0x30190000` | CFW image and `.bss` (at most 40 KB, `CFW_MAX`) |
| `0x3019A000` | CFW stack (8 KB, top at `0x3019C000`) |
| `0x3019C000` | Resident area (16 KB, shared sequentially by eboot resident then nk resident) |
