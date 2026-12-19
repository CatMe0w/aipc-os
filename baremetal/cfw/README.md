# CFW

In-memory custom firmware for stock WinCE, patched into EBOOT and NK in DDR each time [aipc-boot](../aipc-boot/) boots Windows CE (CFW). Formerly `nkpf`. The pattern finder and framebuffer console come from [pongoOS](https://github.com/checkra1n/pongoOS).

Build from the repository root with `make`.

## Constraints

- A pattern mismatch in any enabled component or handoff aborts the patched boot without skipping the patch. `Windows CE (unmodified)` in aipc-boot remains unaffected.
- `eboot_menu` exposes destructive OEM maintenance options (partition erase, partition table write, full NAND test). Back up the NAND before using them.
- Both residents (`residents/eboot/` and `residents/nk/`) share the same 16 KB region at `0x3019C000` sequentially (see [baremetal/README.md](../README.md)). Any hardware claimed by the eboot resident must be released in the component's `nk_enter` hook, and CFW cannot call the eboot resident from `nk_enter`.
- Both stages log to `0x30180000`, which survives WinCE startup (`opennboot log --slot cfw` or GDB `monitor md32 0x30180000 256`).

## Components

| Component | Type | Default | Stage | Purpose / Reference |
| --- | --- | --- | --- | --- |
| `power_hold` | Fix | on | EBOOT | Keeps power rail held during boot ([boot-flow.md](../../docs/eboot/boot-flow.md#power_on_reason_init)) |
| `battery_check_skip` | Fix | on | EBOOT | Prevents shutdown on false low-battery readings ([battery-driver.md](../../docs/nk/battery-driver.md#low-battery-actions)) |
| `rtc_stall_fix` | Fix | off | NK | Fixes hang after `BackLight Initializing... OK` when RTC oscillator is dead ([rtc-poll-stall.md](../../docs/nk/rtc-poll-stall.md)) |
| `diag` | Extra | off | NK | Draws live IRQ, SYSINTR, and OEMIoControl overlay |
| `eboot_menu` | Extra | off | EBOOT | Enables keyboard input, screen output, and countdown for the stock EBOOT menu ([boot-flow.md](../../docs/eboot/boot-flow.md#fmd-boot-menu-and-default-target)) |
