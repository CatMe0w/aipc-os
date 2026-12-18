from __future__ import annotations

import struct

from lz4.frame import LZ4FrameCompressor

from .images import resolve

PAGE_DATA = 2048
PAGE_SPARE = 64
PAGE_RAW = PAGE_DATA + PAGE_SPARE

BLOCK_PAGES = 64
PAYLOAD_MAX = (BLOCK_PAGES - 1) * PAGE_DATA

# Always the 1.88 DDR init sequence. It is safe on devices with older firmware.
FIRMWARE = "1.88"

# Must match stub/Makefile and stub/stub.h.
BLOCK0_BASE, BLOCK0_CMD = 0x30110000, 0x30113000
B0_CURRENT, B0_IMAGE, B0_PAYLOAD = 0x31000000, 0x31040000, 0x310C0000
BACKUP_BASE, BACKUP_CMD = 0x30118000, 0x3011B000
BACKUP_BUF = 0x31000000
BACKUP_MAX_PAGES = 4096
RESTORE_BASE, RESTORE_CMD = 0x3011C000, 0x3011F000

EXEC_TIMEOUT = 15.0

# Negative codes come from baremetal/lib/nand.h. The stubs add the positive one.
ERRORS = {
    -1: "NAND timed out",
    -2: "NAND timed out",
    -3: "transfer timed out",
    -4: "transfer timed out",
    -11: "NAND reported a failure",
    0xDEAD: "device did not respond",
}

HEADER_ERRORS = (-20, -21, -22)
PAYLOAD_TOO_LARGE = -23

# Must match classify() in baremetal/aipc-boot/sysinfo.c.
BANNER = b"openNBOOT"
BANNER_MAX = 31
SCAN_MIN_PAGES, SCAN_MAX_PAGES = 8, 31


class NandError(RuntimeError):
    pass


class WriteFailed(NandError):
    pass


def _banner(data: bytes, start: int) -> str:
    end = start
    while end < len(data) and end - start < BANNER_MAX and 0x20 <= data[end] < 0x7F:
        end += 1
    return data[start:end].decode("ascii")


def _error(rc: int) -> str:
    return ERRORS.get(rc, f"error {rc}")


def payload_name(payload: bytes, source) -> str:
    if payload.count(BANNER) == 1:
        return _banner(payload, payload.index(BANNER))
    raise NandError(f"{source}: not an openNBOOT image.")


# The banner of the openNBOOT in a raw image of block 0, or None.
def installed_name(block: bytes) -> str | None:
    pages = block[0x0D] if block[4:12] == b"ANYKA382" else 0
    pages = min(max(pages, SCAN_MIN_PAGES), SCAN_MAX_PAGES)
    data = b"".join(block[p * PAGE_RAW:p * PAGE_RAW + PAGE_DATA]
                    for p in range(1, pages + 1))
    at = data.find(BANNER)
    return None if at < 0 else _banner(data, at)


def connect():
    from ak7802_usbboot.transport import find_device
    from aipc_ddr_init.cli import ddr_init

    dev = find_device(wait=True)
    ddr_init(dev, firmware=FIRMWARE, stub=resolve("ddr_init_v1_88.bin"))
    return dev


def id_hex(nand_id: int) -> str:
    return nand_id.to_bytes(4, "little").hex()


def size_text(pages: int) -> str:
    mb = pages * PAGE_DATA // (1024 * 1024)
    return f"{mb // 1024} GB" if mb >= 1024 and mb % 1024 == 0 else f"{mb} MB"


def xxh32(data: bytes) -> int:
    lz4 = LZ4FrameCompressor(content_checksum=True)
    frame = lz4.begin() + lz4.compress(data) + lz4.flush()
    return int.from_bytes(frame[-4:], "little")


def check_buffer(dev, addr: int) -> None:
    probe = bytes(range(256)) * 8
    dev.write_mem(addr, probe)
    if dev.read_mem(addr, len(probe)) != probe:
        raise NandError("DDR initialization failed.")


def confirm(prompt: str, word: str = "yes") -> bool:
    try:
        return input(f"{prompt}\nType '{word}' to proceed: ").strip() == word
    except (EOFError, KeyboardInterrupt):
        print()
        return False


def warn(text: str) -> bool:
    print(f"Warning: {text}")
    try:
        return input("Proceed anyway? [y/N] ").strip().lower() == "y"
    except (EOFError, KeyboardInterrupt):
        print()
        return False


# Every check of an image runs on the device, in baremetal/lib/block0.c.
class Block0:
    READ, BUILD, CHECK, WRITE = range(4)
    CHECK_STEP, ERASE_STEP, PROGRAM_STEP, READBACK_STEP, COMPARE_STEP = range(5)

    def __init__(self, dev) -> None:
        self.dev = dev
        dev.write_mem(BLOCK0_BASE, resolve("nf_block0.bin").read_bytes())
        check_buffer(dev, B0_CURRENT)

    def _run(self, mode: int, row: int = 0, length: int = 0):
        self.dev.write_mem(BLOCK0_CMD, struct.pack("<4I", mode, row, length, 0xDEAD))
        self.dev.execute(BLOCK0_BASE, wait=True, timeout=EXEC_TIMEOUT)
        rc, nand_id, *result = struct.unpack(
            "<i7I", self.dev.read_mem(BLOCK0_CMD + 12, 32))
        return rc, nand_id, result

    def read(self, row: int) -> tuple[bytes, int]:
        rc, nand_id, _ = self._run(self.READ, row)
        if rc:
            raise NandError(f"Could not read NAND block 0 ({_error(rc)}).")
        return self.dev.read_mem(B0_CURRENT, BLOCK_PAGES * PAGE_RAW), nand_id

    def build(self, payload: bytes) -> None:
        self.dev.write_mem(B0_PAYLOAD, payload)
        rc, _, _ = self._run(self.BUILD, length=len(payload))
        if rc == PAYLOAD_TOO_LARGE:
            raise NandError(
                f"openNBOOT image is too large ({len(payload)} bytes, maximum "
                f"{PAYLOAD_MAX} bytes). The NAND was not modified."
            )
        if rc in HEADER_ERRORS:
            raise NandError(
                "NAND block 0 does not contain a valid boot header. "
                "A bootloader cannot be written without this header. "
                "The NAND was not modified."
            )
        if rc:
            raise NandError(
                f"Failed to prepare NAND block 0 ({_error(rc)}). "
                f"The NAND was not modified."
            )

    def check(self, image: bytes, name: str) -> None:
        self.dev.write_mem(B0_IMAGE, image)
        rc, _, _ = self._run(self.CHECK)
        if rc in HEADER_ERRORS:
            raise NandError(f"{name}: not a valid bootloader backup.")
        if rc:
            raise NandError(f"{name}: could not verify image ({_error(rc)}).")

    def write(self, row: int) -> None:
        rc, _, (step, status, _, _, _, _) = self._run(self.WRITE, row)
        if rc == 0:
            return
        if step == self.CHECK_STEP:
            raise NandError("Invalid bootloader image.")
        if step == self.COMPARE_STEP:
            raise WriteFailed(
                "Verification failed after writing to NAND block 0."
            )
        if step == self.READBACK_STEP:
            raise WriteFailed(
                f"Could not verify NAND block 0 after writing ({_error(rc)})."
            )
        if rc == -11 and not (status & 0x80):
            raise WriteFailed(
                "Writing to NAND block 0 failed: the NAND is write-protected."
            )
        action = "Erasing" if step == self.ERASE_STEP else "Writing to"
        raise WriteFailed(f"{action} NAND block 0 failed ({_error(rc)}).")


class NandReader:
    def __init__(self, dev) -> None:
        self.dev = dev
        self.nand_id = self.pages = self.ppb = 0
        dev.write_mem(BACKUP_BASE, resolve("nf_backup.bin").read_bytes())
        check_buffer(dev, BACKUP_BUF)

    def read_pages(self, row: int, count: int, progress=None) -> bytes:
        self.dev.write_mem(BACKUP_CMD, struct.pack("<3I", row, count, 0xDEAD))
        self.dev.execute(BACKUP_BASE, wait=True, timeout=EXEC_TIMEOUT + count * 0.02)
        rc, _, self.nand_id, self.pages, self.ppb = struct.unpack(
            "<i4I", self.dev.read_mem(BACKUP_CMD + 8, 20))
        if rc:
            raise NandError(f"Could not read the NAND ({_error(rc)}).")
        return self.dev.read_mem(BACKUP_BUF, count * PAGE_RAW, progress=progress)

    def identify(self) -> tuple[int, int, int]:
        self.read_pages(0, 1)
        if not self.pages:
            raise NandError(
                f"Unsupported NAND (ID {id_hex(self.nand_id)}). "
                f"Only 256 MB to 1 GB NAND chips are supported."
            )
        return self.nand_id, self.pages, self.ppb


class NandWriter:
    WRITE, SCAN, ERASE = 0, 1, 2

    def __init__(self, dev, pages_per_block: int) -> None:
        self.dev = dev
        self.ppb = pages_per_block
        dev.write_mem(RESTORE_BASE, resolve("nf_restore.bin").read_bytes())

    def run(self, mode: int, row: int, count: int, image: bytes = b"",
            progress=None) -> list[int]:
        if mode == self.WRITE:
            self.dev.write_mem(BACKUP_BUF, image, progress=progress)
        self.dev.write_mem(
            RESTORE_CMD, struct.pack("<5I", row, count, self.ppb, mode, 0xDEAD))
        self.dev.execute(RESTORE_BASE, wait=True, timeout=EXEC_TIMEOUT + count * 0.02)
        rc, _, status, bad = struct.unpack(
            "<i2IQ", self.dev.read_mem(RESTORE_CMD + 16, 20))
        if rc:
            if rc == -11 and not (status & 0x80):
                raise NandError(
                    "Writing to the NAND failed: the NAND is write-protected."
                )
            action = {
                self.SCAN: "Scanning",
                self.ERASE: "Erasing",
                self.WRITE: "Writing to",
            }.get(mode, "Writing to")
            raise NandError(f"{action} the NAND failed ({_error(rc)}).")
        first = row // self.ppb
        return [first + i for i in range(count // self.ppb) if bad >> i & 1]
