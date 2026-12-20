from __future__ import annotations

import struct
from dataclasses import dataclass, field

from . import FormatError
from .nand import PAGE_TAGS_SIZE, DecodedNAND

# Page tags: chunk 0 = sector, chunk 1 = bad-block/state, chunk 2 = RW write count. See docs/nk/partition-and-ecec-layout.md.
READ_ONLY_SECTOR = bytes.fromhex("fdfffbff")
CAP_TAG = b"Cap "
# Read-write Cap page records are 16 bytes (v1.58.2) or 12 bytes (v1.88).
CAP_RECORD_SIZES = (PAGE_TAGS_SIZE, 12)
_ERASED_TAGS = b"\xFF" * PAGE_TAGS_SIZE

MBR_TABLE_OFFSET = 0x1BE
MBR_ENTRY_SIZE = 0x10
MBR_ENTRY_COUNT = 4
MBR_SIGNATURE = b"\x55\xAA"
PARTITION_TYPE_BINFS = 0x21
EXTENDED_TYPES = (0x05, 0x0F)
FAT_TYPES = (0x01, 0x04, 0x06, 0x0B, 0x0C, 0x0E)


@dataclass
class FALMap:
    # Read-only sector -> page.
    sector_pages: dict[int, int] = field(default_factory=dict)
    # Read-write sector -> (highest write count, page).
    newest: dict[int, tuple[int, int]] = field(default_factory=dict)
    bad_blocks: list[int] = field(default_factory=list)
    read_write_pages: int = 0
    cap_mismatch_blocks: list[int] = field(default_factory=list)
    # Read-write sectors whose highest write count appears on more than one page.
    ambiguous_sectors: set[int] = field(default_factory=set)

    def read_write_page(self, sector: int) -> int | None:
        entry = self.newest.get(sector)
        return entry[1] if entry else None

    def read_write_sector(self, nand: DecodedNAND, sector: int) -> bytes | None:
        page = self.read_write_page(sector)
        return None if page is None else nand.page_data(page)


@dataclass(frozen=True)
class MBRPartition:
    partition_type: int
    lba_start: int
    sector_count: int


def add_read_write(fal: FALMap, tags: bytes, page: int) -> None:
    sector, _state, count = struct.unpack_from("<III", tags, 0)
    fal.read_write_pages += 1
    current = fal.newest.get(sector)
    if current is None or count > current[0]:
        fal.newest[sector] = (count, page)
        fal.ambiguous_sectors.discard(sector)
    elif count == current[0]:
        fal.ambiguous_sectors.add(sector)


def cap_matches(cap: bytes, records: list[tuple[int, bytes]]) -> bool:
    return any(
        all(cap[index * size : (index + 1) * size] == tags[:size] for index, tags in records) for size in CAP_RECORD_SIZES
    )


def read_fal_partition(nand: DecodedNAND, first_block: int, block_count: int, pages_per_block: int) -> FALMap:
    fal = FALMap()
    sector_pages = pages_per_block - 1
    for block in range(first_block, first_block + block_count):
        first_page = block * pages_per_block
        if nand.page_tags(first_page)[5] != 0xFF:
            fal.bad_blocks.append(block)
            continue

        cap_page = first_page + sector_pages
        cap_tags = nand.page_tags(cap_page)
        has_cap = cap_tags[:4] == CAP_TAG
        if not has_cap and cap_tags != _ERASED_TAGS:
            raise FormatError(f"Block {block}: unrecognized tag in Cap page.")
        cap = nand.page_data(cap_page) if has_cap else b""

        read_write: list[tuple[int, bytes]] = []
        for index in range(sector_pages):
            page = first_page + index
            tags = nand.page_tags(page)
            if tags == _ERASED_TAGS:
                continue
            if tags[4:8] != READ_ONLY_SECTOR:
                add_read_write(fal, tags, page)
                read_write.append((index, tags))
                continue
            if not has_cap or cap[index * PAGE_TAGS_SIZE : (index + 1) * PAGE_TAGS_SIZE] != tags:
                raise FormatError(f"Block {block}, page {page}: FAL tags do not match Cap page.")
            sector, = struct.unpack_from("<I", tags, 0)
            if sector in fal.sector_pages:
                raise FormatError(f"Duplicate read-only sector {sector} at pages {fal.sector_pages[sector]} and {page}.")
            fal.sector_pages[sector] = page
        if has_cap and read_write and not cap_matches(cap, read_write):
            fal.cap_mismatch_blocks.append(block)
    return fal


def parse_mbr(sector: bytes, description: str) -> list[MBRPartition]:
    if sector[0x1FE:0x200] != MBR_SIGNATURE:
        raise FormatError(f"{description}: missing partition table signature.")
    partitions = []
    for index in range(MBR_ENTRY_COUNT):
        entry = sector[MBR_TABLE_OFFSET + index * MBR_ENTRY_SIZE : MBR_TABLE_OFFSET + (index + 1) * MBR_ENTRY_SIZE]
        lba_start, sector_count = struct.unpack_from("<II", entry, 8)
        if entry[4] != 0 and sector_count != 0:
            partitions.append(MBRPartition(entry[4], lba_start, sector_count))
    return partitions


def find_fat_partition(nand: DecodedNAND, fal: FALMap, disk: str) -> MBRPartition | None:
    mbr = fal.read_write_sector(nand, 0)
    if mbr is None:
        return None
    partitions = parse_mbr(mbr, f"{disk} MBR")
    if len(partitions) != 1:
        raise FormatError(f"{disk} MBR must contain one partition (found {len(partitions)}).")
    partition = partitions[0]
    if partition.partition_type in EXTENDED_TYPES:
        ebr = fal.read_write_sector(nand, partition.lba_start)
        if ebr is None:
            raise FormatError(f"{disk}: extended partition boot record is missing.")
        logical = [
            entry
            for entry in parse_mbr(ebr, f"{disk} extended boot record")
            if entry.partition_type not in EXTENDED_TYPES
        ]
        if len(logical) != 1:
            raise FormatError(f"{disk}: extended partition must contain one logical partition (found {len(logical)}).")
        entry = logical[0]
        partition = MBRPartition(entry.partition_type, partition.lba_start + entry.lba_start, entry.sector_count)
    if partition.partition_type not in FAT_TYPES:
        raise FormatError(f"{disk}: unsupported partition type 0x{partition.partition_type:02X} (expected FAT).")
    return partition
