# aipc-ddr-init

Initializes DDR SDRAM on the AIPC netbook over USB boot mode using an on-chip stub (`1.58.2` or `1.88` register sequence, see [docs/nboot/boot-flow.md](https://github.com/CatMe0w/aipc-os/blob/master/docs/nboot/boot-flow.md)).

## Usage

Build the stubs from the repository root (`make`), put the device in USB boot mode (see [ak7802-usbboot](https://github.com/CatMe0w/aipc-os/tree/master/tools/ak7802-usbboot) for host USB setup), and run:

```sh
uv run aipc-ddr-init --firmware 1.88
```

Run `uv run aipc-ddr-init --help` for options.

## Memory layout during EXECUTE

| Address range | Size | Used by |
| --- | --- | --- |
| `0x48000200` to `0x4800023F` | 64 B | USB RX DMA window (hardware-managed) |
| `0x48000240` to `0x48000E6F` | <= 3.1 KB | Stub code |
| `0x48000E70` to `0x48000FFC` | 396 B | Bootrom stack |
| `0x48001100` to `0x4800157B` | ~1.1 KB | Stack (`SP = 0x4800157C`) |
