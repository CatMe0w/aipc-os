from __future__ import annotations

import re
import sys
from pathlib import Path

from .nand import (BLOCK_PAGES, PAGE_RAW, Block0, NandError, WriteFailed,
                   confirm, connect, id_hex, warn, xxh32)

BACKUP_NAME = re.compile(
    r"backup_nboot-([0-9a-f]{8})-([0-9a-f]{8})(?![0-9a-f])", re.IGNORECASE
)


def run(image_path: Path, row: int = 0) -> int:
    sys.stdout.reconfigure(line_buffering=True) # pyright: ignore[reportAttributeAccessIssue]

    aborted = "Aborted. The NAND was not modified."
    image = image_path.read_bytes()
    if len(image) != BLOCK_PAGES * PAGE_RAW:
        print(f"Error: {image_path.name}: invalid file size ({len(image)} bytes, "
              f"expected {BLOCK_PAGES * PAGE_RAW}). This is not a valid "
              f"bootloader backup.", file=sys.stderr)
        return 1

    actual = f"{xxh32(image):08x}"
    match = BACKUP_NAME.search(image_path.name)
    file_id = match.group(1).lower() if match else None
    if match:
        if match.group(2).lower() != actual:
            if not warn("checksum mismatch. The backup file is corrupted or "
                        "modified."):
                print(aborted)
                return 0
    elif not re.search(rf"(?<![0-9a-f]){actual}(?![0-9a-f])", image_path.name,
                       re.IGNORECASE):
        if not warn("the file was renamed or modified, so the backup cannot "
                    "be verified."):
            print(aborted)
            return 0

    if row:
        print(f"Scratch target: row {row}")

    dev = connect()
    print("Device connected.")

    b0 = Block0(dev)
    try:
        b0.check(image, image_path.name)
    except NandError as exc:
        print(f"Error: {exc} The NAND was not modified.", file=sys.stderr)
        return 1

    if file_id:
        _, nand_id = b0.read(row)
        if id_hex(nand_id) != file_id:
            if not warn("this backup appears to be from a different device."):
                print(aborted)
                return 0

    if not confirm(f"The bootloader in NAND block 0 will be replaced with "
                   f"{image_path.name}."):
        print(aborted)
        return 0

    print("Writing to NAND. Do not disconnect the device.")
    try:
        b0.write(row)
    except WriteFailed as exc:
        print(f"Error: {exc}", file=sys.stderr)
        print("The device may not boot from NAND. Run the same command again "
              "to retry.", file=sys.stderr)
        return 1

    print("Restore complete.")
    return 0
