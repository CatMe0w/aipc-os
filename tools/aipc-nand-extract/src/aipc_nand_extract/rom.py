from __future__ import annotations

import struct
from dataclasses import dataclass

from . import FormatError
from .cecompress import CECOMPRESS_FLAG, decompress_cecompress

ECEC_MAGIC_OFFSET = 0x40
ECEC_MAGIC = b"ECEC"
ROMHDR_SIZE = 0x54
ROM_MODULE_ENTRY_SIZE = 0x20
ROM_FILE_ENTRY_SIZE = 0x1C
ROMPID_NAME_SIZE = 24
CHAIN_EXTENSION_NAME = "chain information"
CHAIN_ENTRY_SIZE = 0x10
E32_ROM_SIZE = 0x70
O32_ROM_SIZE = 0x18
MAX_E32_OBJECTS = 16
MAX_EXTENSIONS = 64
ARM_CPU_TYPE = 0x1C2


# Flat XIP image with byte 0 mapped at virtual address base.
@dataclass(frozen=True)
class XIP:
    data: bytes
    base: int

    def offset(self, address: int, size: int = 1) -> int:
        offset = address - self.base
        if offset < 0 or size < 0 or offset + size > len(self.data):
            raise FormatError(f"Address 0x{address:08X} (+0x{size:X}) is outside the XIP image.")
        return offset

    def read(self, address: int, size: int) -> bytes:
        offset = self.offset(address, size)
        return self.data[offset : offset + size]

    def unpack(self, fmt: str, address: int) -> tuple:
        return struct.unpack(fmt, self.read(address, struct.calcsize(fmt)))

    def c_string(self, address: int, max_len: int = 256) -> str:
        offset = self.offset(address)
        end = self.data.find(b"\x00", offset, offset + max_len)
        if end < 0:
            raise FormatError(f"Unterminated string at 0x{address:08X}.")
        raw = self.data[offset:end]
        if not raw or raw[0] < 0x21 or not all(0x20 <= byte < 0x7F for byte in raw):
            raise FormatError(f"Non-printable name at 0x{address:08X}.")
        return raw.decode("ascii")


@dataclass(frozen=True)
class ROMHDR:
    address: int
    physfirst: int
    physlast: int
    nummods: int
    numfiles: int
    cpu_type: int
    extensions: int

    @property
    def module_table(self) -> int:
        return self.address + ROMHDR_SIZE

    @property
    def file_table(self) -> int:
        return self.module_table + self.nummods * ROM_MODULE_ENTRY_SIZE


@dataclass(frozen=True)
class ROMModule:
    name: str
    e32_pointer: int
    o32_pointer: int


@dataclass(frozen=True)
class ROMFile:
    name: str
    size: int
    compressed_size: int
    load_pointer: int


@dataclass(frozen=True)
class O32Rom:
    index: int
    virtual_size: int
    rva: int
    physical_size: int
    data_pointer: int
    real_address: int
    flags: int


@dataclass(frozen=True)
class E32Rom:
    image_flags: int
    entry_rva: int
    subsystem_major: int
    subsystem_minor: int
    stack_max: int
    timestamp: int
    export_unit: tuple[int, int]
    import_unit: tuple[int, int]
    subsystem: int
    sections: tuple[O32Rom, ...]


@dataclass(frozen=True)
class ChainEntry:
    address: int
    max_length: int


@dataclass(frozen=True)
class Region:
    index: int
    address: int
    max_length: int
    physlast: int
    modules: tuple[ROMModule, ...]
    files: tuple[ROMFile, ...]


def parse_romhdr(xip: XIP, region_address: int) -> ROMHDR:
    magic, romhdr_address, romhdr_offset = xip.unpack("<4sII", region_address + ECEC_MAGIC_OFFSET)
    if magic != ECEC_MAGIC:
        raise FormatError(f"Missing ECEC signature at 0x{region_address:08X}.")
    if romhdr_address - romhdr_offset != region_address:
        raise FormatError(f"Inconsistent ROMHDR address and offset in ECEC header at 0x{region_address:08X}.")
    fields = xip.unpack("<21I", romhdr_address)
    romhdr = ROMHDR(
        address=romhdr_address,
        physfirst=fields[2],
        physlast=fields[3],
        nummods=fields[4],
        numfiles=fields[12],
        cpu_type=fields[17] & 0xFFFF,
        extensions=fields[18],
    )
    if romhdr.physfirst != region_address or romhdr.physlast <= romhdr.physfirst:
        raise FormatError(f"ROMHDR at 0x{romhdr_address:08X} has invalid bounds for region 0x{region_address:08X}.")
    if romhdr.cpu_type != ARM_CPU_TYPE:
        raise FormatError(f"Unsupported CPU type 0x{romhdr.cpu_type:04X} in ROMHDR at 0x{romhdr_address:08X} (expected ARM).")
    return romhdr


# Return (pdata, length) of the named ROMPID extension.
def find_extension(xip: XIP, romhdr: ROMHDR, name: str) -> tuple[int, int]:
    address = romhdr.extensions
    for _ in range(MAX_EXTENSIONS):
        if address == 0:
            break
        raw_name = xip.read(address, ROMPID_NAME_SIZE)
        _type, pdata, length, _reserved, next_address = xip.unpack("<5I", address + ROMPID_NAME_SIZE)
        if raw_name.split(b"\x00", 1)[0] == name.encode("ascii"):
            return pdata, length
        address = next_address
    raise FormatError(f"ROMHDR at 0x{romhdr.address:08X} has no '{name}' extension.")


def parse_chain(xip: XIP) -> list[ChainEntry]:
    first = parse_romhdr(xip, xip.base)
    pdata, length = find_extension(xip, first, CHAIN_EXTENSION_NAME)
    if length % CHAIN_ENTRY_SIZE:
        raise FormatError("XIP chain table has a partial entry.")

    chain: list[ChainEntry] = []
    for entry in range(length // CHAIN_ENTRY_SIZE):
        address, max_length, order, flags, reserved = xip.unpack("<IIHHI", pdata + entry * CHAIN_ENTRY_SIZE)
        if address == 0:
            if (max_length, order, flags, reserved) != (0, 0, 0, 0):
                raise FormatError("XIP chain table has a non-zero entry with address 0.")
            continue
        chain.append(ChainEntry(address, max_length))
    if not chain or chain[0].address != xip.base:
        raise FormatError("XIP chain table does not start with the first region.")
    return chain


def xip_chain(data: bytes) -> tuple[int, list[ChainEntry]]:
    if data[ECEC_MAGIC_OFFSET : ECEC_MAGIC_OFFSET + 4] != ECEC_MAGIC:
        raise FormatError("BINFS partition does not start with an XIP region.")
    romhdr_address, romhdr_offset = struct.unpack_from("<II", data, ECEC_MAGIC_OFFSET + 4)
    base = romhdr_address - romhdr_offset
    return base, parse_chain(XIP(data, base))


def parse_regions(xip: XIP, chain: list[ChainEntry] | None = None) -> list[Region]:
    regions: list[Region] = []
    for entry in chain if chain is not None else parse_chain(xip):
        xip.offset(entry.address, entry.max_length)
        romhdr = parse_romhdr(xip, entry.address)
        if romhdr.physlast > entry.address + entry.max_length:
            raise FormatError(f"ROMHDR at 0x{romhdr.address:08X} extends past its XIP chain entry.")
        regions.append(
            Region(
                index=len(regions),
                address=entry.address,
                max_length=entry.max_length,
                physlast=romhdr.physlast,
                modules=parse_modules(xip, romhdr),
                files=parse_files(xip, romhdr),
            )
        )
    return regions


def parse_modules(xip: XIP, romhdr: ROMHDR) -> tuple[ROMModule, ...]:
    modules = []
    for index in range(romhdr.nummods):
        name_pointer, e32_pointer, o32_pointer = xip.unpack("<3I", romhdr.module_table + index * ROM_MODULE_ENTRY_SIZE + 0x10)
        modules.append(ROMModule(xip.c_string(name_pointer), e32_pointer, o32_pointer))
    return tuple(modules)


def parse_files(xip: XIP, romhdr: ROMHDR) -> tuple[ROMFile, ...]:
    files = []
    for index in range(romhdr.numfiles):
        size, compressed_size, name_pointer, load_pointer = xip.unpack("<4I", romhdr.file_table + index * ROM_FILE_ENTRY_SIZE + 0x0C)
        files.append(ROMFile(xip.c_string(name_pointer), size, compressed_size, load_pointer))
    return tuple(files)


def parse_e32(xip: XIP, module: ROMModule) -> E32Rom:
    raw = xip.read(module.e32_pointer, E32_ROM_SIZE)
    (
        object_count,
        image_flags,
        entry_rva,
        subsystem_major,
        subsystem_minor,
        stack_max,
        timestamp,
        export_rva,
        export_size,
        import_rva,
        import_size,
        subsystem,
    ) = struct.unpack("<HHI4xHHI12xIIIII56xH2x", raw)
    if not 1 <= object_count <= MAX_E32_OBJECTS:
        raise FormatError(f"{module.name}: invalid section count ({object_count}).")

    sections = tuple(
        O32Rom(index, *xip.unpack("<6I", module.o32_pointer + index * O32_ROM_SIZE)) for index in range(object_count)
    )
    return E32Rom(
        image_flags=image_flags,
        entry_rva=entry_rva,
        subsystem_major=subsystem_major,
        subsystem_minor=subsystem_minor,
        stack_max=stack_max,
        timestamp=timestamp,
        export_unit=(export_rva, export_size),
        import_unit=(import_rva, import_size),
        subsystem=subsystem,
        sections=sections,
    )


def section_data(xip: XIP, module: ROMModule, section: O32Rom) -> bytes:
    if section.physical_size == 0:
        return b""
    stored = xip.read(section.data_pointer, section.physical_size)
    if not section.flags & CECOMPRESS_FLAG:
        return stored
    try:
        return decompress_cecompress(stored, section.virtual_size)
    except FormatError as exc:
        raise FormatError(f"{module.name}: failed to decompress section {section.index}: {exc}") from exc


def file_data(xip: XIP, entry: ROMFile) -> bytes:
    if entry.compressed_size == 0 or entry.compressed_size == entry.size:
        return xip.read(entry.load_pointer, entry.size)
    stored = xip.read(entry.load_pointer, entry.compressed_size)
    try:
        expanded = decompress_cecompress(stored, entry.size)
    except FormatError as exc:
        raise FormatError(f"{entry.name}: decompression failed: {exc}") from exc
    if len(expanded) != entry.size:
        raise FormatError(f"{entry.name}: decompressed to {len(expanded)} bytes, expected {entry.size}.")
    return expanded
