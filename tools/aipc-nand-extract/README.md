# aipc-nand-extract

Normalizes and unpacks AIPC raw NAND dumps (`.img.lz4` from [opennboot](../opennboot/) or raw images). See [docs/eboot/nand-driver.md](../../docs/eboot/nand-driver.md), [docs/eboot/factory-nand-layout.md](../../docs/eboot/factory-nand-layout.md), and [docs/nk/](../../docs/nk/README.md) for the underlying formats.

## Limitations

- Rebuilt PE files under `NK.ecec_NN.modules/` are analysis artifacts for decompilers and cannot execute under WinCE. See [docs/nk/module-rebuild.md](../../docs/nk/module-rebuild.md).
- FAT volumes (`NK.fat.img`, `DSK.fat.img`) use the newest copy of each read-write sector, with unwritten sectors filled with `0xFF`. Recovery from an unfinished filesystem transaction is untested.
- `NK.fat.img` and `DSK.fat.img` use 2048-byte sectors and cannot be mounted directly on macOS. Inspect or unpack them with `7z`, `mtools`, or a Linux loop mount.
- Outputs extracted before 2026-12-19 may have damaged partitions, FAT volumes, or rebuilt PEs.

## Usage

```sh
uv run aipc-nand-extract backup_nand-<NAND ID>-<checksum>.img.lz4 [output_dir]
```

## Output

| File | Contents |
| --- | --- |
| `nand.clean.bin` | ECC-corrected full NAND image |
| `ptb.raw` | Partition table payload |
| `<TAG>.raw` | PTB partitions in physical page order: `NBT`, `IPL`, `BAK`, `UDR`, `NK`, `DSK`, `CFG`, `END` |
| `NBT.code.bin` | nboot payload |
| `IPL.eboot.bin`, `BAK.eboot.bin` | EBOOT payloads with the `IMG` wrapper stripped |
| `NK.xip.nb0` | Reconstructed BINFS XIP image in sector order |
| `NK.ecec_NN.bin` | Individual XIP regions from `NK.xip.nb0` |
| `NK.ecec_NN.modules/` | Rebuilt WinCE ROM module PE files |
| `NK.ecec_NN.files/` | Decompressed ROM files |
| `NK.fat.img` | FAT volume from the `NK` partition (persistent registry) |
| `DSK.fat.img` | FAT volume from the `DSK` partition |
| `nand_extract.json` | ECC statistics, partition table, load addresses, FAL/FAT checks, and warnings |

## Acknowledgments

Decompression uses [KodaSec/wince-decompr](https://github.com/KodaSec/wince-decompr) under the MIT License.
