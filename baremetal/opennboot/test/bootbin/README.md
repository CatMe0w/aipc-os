# SD boot test payload

Stand-in `BOOT.BIN` for verifying [openNBOOT](../../) SD loading. Records the entry state passed by openNBOOT, checksums its own image, writes a result block at `0x301E0000`, and halts.

## Running

Build from the repository root (`make`), copy `BOOT.BIN` to the root of the first FAT16 or FAT32 partition on an MBR SD card, and boot openNBOOT. Then enter USB boot mode and read the result block:

```sh
uv run aipc-ddr-init --firmware 1.88
uv run ak7802-usbboot read --addr 0x301E0000 --len 0x20 result.bin
```

## Result block (`0x301E0000`)

| Offset | Contents |
| --- | --- |
| `+0x00` | Magic `0x42424E4F` |
| `+0x04` | CPSR at entry |
| `+0x08` | SP at entry |
| `+0x0C` | Entry address |
| `+0x10` | Stamped image length |
| `+0x14` | Word sum over the image |
| `+0x18` | Done marker `0x600D600D` |

`pack.py` prints the expected length and word sum on each build. The other four fields are constants.
