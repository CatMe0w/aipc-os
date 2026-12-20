from __future__ import annotations

import struct

from . import FormatError
from ._vendor import wincedecompr

CECOMPRESS_FLAG = 0x00002000
CECOMPRESS_BLOCK_SIZE = 0x1000


def _read_u24le(data: bytes, offset: int) -> int:
    return data[offset] | (data[offset + 1] << 8) | (data[offset + 2] << 16)


def _validate_header(data: bytes, expected_size: int | None) -> int:
    if len(data) < 6:
        raise FormatError("invalid CECOMPRESS block table")

    uncompressed_size = _read_u24le(data, 0)
    if uncompressed_size <= 0 or (expected_size is not None and uncompressed_size > expected_size):
        raise FormatError("invalid CECOMPRESS block table")

    block_count = ((uncompressed_size - 1) >> 12) + 1
    table_entries = block_count + 1
    table_size = table_entries * 3
    if table_size > len(data):
        raise FormatError("invalid CECOMPRESS block table")

    previous = table_size
    remaining = uncompressed_size
    for index in range(1, table_entries):
        end = _read_u24le(data, index * 3)
        if end < previous + 16 or end > len(data):
            raise FormatError("invalid CECOMPRESS block table")
        window_bits, block_uncompressed_size, block_compressed_size = struct.unpack_from("<III", data, previous)
        if (
            not 15 <= window_bits <= 21
            or block_uncompressed_size != min(CECOMPRESS_BLOCK_SIZE, remaining)
            or block_compressed_size > end - previous - 16
        ):
            raise FormatError("invalid CECOMPRESS block table")
        remaining -= block_uncompressed_size
        previous = end

    if previous != len(data) or remaining != 0:
        raise FormatError("invalid CECOMPRESS block table")
    return uncompressed_size


def decompress_cecompress(data: bytes, expected_size: int | None = None) -> bytes:
    uncompressed_size = _validate_header(data, expected_size)
    output = bytearray(uncompressed_size + CECOMPRESS_BLOCK_SIZE)
    try:
        size = wincedecompr.CEDecompressROM(data, len(data), output, uncompressed_size, 0, 1, CECOMPRESS_BLOCK_SIZE)
    except (IndexError, ValueError) as exc:
        raise FormatError(f"CEDecompressROM failed: {exc}") from exc
    if size != uncompressed_size:
        raise FormatError(f"CECOMPRESS size mismatch: got {size}, expected {uncompressed_size}")
    return bytes(output[:size])
