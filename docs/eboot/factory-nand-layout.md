# Factory NAND Layout

This document describes the NAND contents that the vendor flasher writes from a firmware package. A writer that obeys it gives the same NAND contents as a factory flash, except for the bytes in [Bytes Without a Fixed Value](#bytes-without-a-fixed-value).

The vendor flasher is the USB flash tool of the vendor firmware packages. It runs a flash program, `PRODUCER`, on the device. A firmware package holds three files: `nboot.bin`, `eboot.nb0` and `xip.nb0`.

There are three layouts: 1.58.x, 1.8x, and 1.9x. The version string in EBOOT identifies the layout. Most of the format is common to all three, and the text names each difference where it occurs.

## Partitions

The flasher uses the default partition table of EBOOT, see [Partition Format](partition-format.md#default-layout-built-by-eboot). The `NK` partition is 100 MiB in the 1.58.x layout and 120 MiB in the 1.8x and 1.9x layouts.

| Partition | Contents |
| --- | --- |
| `NBT` | nboot in block 0, a reserved marker in block 1 |
| `IPL`, `BAK` | the same EBOOT image in each, then reserved markers |
| `UDR` | a reserved marker in each block |
| `NK` | the MBR and `xip.nb0` in the FAL block format |
| `DSK` | erased, no data |
| `CFG` | the `PTB` in the last good block, a reserved marker in each other block |
| `END` | a reserved marker in each block |

A reserved marker is page 0 of a block with all data bytes `0xFF` and the tags in the next section. The other pages of the block stay erased.

## Page Format

All pages outside block 0 use the 528-byte chunk layout with BCH parity in [NAND Driver](nand-driver.md#oob-byte-layout-and-bch-ecc). The flasher sets the 4-byte tag of each chunk. The tags of chunks 2 and 3 are always `0xFFFFFFFF`.

| Page | Chunk 0 tag | Chunk 1 tag |
| --- | --- | --- |
| reserved marker | `0xFFFFFFFF` | `0xFFFFFFFE` |
| `IPL` or `BAK` image page | `0xFFFFFFFF` | `0xFFFFFFFE` |
| `PTB` page | `0xFFFFFFFF` | `0xFFFFFFFE` |
| `NK` sector | sector number | `0xFFFBFFFD` |
| `NK` filler page | `0xFFFFFFFF` | `0xFFFFFFFF` |
| Cap page | `0x20706143` (`"Cap "`) | `0xFFFFFFFF` |

The tags are little-endian. Byte 1 of the chunk 1 tag is at physical column `0x411` of the page. The bad block check reads this byte, and the flasher writes `0x00` there to mark a block bad.

The 1.8x and 1.9x flashers copy `data[4:9]` of each chunk to `OOB[4:9]`. The 1.58.x flasher writes `0` to `OOB[4:8]`, and a marker byte to `OOB[8]`:

| Page | `OOB[8]` |
| --- | --- |
| `IPL` or `BAK` reserved marker | `0xC8` |
| other reserved markers | `0xF0` |
| Cap page | `0x98` |
| all other pages | page number AND `0xC0` |

## Bad Blocks

A factory bad block has `0x00` in all its bytes. The flasher does not write to factory bad blocks, and it skips them in every partition.

When an erase or a program of a block fails, the flasher marks the block bad and continues:

1. It adds the block to the bad block list of the `PTB`.
2. It programs page 0 of the block with `0x00` at column `0x411`. The other bytes of this page have no fixed value.
3. It writes the data of the block again from the start of the next good block.

A failure in block 0 stops the flash, because the boot ROM reads nboot only from block 0. The contents of the bad block list for each layout are in [Partition Format](partition-format.md#bad-block-list).

## NBT

Block 0 has no ECC, and its OOB bytes stay `0xFF`. [nboot Boot Flow](../nboot/boot-flow.md#the-nbt-partition-has-no-ecc) gives the reason.

- Page 0 holds bytes `0x000..0x1FF` of `nboot.bin`. The other bytes of the page are `0xFF`.
- Page `n`, for `n >= 1`, holds the 2048 bytes of `nboot.bin` from offset `0x800 * n`.

After the program, the flasher reads block 0 back and compares it byte for byte. A difference stops the flash.

### NAND Parameters

The vendor `nboot.bin` of 1.8x has `0` in its NAND parameter fields. The flasher fills them for the NAND part of the device. It gets the values from the record of the NAND ID in the chip database of EBOOT, see [NAND Driver](nand-driver.md#chip-database). The record fields that the flasher uses are:

| Record offset | Size | Field |
| --- | --- | --- |
| `+0x00` | 4 | NAND ID |
| `+0x04` | 2 | page size in bytes |
| `+0x06` | 2 | pages per block |
| `+0x08` | 2 | number of blocks |
| `+0x0C` | 2 | blocks per plane |
| `+0x0E` | 1 | spare bytes per page |
| `+0x0F` | 1 | column address cycles |
| `+0x11` | 1 | row address cycles |
| `+0x14` | 4 | flags, bits 4 to 7 are the ECC mode |

The flasher writes these header fields in `nboot.bin`. [nboot Boot Flow](../nboot/boot-flow.md) describes how the boot ROM uses them.

| File offset | Size | Value |
| --- | --- | --- |
| `+0x0C` | 1 | page size / 512 |
| `+0x0D` | 1 | file length / page size + 1 |
| `+0x0E` | 1 | `2` |
| `+0x0F` | 1 | column address cycles |
| `+0x10` | 1 | row address cycles |
| `+0x11` | 1 | `0x00` |
| `+0x12` | 1 | `0x30` |
| `+0x13` | 1 | `0x00` |
| `+0x14` | 4 | `0x000F5AD1` |
| `+0x18` | 4 | `0x000F5C5C` |
| `+0x1C` | 2 | `5` |
| `+0x1E` | 2 | `5` |

The two timing values are the defaults that `nand_detect_device` in EBOOT also writes.

The parameter table of nboot is at file offset `0x864`, which is offset `0x64` of the nboot code. The 1.8x and 1.9x table holds 23 little-endian words:

| Word | Value |
| --- | --- |
| 0 | page mode, `1` for 2048-byte pages |
| 1 | page size / 512 |
| 2 | page size |
| 3 | 4 x (page size / 512) |
| 4 | pages per block |
| 5 | blocks per plane |
| 6 | number of blocks / blocks per plane |
| 7 | number of blocks |
| 8 | row address cycles |
| 9 | column address cycles |
| 10 | `0` |
| 11 | `0xFF` |
| 12 | NAND ID |
| 13 | `0xFFFFFFFF` |
| 14 | `1` |
| 15 | `124000000` |
| 16 | `0x000F5AD1` |
| 17 | `0x000F5C5C` |
| 18 | ECC mode, `0` |
| 19 | `4` |
| 20 | spare bytes per page / (page size / 512) |
| 21 | `4` |
| 22 | `7` |

The words that nboot reads are named in [nboot Boot Flow](../nboot/boot-flow.md#nand-parameter-initialization).

The 1.58.x table is 9 words in the format of a chip database record. On the v1.58.2 device, the fields that nboot reads match the record of its NAND part, except the two timing words (`0x00030230` at `+0x18` and `0x00040203` at `+0x1C`). A writer copies the first 32 bytes of the chip record, puts the default timings at `+0x18` and `+0x1C`, and puts `0` at `+0x20`.

## IPL and BAK

`IPL` and `BAK` hold the same image. The image is a 44-byte `IMG` header followed by `eboot.nb0`. It starts at page 0 of the first good block of the partition, and it continues across pages and good blocks with no gaps.

| Offset | Size | Field |
| --- | --- | --- |
| `+0x00` | 4 | `"IMG\0"` |
| `+0x04` | 4 | partition tag, `"IPL\0"` or `"BAK\0"` |
| `+0x08` | 16 | filename from the `PTB` entry, `eboot.nb0` or `eboot.bak` |
| `+0x18` | 4 | version, no fixed value |
| `+0x1C` | 4 | length of `eboot.nb0` |
| `+0x20` | 4 | load address, `0x80038000` |
| `+0x24` | 8 | checksum, no fixed value |

nboot copies the image to `0x30037FD4`, thus the header lands immediately before the EBOOT entry point. nboot does not read the header, see [nboot Boot Flow](../nboot/boot-flow.md).

Each good block after the image gets a reserved marker. After the program, the flasher reads the image back. A page that does not read back as written stops the flash.

## NK

The `NK` partition uses the FAL block format. Each good block holds `ppb - 1` sectors in pages `0` to `ppb - 2`, and a Cap page in page `ppb - 1`. `ppb` is the number of pages per block, thus a block holds 63 sectors on the v1.58.2 device and 127 sectors on the v1.88 device. The sector numbers continue across good blocks, and bad blocks are skipped.

| Sector | Contents |
| --- | --- |
| 0 | MBR |
| 1 to N | `xip.nb0`, 2048 bytes in each sector |
| N + 1 | all `0xFF`, with the sector tags |

After sector N + 1, the remaining pages of the block are filler pages, with `0xFF` data and `0xFF` tags. The Cap page of the block follows. The blocks after this block stay erased.

The Cap page holds 16 bytes for each sector page of its block. The 16 bytes at offset `16 * k` are the four chunk tags of page `k`. The other bytes of the Cap page are `0xFF`. [Partition and ECEC Layout](../nk/partition-and-ecec-layout.md#metadata-pages) calls the Cap pages metadata pages.

### MBR

Bytes `0..2` of the MBR are `E9 FD FF`. The partition table is at `0x1BE`, and the signature `55 AA` is at `0x1FE`. All other bytes are `0xFF`, except the third and fourth table entries, which are `0`.

| Entry offset | Size | BINFS entry | FAT entry |
| --- | --- | --- | --- |
| `+0x00` | 1 | `0x03` | `0x00` |
| `+0x01` | 3 | CHS of the first sector | CHS of the first sector |
| `+0x04` | 1 | `0x21` | `0x04` |
| `+0x05` | 3 | CHS of the last sector | CHS of the last sector |
| `+0x08` | 4 | `1` | `32769` |
| `+0x0C` | 4 | `32768` | FAT size |

The BINFS area is always 64 MiB, 32768 sectors. The FAT size is:

```
FAT size = (NK blocks - bad NK blocks) * (ppb - 1) - 32769 - 5 * (ppb - 1)
```

`bad NK blocks` is the number of bad blocks in `NK` before the flash. The `5 * (ppb - 1)` term keeps five blocks free for the FAL. The flasher does not write the FAT area.

The CHS values use `ppb - 1` sectors per track and `NK blocks` heads per cylinder. For a sector number `s`:

```
cylinder = s / (NK blocks * (ppb - 1))
head     = (s % (NK blocks * (ppb - 1))) / (ppb - 1)
sector   = s % (ppb - 1) + 1
CHS      = head, sector | ((cylinder >> 2) & 0xC0), cylinder & 0xFF
```

## CFG and the PTB

The flasher writes the `PTB` to the last good block of `CFG`, in two snapshots. Page 0 holds the first snapshot, and page 1 holds the second. Each other good block of `CFG` gets a reserved marker.

Each snapshot is the `PTB` from [Partition Format](partition-format.md), and the bytes of the page after the `PTB` are `0xFF`. The two snapshots have these differences:

| Field | Page 0 | Page 1 |
| --- | --- | --- |
| `save_sector` | absolute page number of page 0 | absolute page number of page 1 |
| `save_count` | `1` | `2` |
| bad block index fields of the entries | `0` | the values of the final list |

The other header fields have the defaults of EBOOT, with `0` in `+0x18..+0x2B` except the default boot target `4` at `+0x24`. The bad block list signature at `+0x2C` is `0` in the 1.58.x and 1.8x layouts, and `"BBL\0"` in the 1.9x layout.

If the program of the `PTB` block fails, the flasher marks the block bad. It then erases the next lower good block of `CFG` again and writes the `PTB` there.

## Bytes Without a Fixed Value

The factory dumps have arbitrary data in these bytes:

- The version and the checksum fields of the `IMG` header.
- The bytes after the end of the image in the last image page of `IPL` and `BAK`.
- The bytes after the end of the nboot code in block 0.
- The bytes of a bad mark page, except column `0x411`.

A writer can fill the two `IMG` fields with `0` and the other bytes with `0xFF`.

## Unresolved

- The source of the command timing value `0x00030230` in the nboot of the v1.58.2 device. The 1.58.x flasher is not available, and this value is in neither chip database. (`0x00040203` matches the data timing of `addc1095` in the v1.88 chip database.)
