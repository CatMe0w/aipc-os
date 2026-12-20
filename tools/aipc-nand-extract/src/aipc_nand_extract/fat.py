from __future__ import annotations

import struct
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field

from . import FormatError
from .fal import FALMap, MBRPartition
from .nand import PAGE_SIZE, DecodedNAND, SectorImage

DIR_ENTRY_SIZE = 32
ATTR_VOLUME_ID = 0x08
ATTR_DIRECTORY = 0x10
ATTR_LONG_NAME = 0x0F
FAT12_MAX_CLUSTERS = 4084
FAT16_MAX_CLUSTERS = 65524
MAX_DEPTH = 32
MAX_PROBLEMS = 50


@dataclass
class FATReport:
    fat_type: str = ""
    copies_match: bool = True
    files: int = 0
    bytes: int = 0
    problems: list[str] = field(default_factory=list)
    damaged_files: list[str] = field(default_factory=list)
    damaged_metadata: int = 0

    def problem(self, text: str) -> None:
        if len(self.problems) < MAX_PROBLEMS:
            self.problems.append(text)


@dataclass(frozen=True)
class Geometry:
    bytes_per_sector: int
    sectors_per_cluster: int
    reserved: int
    fat_count: int
    fat_size: int
    root_sectors: int
    clusters: int
    fat_type: str
    root_cluster: int

    @property
    def cluster_size(self) -> int:
        return self.sectors_per_cluster * self.bytes_per_sector

    @property
    def root_start(self) -> int:
        return self.reserved + self.fat_count * self.fat_size

    @property
    def data_start(self) -> int:
        return self.root_start + self.root_sectors

    def cluster_offset(self, cluster: int) -> int:
        return (self.data_start + (cluster - 2) * self.sectors_per_cluster) * self.bytes_per_sector


@dataclass(frozen=True)
class Entry:
    path: str
    is_directory: bool
    size: int
    clusters: list[int]


def read_volume(nand: DecodedNAND, fal: FALMap, partition: MBRPartition) -> tuple[SectorImage, int]:
    sectors = range(partition.lba_start, partition.lba_start + partition.sector_count)
    pages = [fal.read_write_page(sector) for sector in sectors]
    ambiguous = [index for index, sector in enumerate(sectors) if sector in fal.ambiguous_sectors]
    return nand.assemble(pages, ambiguous), sum(page is not None for page in pages)


def parse_geometry(data: bytes) -> Geometry:
    if data[0x1FE:0x200] != b"\x55\xAA":
        raise FormatError("Missing FAT boot sector signature.")
    bytes_per_sector, sectors_per_cluster, reserved, fat_count, root_entries, total16, _media, fat_size16 = struct.unpack_from(
        "<HBHBHHBH", data, 11
    )
    total = total16 or struct.unpack_from("<I", data, 32)[0]
    fat_size = fat_size16 or struct.unpack_from("<I", data, 36)[0]
    if bytes_per_sector == 0 or sectors_per_cluster == 0 or fat_count == 0 or fat_size == 0:
        raise FormatError("Invalid FAT boot sector geometry.")
    root_sectors = (root_entries * DIR_ENTRY_SIZE + bytes_per_sector - 1) // bytes_per_sector
    clusters = (total - reserved - fat_count * fat_size - root_sectors) // sectors_per_cluster
    if clusters <= 0:
        raise FormatError("Invalid FAT boot sector geometry.")
    if clusters <= FAT12_MAX_CLUSTERS:
        fat_type = "FAT12"
    elif clusters <= FAT16_MAX_CLUSTERS:
        fat_type = "FAT16"
    else:
        fat_type = "FAT32"
    root_cluster = struct.unpack_from("<I", data, 44)[0] if fat_type == "FAT32" else 0
    return Geometry(bytes_per_sector, sectors_per_cluster, reserved, fat_count, fat_size, root_sectors, clusters, fat_type, root_cluster)


class FATReader:
    def __init__(self, data: bytes, geometry: Geometry, problem: Callable[[str], None]) -> None:
        self.data = data
        self.geometry = geometry
        self.problem = problem
        fat_bytes = geometry.fat_size * geometry.bytes_per_sector
        start = geometry.reserved * geometry.bytes_per_sector
        entry_size = 4 if geometry.fat_type == "FAT32" else 2
        count = geometry.clusters + 2
        if start + geometry.fat_count * fat_bytes > len(data) or count * entry_size > fat_bytes:
            raise FormatError("Volume is truncated before the end of its FAT tables.")
        self.copies = [data[start + n * fat_bytes : start + (n + 1) * fat_bytes] for n in range(geometry.fat_count)]
        if geometry.fat_type == "FAT32":
            self.fat = [value & 0x0FFFFFFF for value in struct.unpack_from(f"<{count}I", self.copies[0])]
            self.end = 0x0FFFFFF8
        else:
            self.fat = list(struct.unpack_from(f"<{count}H", self.copies[0]))
            self.end = 0xFFF8

    def chain(self, start: int, path: str) -> list[int]:
        clusters: list[int] = []
        seen: set[int] = set()
        cluster = start
        while 2 <= cluster < self.end:
            if cluster in seen or cluster >= self.geometry.clusters + 2:
                self.problem(f"{path}: broken cluster chain at cluster {cluster}.")
                return clusters
            seen.add(cluster)
            clusters.append(cluster)
            cluster = self.fat[cluster]
        if cluster < self.end:
            self.problem(f"{path}: broken cluster chain at cluster {cluster}.")
        return clusters

    def cluster_bytes(self, clusters: list[int]) -> bytes:
        size = self.geometry.cluster_size
        return b"".join(self.data[self.geometry.cluster_offset(c) : self.geometry.cluster_offset(c) + size] for c in clusters)

    def root(self) -> tuple[bytes, list[int]]:
        geometry = self.geometry
        if geometry.fat_type == "FAT32":
            clusters = self.chain(geometry.root_cluster, "/")
            return self.cluster_bytes(clusters), clusters
        start = geometry.root_start * geometry.bytes_per_sector
        return self.data[start : start + geometry.root_sectors * geometry.bytes_per_sector], []

    def entries(self, raw: bytes, path: str = "", depth: int = 0) -> Iterator[Entry]:
        fat32 = self.geometry.fat_type == "FAT32"
        for offset in range(0, len(raw) - DIR_ENTRY_SIZE + 1, DIR_ENTRY_SIZE):
            entry = raw[offset : offset + DIR_ENTRY_SIZE]
            if entry[0] == 0:
                return
            attributes = entry[11]
            # TFAT placeholder entries (DONT_DEL.nnn) set ATTR_VOLUME_ID and are skipped here.
            if entry[0] == 0xE5 or attributes == ATTR_LONG_NAME or attributes & ATTR_VOLUME_ID:
                continue
            stem = entry[0:8].decode("latin-1").rstrip()
            extension = entry[8:11].decode("latin-1").rstrip()
            name = f"{stem}.{extension}" if extension else stem
            if name in (".", ".."):
                continue
            start = struct.unpack_from("<H", entry, 26)[0] | (struct.unpack_from("<H", entry, 20)[0] << 16 if fat32 else 0)
            full = f"{path}/{name}"
            item = Entry(full, bool(attributes & ATTR_DIRECTORY), struct.unpack_from("<I", entry, 28)[0], self.chain(start, full) if start else [])
            yield item
            if item.is_directory and depth < MAX_DEPTH:
                yield from self.entries(self.cluster_bytes(item.clusters), full, depth + 1)


def check_fat(image: SectorImage) -> FATReport:
    report = FATReport()
    try:
        geometry = parse_geometry(image.data)
    except FormatError as exc:
        report.problems.append(str(exc))
        return report
    report.fat_type = geometry.fat_type
    if geometry.fat_type == "FAT12":
        report.problems.append("FAT12 volumes are not checked.")
        return report

    try:
        reader = FATReader(image.data, geometry, report.problem)
    except FormatError as exc:
        report.problems.append(str(exc))
        return report
    report.copies_match = all(copy == reader.copies[0] for copy in reader.copies[1:])
    metadata_end = geometry.data_start * geometry.bytes_per_sector
    report.damaged_metadata = sum(1 for sector in image.damaged if sector * PAGE_SIZE < metadata_end)

    root, root_clusters = reader.root()
    used: Counter[int] = Counter(root_clusters)
    for entry in reader.entries(root):
        used.update(entry.clusters)
        if any(image.is_damaged(geometry.cluster_offset(c), geometry.cluster_size) for c in entry.clusters):
            report.damaged_files.append(entry.path)
        if entry.is_directory:
            continue
        report.files += 1
        report.bytes += entry.size
        if (entry.size + geometry.cluster_size - 1) // geometry.cluster_size != len(entry.clusters):
            report.problem(f"{entry.path}: file size does not match cluster chain length.")

    cross_linked = sum(1 for count in used.values() if count > 1)
    if cross_linked:
        report.problem(f"{cross_linked} cross-linked cluster(s).")
    lost = sum(1 for cluster in range(2, geometry.clusters + 2) if reader.fat[cluster] != 0 and cluster not in used)
    if lost:
        report.problem(f"{lost} orphaned cluster(s).")
    return report
