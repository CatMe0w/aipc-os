# ak7802-usbboot

Host CLI for the Anyka AK7802 bootrom USB boot mode (`0471:0666`). See [docs/bootrom/usb-boot.md](https://github.com/CatMe0w/aipc-os/blob/master/docs/bootrom/usb-boot.md) for the protocol specification.

## Platform support and limitations

- Linux: install the udev rule for non-root access:

  ```sh
  sudo cp 99-ak7802.rules /etc/udev/rules.d/
  sudo udevadm control --reload-rules && sudo udevadm trigger
  ```

- Windows: bind WinUSB to USB ID `0471:0666` with [Zadig](https://zadig.akeo.ie/) or Device Manager.
- macOS: unsupported. The bootrom fails to enumerate on macOS. See [Bootrom Errata](https://github.com/CatMe0w/aipc-os/blob/master/docs/bootrom/usb-boot.md#bootrom-errata).
- External DDR (`0x30000000`) is uninitialized in USB boot mode. Run [aipc-ddr-init](https://github.com/CatMe0w/aipc-os/tree/master/tools/aipc-ddr-init) or initialize the memory controller before reading or writing DDR. On-chip L2 SRAM (`0x48000200`) works without initialization.

## Usage

Enter USB boot mode by pulling `DGPIO[2]` (`DL_JUMP` or `USB_BOOT`) high before power-on, then run `uv run ak7802-usbboot --help`.
