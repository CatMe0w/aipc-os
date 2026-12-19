# aipc-nand-extract

Normalizes and unpacks 2112-byte/page AIPC raw NAND dumps (`.img.lz4` from [opennboot](../opennboot/) or raw images). See [docs/eboot/nand-driver.md](../../docs/eboot/nand-driver.md) and [docs/nk/](../../docs/nk/README.md) for the underlying formats.

## Limitations

- Rebuilt PE files under `NK.ecec_NN.modules/` are analysis artifacts for decompilers and cannot execute under WinCE.
- Raw dumps from the archived `aipc-nand-dump` may contain damaged pages. See [attic/aipc-nand-dump](../../attic/aipc-nand-dump/).

## Usage

```sh
uv run aipc-nand-extract backup_nand-<NAND ID>-<checksum>.img.lz4 [output_dir]
```

## Output

| File | Contents |
| --- | --- |
| `nand.clean.bin` | Normalized 2048-byte/page full NAND image |
| `<TAG>.raw` | PTB partitions: `NBT`, `IPL`, `BAK`, `UDR`, `NK`, `DSK`, `CFG`, `END` |
| `NBT.code.bin` | nboot payload (page 1 onward of `NBT`) |
| `IPL.eboot.bin` | EBOOT payload from `IPL` with the `IMG` wrapper stripped |
| `BAK.eboot.bin` | EBOOT payload from `BAK` with the `IMG` wrapper stripped |
| `NK.binfs.raw` | BINFS sub-partition from the NK child partition table |
| `NK.fat.raw` | FAT sub-partition from the NK child partition table |
| `NK.ecec_NN.raw` | Individual ECEC images extracted from `NK.binfs.raw` |
| `NK.ecec_NN.modules/` | Rebuilt WinCE ROM module PE files |
| `nand_extract.json` | Geometry, PTB table, view provenance, ROMHDR tables, and rebuild metadata |

## Acknowledgments

Decompression uses [KodaSec/wince-decompr](https://github.com/KodaSec/wince-decompr) under the MIT License.
