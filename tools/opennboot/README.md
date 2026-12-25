# opennboot

Host-side installer and NAND backup/restore CLI for [openNBOOT](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/opennboot).

## Requirements and limitations

All commands require the device to be in USB boot mode (`DL_JUMP` or `USB_BOOT` connected before power-on). See [ak7802-usbboot](https://github.com/CatMe0w/aipc-os/tree/master/tools/ak7802-usbboot) for Linux udev rules and Windows WinUSB setup. macOS is unsupported by the AK7802 bootrom.

## Usage

```sh
uvx opennboot --help
```

From a source checkout, run `make` at the repository root first, then `uv run opennboot --help`. Local build outputs take precedence over binaries packaged in the wheel.

## Backups and logs

- Backup files (`backup_nboot-<NAND ID>-<xxh32>.bin` and `backup_nand-<NAND ID>-<xxh32>.img.lz4`) are interchangeable with the Tools page of [aipc-boot](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/aipc-boot).
- Full NAND backups store raw 2112-byte pages (2048 bytes of data plus 64 spare bytes) without ECC correction. Use [aipc-nand-extract](https://github.com/CatMe0w/aipc-os/tree/master/tools/aipc-nand-extract) to unpack them.
- `opennboot log` reads the shared DDR log pool documented in [baremetal/README.md](https://github.com/CatMe0w/aipc-os/blob/master/baremetal/README.md).
