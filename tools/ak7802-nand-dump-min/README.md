# ak7802-nand-dump-min

Minimal host-driven NAND dumper for any AK7802 over USB boot mode.

## Limitations

- Dumping a 512 MB NAND takes about 6 hours. On an AIPC netbook, use `opennboot backup-nand` from [opennboot](../opennboot/).
- Dumps captured before 2026-11-13 (before EP0 polling replaced bulk polling in `ak7802-usbboot`, see [docs/bootrom/usb-boot.md](../../docs/bootrom/usb-boot.md)) may have corruption in the first 64 bytes of affected pages.

## Usage

Build the stub from the repository root (`make`), put the device in USB boot mode, and run:

```sh
uv run ak7802-nand-dump-min -o dump.img
```

## Memory layout during EXECUTE

| Address range | Size | Used by |
| --- | --- | --- |
| `0x48000000` to `0x4800003F` | 64 B | USB TX staging (hardware-managed) |
| `0x48000040` to `0x4800007F` | 64 B | Parameter block |
| `0x48000240` to `0x480003FF` | <= 448 B | Stub code |
| `0x48000400` onward | page-dependent | Raw page output (data and OOB/spare) |
| `0x48001100` to `0x4800157B` | ~1.1 KB | Stack (`SP = 0x4800157C`) |
