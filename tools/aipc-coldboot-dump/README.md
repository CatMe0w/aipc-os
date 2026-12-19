# aipc-coldboot-dump

Dumps all 64 MB of DDR SDRAM (`0x30000000` to `0x33FFFFFF`) over USB boot mode for cold-boot RAM analysis.

## Usage

Build the DDR init stubs from the repository root (`make`), then run `uv run aipc-coldboot-dump --help` for options. See [ak7802-usbboot](../ak7802-usbboot/) for host USB setup.

## Cold-boot workflow

1. Start `uv run aipc-coldboot-dump --firmware 1.58.2 -o coldboot.bin` on the host so it waits for USB boot mode.
2. Leave the 9V DC adapter disconnected and connect only the rear USB port to the host. USB power alone boots the netbook into Windows CE.
3. Connect `DL_JUMP` or `USB_BOOT`.
4. Unplug and immediately replug the USB cable to reboot into USB boot mode while DDR retains its contents. The dump starts automatically.
