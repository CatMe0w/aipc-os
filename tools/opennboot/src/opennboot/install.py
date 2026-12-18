from __future__ import annotations

import sys
from pathlib import Path

from .images import resolve
from .nand import (Block0, NandError, WriteFailed, confirm, connect, id_hex,
                   installed_name, payload_name, xxh32)


def backup_path(original: bytes, nand_id: int) -> Path:
    return Path.cwd() / f"backup_nboot-{id_hex(nand_id)}-{xxh32(original):08x}.bin"


def save_backup(path: Path, original: bytes) -> None:
    if path.exists() and path.read_bytes() == original:
        return
    path.write_bytes(original)
    if path.read_bytes() != original:
        raise NandError(
            f"{path.name}: failed to verify the saved backup. "
            f"The NAND was not modified."
        )


def run(row: int = 0) -> int:
    # With a piped stdout, the "do not disconnect" line would otherwise appear
    # only after the write.
    sys.stdout.reconfigure(line_buffering=True) # pyright: ignore[reportAttributeAccessIssue]

    source = resolve("opennboot.bin")
    payload = source.read_bytes()
    name = payload_name(payload, source)

    print("Installing openNBOOT.")
    print(f"Image: {source} ({name}, {len(payload)} bytes)")
    if row:
        print(f"Scratch target: row {row}")

    dev = connect()
    print("Device connected.")

    b0 = Block0(dev)
    original, nand_id = b0.read(row)
    installed = installed_name(original)
    b0.build(payload)

    print(f"Current bootloader: {installed or 'Stock'}")
    if installed:
        prompt = (f"{installed} in NAND block 0 will be replaced with {name}. "
                  f"No backup will be made.")
    else:
        prompt = (f"The bootloader in NAND block 0 will be replaced with {name}. "
                  f"It will be backed up to the current directory first.")
    if not confirm(prompt):
        print("Aborted. The NAND was not modified.")
        return 0

    backup = None
    if not installed:
        backup = backup_path(original, nand_id)
        save_backup(backup, original)
        print(f"Bootloader backed up to {backup.name} ({len(original)} bytes).")
        print("Keep this file. It is the only copy of the original bootloader.")
        print(f"To remove openNBOOT later, run: opennboot restore --image {backup.name}")

    print("Writing to NAND. Do not disconnect the device.")
    try:
        b0.write(row)
    except WriteFailed as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return rollback(b0, row, original, backup)

    print("Reinstallation complete." if installed else "Installation complete.")
    return 0


def rollback(b0: Block0, row: int, original: bytes, backup: Path | None) -> int:
    print("Restoring the previous bootloader to NAND block 0.", file=sys.stderr)
    try:
        b0.check(original, "previous bootloader")
        b0.write(row)
    except NandError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        print("The previous bootloader could not be restored. The device "
              "cannot boot from NAND.", file=sys.stderr)
        if backup:
            print("Keep the device in USB boot mode and run:", file=sys.stderr)
            print(f"  opennboot restore --image {backup.name}", file=sys.stderr)
        else:
            print("Keep the device in USB boot mode and run:", file=sys.stderr)
            print("  opennboot install", file=sys.stderr)
        return 1
    print("The previous bootloader was restored, so the device still boots "
          "normally.", file=sys.stderr)
    return 1
