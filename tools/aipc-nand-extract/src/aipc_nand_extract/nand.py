from __future__ import annotations

import mmap
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Self

import bchlib

from . import FormatError

PAGE_SIZE = 0x800
CHUNK_SIZE = 0x200
OOB_SIZE = 0x10
RAW_CHUNK_SIZE = CHUNK_SIZE + OOB_SIZE
CHUNKS_PER_PAGE = PAGE_SIZE // CHUNK_SIZE
RAW_PAGE_SIZE = RAW_CHUNK_SIZE * CHUNKS_PER_PAGE
TAG_SIZE = 4
PAGE_TAGS_SIZE = TAG_SIZE * CHUNKS_PER_PAGE

# BCH over GF(2^13), t=4. Each chunk protects data[0:512] + oob[0:9] with 7 parity bytes at oob[9:16].
_BCH = bchlib.BCH(4, 0x201B)
_PROTECTED_SIZE = CHUNK_SIZE + 9
_ERASED_CHUNK = b"\xFF" * RAW_CHUNK_SIZE
_ERASED_OOB = b"\xFF" * OOB_SIZE
_ERASED_PAGE = b"\xFF" * PAGE_SIZE
_ERASED_SPARE = b"\xFF" * (RAW_PAGE_SIZE - PAGE_SIZE)
_ERASED_TAGS = b"\xFF" * PAGE_TAGS_SIZE

# Ordered from best to worst so max() selects page status and >= UNVERIFIED marks damage.
# NO_ECC applies only to plain boot ROM pages. Unprotected chunks elsewhere become UNVERIFIED.
ERASED = 0
OK = 1
NO_ECC = 2
CORRECTED = 3
UNVERIFIED = 4
UNCORRECTABLE = 5


def is_damaged(status: int) -> bool:
    return status >= UNVERIFIED


@dataclass
class ECCStats:
    ok: int = 0
    corrected: int = 0
    no_ecc: int = 0
    uncorrectable: int = 0
    corrected_chunks: list[dict] = field(default_factory=list)
    uncorrectable_chunks: list[dict] = field(default_factory=list)
    unverified_pages: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class SectorImage:
    data: bytes
    damaged: frozenset[int]

    def is_damaged(self, offset: int, size: int) -> bool:
        if size <= 0:
            return False
        return any(sector in self.damaged for sector in range(offset // PAGE_SIZE, (offset + size - 1) // PAGE_SIZE + 1))

    def damaged_ranges(self) -> list[tuple[int, int]]:
        return [(sector * PAGE_SIZE, PAGE_SIZE) for sector in sorted(self.damaged)]

    def truncate(self, size: int) -> SectorImage:
        return SectorImage(self.data[:size], frozenset(s for s in self.damaged if s * PAGE_SIZE < size))


# ECC-corrected page data is memory-mapped from the clean image file until close. Tags and status stay in memory.
@dataclass
class DecodedNAND:
    page_count: int
    tags: bytearray
    status: bytearray
    stats: ECCStats
    clean: mmap.mmap | None

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def close(self) -> None:
        if self.clean is not None:
            self.clean.close()
            self.clean = None

    def page_tags(self, page: int) -> bytes:
        return bytes(self.tags[page * PAGE_TAGS_SIZE : (page + 1) * PAGE_TAGS_SIZE])

    def page_data(self, page: int) -> bytes:
        assert self.clean is not None
        return self.clean[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]

    def pages_data(self, pages: range) -> bytes:
        assert self.clean is not None
        return self.clean[pages.start * PAGE_SIZE : pages.stop * PAGE_SIZE]

    def assemble(self, pages: Sequence[int | None], also_damaged: Iterable[int] = ()) -> SectorImage:
        data = b"".join(_ERASED_PAGE if page is None else self.page_data(page) for page in pages)
        damaged = {index for index, page in enumerate(pages) if page is not None and is_damaged(self.status[page])}
        return SectorImage(data, frozenset(damaged.union(also_damaged)))


# Return (data, tag, status, flipped_bits) for one 528-byte chunk.
def decode_chunk(raw: bytes) -> tuple[bytes, bytes, int, int]:
    if raw == _ERASED_CHUNK:
        return raw[:CHUNK_SIZE], raw[CHUNK_SIZE : CHUNK_SIZE + TAG_SIZE], ERASED, 0
    oob = raw[CHUNK_SIZE:]
    if oob == _ERASED_OOB:
        return raw[:CHUNK_SIZE], oob[:TAG_SIZE], NO_ECC, 0

    flipped = _BCH.decode(raw[:_PROTECTED_SIZE], raw[_PROTECTED_SIZE:])
    if flipped < 0:
        return raw[:CHUNK_SIZE], oob[:TAG_SIZE], UNCORRECTABLE, 0
    if flipped == 0:
        return raw[:CHUNK_SIZE], oob[:TAG_SIZE], OK, 0
    protected = bytearray(raw[:_PROTECTED_SIZE])
    _BCH.correct(protected, bytearray(raw[_PROTECTED_SIZE:]))
    return bytes(protected[:CHUNK_SIZE]), bytes(protected[CHUNK_SIZE : CHUNK_SIZE + TAG_SIZE]), CORRECTED, flipped


def decode_page(raw: bytes, page: int, stats: ECCStats | None = None, plain: bool = False) -> tuple[bytes, bytes, int]:
    if plain and raw[PAGE_SIZE:] == _ERASED_SPARE:
        data = raw[:PAGE_SIZE]
        if data == _ERASED_PAGE:
            return data, _ERASED_TAGS, ERASED
        if stats is not None:
            stats.no_ecc += CHUNKS_PER_PAGE
        return data, _ERASED_TAGS, NO_ECC

    data = bytearray()
    tags = bytearray()
    statuses: list[int] = []
    for chunk in range(CHUNKS_PER_PAGE):
        chunk_data, tag, status, flipped = decode_chunk(raw[chunk * RAW_CHUNK_SIZE : (chunk + 1) * RAW_CHUNK_SIZE])
        data += chunk_data
        tags += tag
        statuses.append(status)
        if stats is not None:
            if status == OK:
                stats.ok += 1
            elif status == CORRECTED:
                stats.corrected += 1
                stats.corrected_chunks.append({"page": page, "chunk": chunk, "bits": flipped})
            elif status == UNCORRECTABLE:
                stats.uncorrectable += 1
                stats.uncorrectable_chunks.append({"page": page, "chunk": chunk})
    worst = max(statuses)
    if worst != ERASED and (ERASED in statuses or NO_ECC in statuses):
        worst = max(worst, UNVERIFIED)
        if stats is not None:
            stats.unverified_pages.append(page)
    return bytes(data), bytes(tags), worst


def raw_page_count(raw_path: Path) -> int:
    size = raw_path.stat().st_size
    if size == 0 or size % RAW_PAGE_SIZE:
        raise FormatError(f"Image size ({size} bytes) is not a multiple of {RAW_PAGE_SIZE} bytes.")
    return size // RAW_PAGE_SIZE


# plain_pages may use the flat boot ROM layout (2048B data + 64B erased spare).
def decode_nand(raw_path: Path, clean_path: Path, plain_pages: range) -> DecodedNAND:
    page_count = raw_page_count(raw_path)
    tags = bytearray()
    status = bytearray()
    stats = ECCStats()
    with raw_path.open("rb") as raw, clean_path.open("wb") as clean:
        for page in range(page_count):
            data, page_tags, page_status = decode_page(raw.read(RAW_PAGE_SIZE), page, stats, page in plain_pages)
            clean.write(data)
            tags += page_tags
            status.append(page_status)
    with clean_path.open("rb") as fh:
        clean = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
    return DecodedNAND(page_count=page_count, tags=tags, status=status, stats=stats, clean=clean)
