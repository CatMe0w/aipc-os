from __future__ import annotations

import json
import re
import shutil
import struct
from dataclasses import asdict, dataclass
from pathlib import Path

import click
import lz4.frame

from . import FormatError
from .fal import (
    FAT_TYPES,
    PARTITION_TYPE_BINFS,
    FALMap,
    MBRPartition,
    find_fat_partition,
    parse_mbr,
    read_fal_partition,
)
from .fat import check_fat, read_volume
from .nand import CHUNK_SIZE, PAGE_SIZE, DecodedNAND, SectorImage, decode_nand
from .pe import rebuild_pe
from .ptb import PTB, find_ptb
from .rom import XIP, Region, file_data, parse_e32, parse_regions, xip_chain

LZ4_MAGIC = b"\x04\x22\x4d\x18"
AK_BOOT_SIGNATURE = b"ANYKA382"
NBOOT_LOAD_BASE = 0x30000000
IMG_MAGIC = b"IMG\x00"
IMG_HEADER_SIZE = 0x2C
DAMAGED = "contains data from pages that failed ECC."


@dataclass(frozen=True)
class BINFS:
    partition: MBRPartition
    image: SectorImage
    xip: XIP
    regions: list[Region]
    trailing_sectors: int


def read_binfs(nand: DecodedNAND, fal: FALMap) -> tuple[list[MBRPartition], BINFS]:
    if 0 not in fal.sector_pages:
        raise FormatError("NK partition is missing sector 0.")
    partitions = parse_mbr(nand.page_data(fal.sector_pages[0]), "NK MBR")
    binfs = [partition for partition in partitions if partition.partition_type == PARTITION_TYPE_BINFS]
    if len(binfs) != 1:
        raise FormatError(f"NK MBR must contain one BINFS partition (found {len(binfs)}).")
    partition = binfs[0]

    pages: list[int] = []
    for number in range(partition.lba_start, partition.lba_start + partition.sector_count):
        if number not in fal.sector_pages:
            break
        pages.append(fal.sector_pages[number])
    image = nand.assemble(pages)
    base, chain = xip_chain(image.data)
    size = max(entry.address + entry.max_length for entry in chain) - base
    if size > len(image.data):
        missing = partition.lba_start + len(image.data) // PAGE_SIZE
        raise FormatError(f"Missing BINFS sector {missing} inside the XIP chain.")
    if size % PAGE_SIZE:
        raise FormatError("XIP chain does not end on a sector boundary.")

    image = image.truncate(size)
    xip = XIP(image.data, base)
    sector_count = size // PAGE_SIZE
    trailing = sum(
        1
        for number in range(partition.lba_start + sector_count, partition.lba_start + partition.sector_count)
        if number in fal.sector_pages
    )
    return partitions, BINFS(partition, image, xip, parse_regions(xip, chain), trailing)


def _fal_json(fal: FALMap) -> dict:
    return {
        "read_only_sectors": len(fal.sector_pages),
        "read_write_sectors": len(fal.newest),
        "read_write_pages": fal.read_write_pages,
        "bad_blocks": fal.bad_blocks,
        "cap_mismatch_blocks": fal.cap_mismatch_blocks,
        "ambiguous_sectors": sorted(fal.ambiguous_sectors),
    }


class Extraction:
    def __init__(self, nand: DecodedNAND, ptb: PTB, out_dir: Path) -> None:
        self.nand = nand
        self.ptb = ptb
        self.out_dir = out_dir
        self.warnings: list[str] = []

    def write(self, name: str, data: bytes) -> None:
        (self.out_dir / name).write_bytes(data)
        click.echo(f"  -> {name}")

    def warn(self, message: str) -> None:
        self.warnings.append(message)
        click.echo(f"Warning: {message}", err=True)

    def partition_image(self, tag: str) -> SectorImage:
        return self.nand.assemble(list(self.ptb.pages(self.ptb.entry(tag))))

    def read_fal(self, tag: str) -> FALMap:
        entry = self.ptb.entry(tag)
        fal = read_fal_partition(self.nand, entry.start_block, entry.block_count, self.ptb.pages_per_block)
        if fal.cap_mismatch_blocks:
            self.warn(f"{tag}: {len(fal.cap_mismatch_blocks)} block(s) have a Cap page mismatch.")
        if fal.ambiguous_sectors:
            self.warn(f"{tag}: {len(fal.ambiguous_sectors)} sector(s) have duplicate write counts and were marked damaged.")
        return fal


def sanitize_file_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip("\\/")) or "unnamed"


def unique_output_path(directory: Path, name: str, used: set[str]) -> Path:
    path = directory / sanitize_file_name(name)
    for index in range(10000):
        candidate = path if index == 0 else directory / f"{path.stem}_{index}{path.suffix}"
        if candidate.name.lower() not in used:
            used.add(candidate.name.lower())
            return candidate
    raise click.ClickException(f"Too many ROM entries share the name {name}.")


def write_boot_views(ex: Extraction) -> dict:
    boot: dict = {}
    # NBT page 0 contains the boot ROM header (nboot size in chunks). Code starts at page 1.
    nbt = ex.partition_image("NBT")
    if nbt.data[4:12] != AK_BOOT_SIGNATURE:
        ex.warn("NBT partition has no nboot header, skipping NBT.code.bin.")
    else:
        size = nbt.data[0x0D] * nbt.data[0x0C] * CHUNK_SIZE
        if PAGE_SIZE + size > len(nbt.data):
            raise FormatError("nboot header size exceeds the NBT partition.")
        ex.write("NBT.code.bin", nbt.data[PAGE_SIZE : PAGE_SIZE + size])
        is_damaged = nbt.is_damaged(PAGE_SIZE, size)
        if is_damaged:
            ex.warn(f"NBT.code.bin {DAMAGED}")
        boot["NBT.code.bin"] = {"size": size, "load_base": NBOOT_LOAD_BASE, "damaged": is_damaged}

    for tag in ("IPL", "BAK"):
        part = ex.partition_image(tag)
        if part.data[:4] != IMG_MAGIC:
            ex.warn(f"{tag} partition has no IMG header, skipping {tag}.eboot.bin.")
            continue
        size, load_base = struct.unpack_from("<II", part.data, 0x1C)
        if IMG_HEADER_SIZE + size > len(part.data):
            raise FormatError(f"{tag} IMG header size exceeds the partition.")
        name = f"{tag}.eboot.bin"
        ex.write(name, part.data[IMG_HEADER_SIZE : IMG_HEADER_SIZE + size])
        is_damaged = part.is_damaged(IMG_HEADER_SIZE, size)
        if is_damaged:
            ex.warn(f"{name} {DAMAGED}")
        boot[name] = {"size": size, "load_base": load_base, "damaged": is_damaged}
    return boot


def write_region(ex: Extraction, binfs: BINFS, region: Region) -> dict:
    xip = binfs.xip

    def damaged(address: int, size: int) -> bool:
        return binfs.image.is_damaged(address - xip.base, size)

    stem = f"NK.ecec_{region.index:02d}"
    ex.write(f"{stem}.bin", xip.read(region.address, region.max_length))

    damaged_modules: list[str] = []
    module_dir = ex.out_dir / f"{stem}.modules"
    module_dir.mkdir(exist_ok=True)
    used: set[str] = set()
    for module in region.modules:
        e32 = parse_e32(xip, module)
        path = unique_output_path(module_dir, module.name, used)
        path.write_bytes(rebuild_pe(xip, module, e32))
        if any(damaged(section.data_pointer, section.physical_size) for section in e32.sections):
            ex.warn(f"{module.name} {DAMAGED}")
            damaged_modules.append(str(path.relative_to(ex.out_dir)))
    click.echo(f"  -> {module_dir.name}/ ({len(region.modules)} module(s))")

    damaged_files: list[str] = []
    file_dir = ex.out_dir / f"{stem}.files"
    file_dir.mkdir(exist_ok=True)
    used = set()
    for entry in region.files:
        path = unique_output_path(file_dir, entry.name, used)
        path.write_bytes(file_data(xip, entry))
        if damaged(entry.load_pointer, entry.compressed_size or entry.size):
            ex.warn(f"{entry.name} {DAMAGED}")
            damaged_files.append(str(path.relative_to(ex.out_dir)))
    click.echo(f"  -> {file_dir.name}/ ({len(region.files)} file(s))")

    return {
        "path": f"{stem}.bin",
        "load_base": region.address,
        "size": region.max_length,
        "physlast": region.physlast,
        "modules": len(region.modules),
        "files": len(region.files),
        "damaged_modules": damaged_modules,
        "damaged_files": damaged_files,
    }


def write_volume(ex: Extraction, name: str, fal: FALMap, partition: MBRPartition) -> dict:
    image, present_sectors = read_volume(ex.nand, fal, partition)
    base = {
        "lba_start": partition.lba_start,
        "sector_count": partition.sector_count,
        "present_sectors": present_sectors,
    }
    if present_sectors == 0:
        click.echo(f"  {name} is empty (not written).")
        return base
    ex.write(name, image.data)
    report = check_fat(image)
    if not report.copies_match:
        ex.warn(f"{name}: FAT copies differ (possible unfinished transaction or corrupted data).")
    for problem in report.problems:
        ex.warn(f"{name}: {problem}")
    if report.damaged_metadata:
        ex.warn(f"{name}: {report.damaged_metadata} filesystem metadata sector(s) failed ECC.")
    for path in report.damaged_files:
        ex.warn(f"{name}: {path} {DAMAGED}")
    click.echo(f"  {name}: {report.fat_type}, {report.files} file(s)")
    return base | {
        "damaged_sectors": sorted(image.damaged),
        "fat": asdict(report),
    }


def write_nk_views(ex: Extraction) -> dict:
    fal = ex.read_fal("NK")
    partitions, binfs = read_binfs(ex.nand, fal)
    ex.write("NK.xip.nb0", binfs.xip.data)

    damaged = [(binfs.xip.base + offset, size) for offset, size in binfs.image.damaged_ranges()]
    if damaged:
        ex.warn(f"NK.xip.nb0: {len(damaged)} sector(s) failed ECC.")
    result = {
        "fal": _fal_json(fal),
        "binfs": {
            "lba_start": binfs.partition.lba_start,
            "sector_count": binfs.partition.sector_count,
            "xip_base": binfs.xip.base,
            "xip_size": len(binfs.xip.data),
            "trailing_sectors": binfs.trailing_sectors,
            "damaged_ranges": [list(r) for r in damaged],
        },
        "regions": [write_region(ex, binfs, region) for region in binfs.regions],
    }
    fat = [partition for partition in partitions if partition.partition_type in FAT_TYPES]
    if len(fat) > 1:
        raise FormatError(f"NK MBR contains multiple FAT partitions ({len(fat)}).")
    if len(fat) == 1:
        result["fat_volume"] = write_volume(ex, "NK.fat.img", fal, fat[0])
    return result


def write_dsk_volume(ex: Extraction) -> dict:
    fal = ex.read_fal("DSK")
    partition = find_fat_partition(ex.nand, fal, "DSK")
    result: dict = {"fal": _fal_json(fal)}
    if partition is None:
        click.echo("  DSK partition is empty.")
        return result
    return result | write_volume(ex, "DSK.fat.img", fal, partition)


def extract(source_path: Path, raw_path: Path, out_dir: Path) -> None:
    click.echo(f"Reading partition table from {source_path}...")
    ptb = find_ptb(raw_path)
    click.echo(f"Partition table: page {ptb.page}, {ptb.total_blocks} blocks of {ptb.pages_per_block} pages")

    clean_path = out_dir / "nand.clean.bin"
    click.echo(f"Correcting ECC -> {clean_path.name}")
    with decode_nand(raw_path, clean_path, ptb.pages(ptb.entry("NBT"))) as nand:
        stats = nand.stats
        click.echo(
            f"ECC: {stats.corrected} chunk(s) corrected, {stats.uncorrectable} uncorrectable, "
            f"{len(stats.unverified_pages)} unverified page(s)"
        )
        (out_dir / "ptb.raw").write_bytes(ptb.payload)

        ex = Extraction(nand, ptb, out_dir)
        click.echo("Writing partitions...")
        for entry in ptb.entries:
            ex.write(f"{entry.tag}.raw", nand.pages_data(ptb.pages(entry)))
        click.echo("Writing bootloaders...")
        boot = write_boot_views(ex)
        click.echo("Writing NK...")
        nk = write_nk_views(ex)
        click.echo("Writing DSK...")
        dsk = write_dsk_volume(ex)

    metadata = {
        "input": str(source_path),
        "page_count": nand.page_count,
        "ecc": asdict(stats),
        "ptb": {
            "page": ptb.page,
            "save_count": ptb.save_count,
            "pages_per_block": ptb.pages_per_block,
            "total_blocks": ptb.total_blocks,
            "entries": [asdict(entry) for entry in ptb.entries],
        },
        "boot": boot,
        "nk": nk,
        "dsk": dsk,
        "warnings": ex.warnings,
    }
    (out_dir / "nand_extract.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
    click.echo("  -> nand_extract.json")


@click.command()
@click.argument("raw_nand_image", type=click.Path(exists=True, dir_okay=False))
@click.argument("output_dir", required=False, type=click.Path(file_okay=False))
def main(raw_nand_image: str, output_dir: str | None) -> None:
    """Unpack a raw AIPC NAND image (.img.lz4 or uncompressed) into OUTPUT_DIR."""
    source_path = Path(raw_nand_image)
    out_dir = Path(output_dir) if output_dir else source_path.parent / "nand_extracted"
    out_dir.mkdir(parents=True, exist_ok=True)

    with source_path.open("rb") as fh:
        compressed = fh.read(4) == LZ4_MAGIC
    raw_path = out_dir / "nand.raw.tmp" if compressed else source_path
    try:
        if compressed:
            click.echo(f"Decompressing {source_path}...")
            try:
                with lz4.frame.open(source_path, "rb") as fi, raw_path.open("wb") as fo:
                    shutil.copyfileobj(fi, fo, 1 << 20)
            except RuntimeError as exc:
                raise click.ClickException(f"Failed to decompress LZ4 file {source_path}: {exc}") from exc
        extract(source_path, raw_path, out_dir)
    except FormatError as exc:
        raise click.ClickException(str(exc)) from exc
    finally:
        if compressed:
            raw_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
