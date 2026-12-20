from __future__ import annotations

import itertools
import struct
from dataclasses import dataclass
from pathlib import Path

from . import FormatError
from .nand import RAW_PAGE_SIZE, decode_page, is_damaged, raw_page_count

PTB_MAGIC = b"PTB\x00"
PTB_VERSION = b"01\x00\x00"
PTB_PAYLOAD_SIZE = 0x7F4
PTB_ENTRY_SIZE = 0x30
# The v1.58.2 EBOOT stores the entry table at +0x230. Later versions insert a bad block list and move it to +0x670.
PTB_TABLE_OFFSETS = (0x230, 0x670)
PTB_ENTRY_TAGS = ("NBT", "IPL", "BAK", "UDR", "NK", "DSK", "CFG", "END")


@dataclass(frozen=True)
class PTBEntry:
    tag: str
    start_block: int
    block_count: int


@dataclass(frozen=True)
class PTB:
    page: int
    payload: bytes
    save_count: int
    entries: tuple[PTBEntry, ...]
    pages_per_block: int
    total_blocks: int

    def entry(self, tag: str) -> PTBEntry:
        for entry in self.entries:
            if entry.tag == tag:
                return entry
        raise FormatError(f"Partition table has no {tag} entry.")

    def pages(self, entry: PTBEntry) -> range:
        return range(entry.start_block * self.pages_per_block, (entry.start_block + entry.block_count) * self.pages_per_block)


def parse_entry_table(payload: bytes, table_offset: int) -> tuple[PTBEntry, ...] | None:
    entries = []
    for index, tag in enumerate(PTB_ENTRY_TAGS):
        raw = payload[table_offset + index * PTB_ENTRY_SIZE : table_offset + (index + 1) * PTB_ENTRY_SIZE]
        if raw[4:8].rstrip(b"\x00").decode("latin-1") != tag:
            return None
        start_block, block_count = struct.unpack_from("<II", raw, 0x20)
        entries.append(PTBEntry(tag=tag, start_block=start_block, block_count=block_count))
    return tuple(entries)


def parse_ptb_page(page: int, data: bytes, page_count: int) -> PTB:
    payload = data[:PTB_PAYLOAD_SIZE]
    if payload[:4] != PTB_MAGIC:
        raise FormatError(f"Page {page} has no PTB signature.")
    if payload[4:8] != PTB_VERSION:
        raise FormatError(f"Unsupported PTB version at page {page}.")
    save_sector, save_count = struct.unpack_from("<II", payload, 0x08)
    if save_sector != page:
        raise FormatError(f"PTB at page {page} reports self-location as page {save_sector}.")

    tables = [entries for offset in PTB_TABLE_OFFSETS if (entries := parse_entry_table(payload, offset))]
    if len(tables) != 1:
        raise FormatError(f"PTB at page {page} has no valid entry table.")
    entries = tables[0]

    if entries[0].start_block != 0:
        raise FormatError(f"PTB at page {page} does not start at block 0.")
    if any(entry.block_count == 0 for entry in entries) or any(
        following.start_block < current.start_block + current.block_count for current, following in itertools.pairwise(entries)
    ):
        raise FormatError(f"PTB at page {page} has overlapping or empty partitions.")
    total_blocks = entries[-1].start_block + entries[-1].block_count
    if page_count % total_blocks:
        raise FormatError(f"Image page count ({page_count}) is not divisible by {total_blocks} blocks.")

    return PTB(
        page=page,
        payload=payload,
        save_count=save_count,
        entries=entries,
        pages_per_block=page_count // total_blocks,
        total_blocks=total_blocks,
    )


def find_ptb(raw_path: Path) -> PTB:
    page_count = raw_page_count(raw_path)
    snapshots: list[PTB] = []
    with raw_path.open("rb") as raw:
        for page in range(page_count):
            raw_page = raw.read(RAW_PAGE_SIZE)
            if raw_page[: len(PTB_MAGIC)] != PTB_MAGIC:
                continue
            data, _tags, status = decode_page(raw_page, page)
            if is_damaged(status):
                continue
            try:
                snapshots.append(parse_ptb_page(page, data, page_count))
            except FormatError:
                continue
    if not snapshots:
        raise FormatError("No valid partition table found in image.")

    newest = max(snapshot.save_count for snapshot in snapshots)
    latest = [snapshot for snapshot in snapshots if snapshot.save_count == newest]
    if len({(snapshot.entries, snapshot.pages_per_block) for snapshot in latest}) != 1:
        raise FormatError(f"Conflicting partition tables with save count {newest}.")
    return latest[-1]
