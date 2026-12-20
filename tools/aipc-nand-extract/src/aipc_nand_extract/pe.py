from __future__ import annotations

import struct
from dataclasses import dataclass

from . import FormatError
from .cecompress import CECOMPRESS_FLAG
from .rom import XIP, E32Rom, O32Rom, ROMModule, section_data

PE_DOS_HEADER_SIZE = 0x80
PE_OPTIONAL_HEADER_SIZE = 0xE0
PE_FILE_ALIGNMENT = 0x200
PE_SECTION_ALIGNMENT = 0x1000
PE_MACHINE_ARM = 0x1C2
EXPORT_DIRECTORY_SIZE = 0x28
IMPORT_DESCRIPTOR_SIZE = 0x14
MAX_IMPORT_DESCRIPTORS = 64
IMPORT_BY_ORDINAL = 0x80000000
SCN_CNT_CODE = 0x20
SCN_CNT_INITIALIZED_DATA = 0x40
SCN_CNT_UNINITIALIZED_DATA = 0x80
SCN_MEM_READ = 0x40000000
SCN_MEM_WRITE = 0x80000000


@dataclass(frozen=True)
class PESection:
    name: bytes
    rva: int
    virtual_size: int
    characteristics: int
    data: bytes

    @property
    def span(self) -> int:
        return max(self.virtual_size, len(self.data))


def align_up(value: int, alignment: int) -> int:
    return (value + alignment - 1) & ~(alignment - 1)


def section_name(section: O32Rom) -> bytes:
    if section.flags & SCN_CNT_CODE:
        return b".text"
    if section.flags & SCN_CNT_UNINITIALIZED_DATA:
        return b".bss"
    if section.flags & SCN_CNT_INITIALIZED_DATA:
        return b".data" if section.flags & SCN_MEM_WRITE else b".rdata"
    return f".sec{section.index}".encode("ascii")


# An empty descriptor that shares its RVA with a non-empty one adds nothing to the image.
def is_shadowed(section: O32Rom, sections: tuple[O32Rom, ...]) -> bool:
    return section.physical_size == 0 and any(
        other.index != section.index and other.physical_size > 0 and other.rva == section.rva for other in sections
    )


# Places each section at o32_rom.real_address and translates header RVAs (relative to e32_rom.image_base)
# through the owning section. See docs/nk/module-rebuild.md.
class ModuleImage:
    def __init__(self, xip: XIP, module: ROMModule, e32: E32Rom) -> None:
        self.module = module
        self.e32 = e32
        self.sections = [(section, section_data(xip, module, section)) for section in e32.sections if not is_shadowed(section, e32.sections)]
        # Reserve one page below the lowest section for the PE headers.
        self.base = min(section.real_address for section, _ in self.sections) - PE_SECTION_ALIGNMENT

    def _locate(self, rva: int, size: int) -> tuple[O32Rom, bytes]:
        for section, data in self.sections:
            if section.rva <= rva and rva + size <= section.rva + max(section.virtual_size, len(data)):
                return section, data
        raise FormatError(f"{self.module.name}: RVA 0x{rva:X} (+0x{size:X}) is outside the module sections.")

    def read(self, rva: int, size: int) -> bytes:
        section, data = self._locate(rva, size)
        offset = rva - section.rva
        return data[offset : offset + size].ljust(size, b"\x00")

    def u32(self, rva: int) -> int:
        return struct.unpack("<I", self.read(rva, 4))[0]

    def string(self, rva: int, max_len: int = 256) -> bytes:
        section, data = self._locate(rva, 1)
        offset = rva - section.rva
        end = data.find(b"\x00", offset, offset + max_len)
        if end <= offset or not all(0x20 <= byte < 0x7F for byte in data[offset:end]):
            raise FormatError(f"{self.module.name}: non-printable string at RVA 0x{rva:X}.")
        return data[offset:end]

    # Convert a ROM header RVA into an RVA of the rebuilt PE.
    def translate(self, rva: int) -> int:
        section, _ = self._locate(rva, 1)
        return section.real_address + rva - section.rva - self.base

    def pe_sections(self) -> list[PESection]:
        return [
            PESection(
                name=section_name(section),
                rva=section.real_address - self.base,
                virtual_size=max(section.virtual_size, len(data)),
                characteristics=section.flags & ~CECOMPRESS_FLAG,
                data=data,
            )
            for section, data in self.sections
        ]


class Blob:
    def __init__(self, rva: int) -> None:
        self.rva = rva
        self.data = bytearray()

    def add(self, data: bytes, alignment: int = 4) -> int:
        self.data += bytes(align_up(len(self.data), alignment) - len(self.data))
        rva = self.rva + len(self.data)
        self.data += data
        return rva


def build_export_section(image: ModuleImage, rva: int) -> bytes:
    export_rva, export_size = image.e32.export_unit
    (_flags, timestamp, major, minor, name_rva, ordinal_base, function_count, name_count,
     function_table, name_table, ordinal_table) = struct.unpack("<IIHHIIIIIII", image.read(export_rva, EXPORT_DIRECTORY_SIZE))

    names = [image.string(image.u32(name_table + index * 4)) for index in range(name_count)]
    ordinals = image.read(ordinal_table, name_count * 2)
    dll_name = image.string(name_rva)

    blob = Blob(rva)
    blob.add(bytes(EXPORT_DIRECTORY_SIZE))
    new_functions = blob.add(bytes(function_count * 4))
    for index in range(function_count):
        function = image.u32(function_table + index * 4)
        if export_rva <= function < export_rva + export_size:
            # A forwarder points to a "DLL.Function" string inside the export directory.
            function = blob.add(image.string(function) + b"\x00", 1)
        elif function:
            function = image.translate(function)
        struct.pack_into("<I", blob.data, new_functions - rva + index * 4, function)
    new_names = blob.add(bytes(name_count * 4))
    new_ordinals = blob.add(ordinals)
    new_dll_name = blob.add(dll_name + b"\x00", 1)
    for index, name in enumerate(names):
        struct.pack_into("<I", blob.data, new_names - rva + index * 4, blob.add(name + b"\x00", 1))
    struct.pack_into(
        "<IIHHIIIIIII", blob.data, 0, 0, timestamp, major, minor, new_dll_name, ordinal_base,
        function_count, name_count, new_functions, new_names, new_ordinals,
    )
    return bytes(blob.data)


def build_import_section(image: ModuleImage, rva: int) -> bytes:
    import_rva, import_size = image.e32.import_unit
    descriptors = []
    for index in range(min(import_size // IMPORT_DESCRIPTOR_SIZE, MAX_IMPORT_DESCRIPTORS)):
        descriptor = struct.unpack("<5I", image.read(import_rva + index * IMPORT_DESCRIPTOR_SIZE, IMPORT_DESCRIPTOR_SIZE))
        if descriptor == (0, 0, 0, 0, 0):
            break
        descriptors.append(descriptor)
    else:
        raise FormatError(f"{image.module.name}: unterminated import directory.")
    if not descriptors:
        raise FormatError(f"{image.module.name}: empty import directory.")

    blob = Blob(rva)
    blob.add(bytes((len(descriptors) + 1) * IMPORT_DESCRIPTOR_SIZE))
    for index, (original_first_thunk, timestamp, forwarder, name_rva, first_thunk) in enumerate(descriptors):
        if not image.string(name_rva).lower().endswith(b".dll"):
            raise FormatError(f"{image.module.name}: import descriptor {index} does not name a DLL.")
        new_thunks = 0
        if original_first_thunk:
            thunks = []
            while thunk := image.u32(original_first_thunk + len(thunks) * 4):
                thunks.append(thunk if thunk & IMPORT_BY_ORDINAL else image.translate(thunk))
            new_thunks = blob.add(struct.pack(f"<{len(thunks) + 1}I", *thunks, 0))
        struct.pack_into(
            "<5I", blob.data, index * IMPORT_DESCRIPTOR_SIZE,
            new_thunks, timestamp, forwarder, image.translate(name_rva), image.translate(first_thunk),
        )
    return bytes(blob.data)


def rebuild_pe(xip: XIP, module: ROMModule, e32: E32Rom) -> bytes:
    image = ModuleImage(xip, module, e32)
    sections = image.pe_sections()
    end = align_up(max(section.rva + section.span for section in sections), PE_SECTION_ALIGNMENT)

    export_rva = export_size = 0
    if e32.export_unit[0]:
        export_rva = end
        data = build_export_section(image, export_rva)
        export_size = len(data)
        sections.append(PESection(b".edata", export_rva, export_size, SCN_CNT_INITIALIZED_DATA | SCN_MEM_READ, data))
        end = align_up(export_rva + export_size, PE_SECTION_ALIGNMENT)

    import_rva = import_size = 0
    if e32.import_unit[0]:
        import_rva = end
        data = build_import_section(image, import_rva)
        import_size = len(data)
        sections.append(PESection(b".idata", import_rva, import_size, SCN_CNT_INITIALIZED_DATA | SCN_MEM_READ, data))

    sections.sort(key=lambda section: section.rva)
    entry = image.translate(e32.entry_rva) if e32.entry_rva else 0
    return build_pe(e32, image.base, entry, sections, export_rva, export_size, import_rva, import_size)


def build_pe(
    e32: E32Rom,
    image_base: int,
    entry: int,
    sections: list[PESection],
    export_rva: int,
    export_size: int,
    import_rva: int,
    import_size: int,
) -> bytes:
    headers_size = align_up(PE_DOS_HEADER_SIZE + 4 + 20 + PE_OPTIONAL_HEADER_SIZE + len(sections) * 40, PE_FILE_ALIGNMENT)

    layouts: list[tuple[PESection, int, int]] = []
    cursor = headers_size
    for section in sections:
        raw_size = align_up(len(section.data), PE_FILE_ALIGNMENT)
        layouts.append((section, cursor if raw_size else 0, raw_size))
        cursor += raw_size

    pe = bytearray(cursor)
    pe[:2] = b"MZ"
    struct.pack_into("<I", pe, 0x3C, PE_DOS_HEADER_SIZE)
    pe[PE_DOS_HEADER_SIZE : PE_DOS_HEADER_SIZE + 4] = b"PE\x00\x00"

    coff = PE_DOS_HEADER_SIZE + 4
    struct.pack_into("<HHIIIHH", pe, coff, PE_MACHINE_ARM, len(sections), e32.timestamp, 0, 0, PE_OPTIONAL_HEADER_SIZE, e32.image_flags)

    optional = coff + 20
    code_size = sum(raw_size for section, _, raw_size in layouts if section.characteristics & SCN_CNT_CODE)
    data_size = sum(raw_size for section, _, raw_size in layouts if section.characteristics & SCN_CNT_INITIALIZED_DATA)
    base_of_code = next((s.rva for s in sections if s.characteristics & SCN_CNT_CODE), 0)
    base_of_data = next(
        (s.rva for s in sections if s.characteristics & SCN_CNT_INITIALIZED_DATA and not s.characteristics & SCN_CNT_CODE), 0
    )
    size_of_image = align_up(max(s.rva + align_up(s.span, PE_SECTION_ALIGNMENT) for s in sections), PE_SECTION_ALIGNMENT)

    struct.pack_into("<HBBIIIIII", pe, optional, 0x10B, 0, 0, code_size, data_size, 0, entry, base_of_code, base_of_data)
    struct.pack_into("<III", pe, optional + 0x1C, image_base, PE_SECTION_ALIGNMENT, PE_FILE_ALIGNMENT)
    struct.pack_into("<HHHHHH", pe, optional + 0x28, 5, 0, 0, 0, e32.subsystem_major, e32.subsystem_minor)
    struct.pack_into("<III", pe, optional + 0x38, size_of_image, headers_size, 0)
    struct.pack_into("<HH", pe, optional + 0x44, e32.subsystem, 0)
    struct.pack_into("<IIIIII", pe, optional + 0x48, e32.stack_max, 0x1000, 0x100000, 0x1000, 0, 16)
    struct.pack_into("<IIII", pe, optional + 0x60, export_rva, export_size, import_rva, import_size)

    headers = optional + PE_OPTIONAL_HEADER_SIZE
    for index, (section, raw_pointer, raw_size) in enumerate(layouts):
        header = headers + index * 40
        pe[header : header + 8] = section.name[:8].ljust(8, b"\x00")
        struct.pack_into("<IIIIIIHHI", pe, header + 8, section.virtual_size, section.rva, raw_size, raw_pointer, 0, 0, 0, 0, section.characteristics)
        if raw_size:
            pe[raw_pointer : raw_pointer + len(section.data)] = section.data
    return bytes(pe)
