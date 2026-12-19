# gdbstub

Bare-metal GDB debug agent replacing bootrom USB boot mode. Build from the repository root with `make`.

## Capabilities and limitations

- Breakpoints, `continue`, and undefined/prefetch/data aborts stop the target for inspection.
- Single-step (`stepi`) supports ARM state only. Stepping a Thumb PC returns an error.

## Images and relocation

| Image | Base | Loaded by |
| --- | --- | --- |
| `BOOT.BIN` | `0x33000000` | [openNBOOT](../opennboot/) from the FAT partition root |
| `gdbstub-0x33A00000.elf` | `0x33A00000` | [aipc-boot](../aipc-boot/) from `aipc-boot/payloads/` |

`make -C baremetal/gdbstub gdbstub-0x<addr>.bin` builds a relocated image at any free DDR address. From an active GDB session, write the flat binary with `load` and jump with `c<base>` to hand off execution without dropping the USB connection.

## Connecting

- macOS (GDB): `arm-none-eabi-gdb -ex 'target remote /dev/cu.usbmodem*'`
- macOS (LLDB): `lldb -o "process connect serial:///dev/cu.usbmodem*"`
- Linux: install the udev rule, then connect with `gdb-multiarch -ex 'target remote /dev/aipc-gdbstub'`:

  ```sh
  sudo cp 99-aipc-gdbstub.rules /etc/udev/rules.d/
  sudo udevadm control --reload-rules && sudo udevadm trigger
  ```

## Monitor commands and trace

- `monitor md32 0x<addr> [<words>]`: reads 32-bit words (decimal count, default 4, clamped to 256).
- `monitor trace` / `monitor oldtrace`: prints the current or previous run's DDR trace. `oldtrace` survives a reboot, and both windows are also readable over USB boot mode via `opennboot log --slot gdbstub`.
