#!/usr/bin/env python3
"""Decode Error Code Modeler (ECM) images.

This is a small Python port of the classic UNECM decoder logic.  The original
ECM implementation is GPL-licensed; this file remains GPL-2.0-or-later and
keeps the attribution/source reference here:
https://github.com/qeedquan/ecm/blob/master/unecm.c
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path


def build_tables() -> tuple[list[int], list[int], list[int]]:
    f_lut = [0] * 256
    b_lut = [0] * 256
    edc_lut = [0] * 256
    for i in range(256):
        j = (i << 1) ^ (0x11D if i & 0x80 else 0)
        f_lut[i] = j
        b_lut[i ^ j] = i
        edc = i
        for _ in range(8):
            edc = (edc >> 1) ^ (0xD8018001 if edc & 1 else 0)
        edc_lut[i] = edc
    return f_lut, b_lut, edc_lut


F_LUT, B_LUT, EDC_LUT = build_tables()


def edc_partial(data: bytes | bytearray, edc: int = 0) -> int:
    for value in data:
        edc = (edc >> 8) ^ EDC_LUT[(edc ^ value) & 0xFF]
    return edc


def put_edc(sector: bytearray, start: int, size: int, dest: int) -> None:
    edc = edc_partial(sector[start : start + size])
    sector[dest : dest + 4] = struct.pack("<I", edc)


def ecc_compute(
    src: bytearray,
    major_count: int,
    minor_count: int,
    major_mult: int,
    minor_inc: int,
    dest: int,
) -> None:
    size = major_count * minor_count
    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        ecc_a = 0
        ecc_b = 0
        for _ in range(minor_count):
            value = src[index]
            index += minor_inc
            if index >= size:
                index -= size
            ecc_a ^= value
            ecc_b ^= value
            ecc_a = F_LUT[ecc_a]
        ecc_a = B_LUT[F_LUT[ecc_a] ^ ecc_b]
        src[dest + major] = ecc_a
        src[dest + major + major_count] = ecc_a ^ ecc_b


def ecc_generate(sector: bytearray, zero_address: bool) -> None:
    address = bytes(sector[12:16])
    if zero_address:
        sector[12:16] = b"\x00\x00\x00\x00"
    sector_view = memoryview(sector)[12:]
    ecc_compute(sector_view, 86, 24, 2, 86, 0x81C - 12)
    ecc_compute(sector_view, 52, 43, 86, 88, 0x8C8 - 12)
    if zero_address:
        sector[12:16] = address


def eccedc_generate(sector: bytearray, sector_type: int) -> None:
    if sector_type == 1:
        put_edc(sector, 0x000, 0x810, 0x810)
        sector[0x814:0x81C] = b"\x00" * 8
        ecc_generate(sector, False)
    elif sector_type == 2:
        put_edc(sector, 0x010, 0x808, 0x818)
        ecc_generate(sector, True)
    elif sector_type == 3:
        put_edc(sector, 0x010, 0x91C, 0x92C)
    else:
        raise ValueError(f"Unsupported ECM sector type: {sector_type}")


def read_exact(stream, size: int) -> bytes:
    data = stream.read(size)
    if len(data) != size:
        raise ValueError("Unexpected end of ECM file")
    return data


def decode(source: Path, destination: Path) -> tuple[int, int]:
    checkedc = 0
    input_bytes = 0
    output_bytes = 0

    with source.open("rb") as src, destination.open("wb") as dst:
        if read_exact(src, 4) != b"ECM\x00":
            raise ValueError("Not an ECM file")
        input_bytes = 4

        while True:
            first = src.read(1)
            if not first:
                raise ValueError("Unexpected end of ECM file")
            c = first[0]
            input_bytes += 1
            sector_type = c & 3
            count = (c >> 2) & 0x1F
            bits = 5
            while c & 0x80:
                raw = src.read(1)
                if not raw:
                    raise ValueError("Unexpected end of ECM file")
                c = raw[0]
                input_bytes += 1
                count |= (c & 0x7F) << bits
                bits += 7

            if count == 0xFFFFFFFF:
                break
            count += 1

            if sector_type == 0:
                while count:
                    chunk = read_exact(src, min(count, 2352))
                    checkedc = edc_partial(chunk, checkedc)
                    dst.write(chunk)
                    input_bytes += len(chunk)
                    output_bytes += len(chunk)
                    count -= len(chunk)
                continue

            for _ in range(count):
                sector = bytearray(2352)
                sector[1:11] = b"\xFF" * 10
                if sector_type == 1:
                    sector[0x0F] = 1
                    sector[0x0C:0x0F] = read_exact(src, 3)
                    sector[0x10:0x810] = read_exact(src, 0x800)
                    input_bytes += 0x803
                    eccedc_generate(sector, 1)
                    checkedc = edc_partial(sector, checkedc)
                    dst.write(sector)
                    output_bytes += 2352
                elif sector_type in (2, 3):
                    sector[0x0F] = 2
                    payload_size = 0x804 if sector_type == 2 else 0x918
                    payload = read_exact(src, payload_size)
                    input_bytes += payload_size
                    sector[0x14 : 0x14 + payload_size] = payload
                    sector[0x10:0x14] = sector[0x14:0x18]
                    eccedc_generate(sector, sector_type)
                    checkedc = edc_partial(sector[0x10 : 0x10 + 2336], checkedc)
                    dst.write(sector[0x10 : 0x10 + 2336])
                    output_bytes += 2336
                else:
                    raise ValueError(f"Unsupported ECM sector type: {sector_type}")

        expected = struct.unpack("<I", read_exact(src, 4))[0]
        input_bytes += 4
        if expected != checkedc:
            raise ValueError(
                f"ECM checksum mismatch: expected {expected:08X}, got {checkedc:08X}"
            )

    return input_bytes, output_bytes


def main() -> int:
    parser = argparse.ArgumentParser(description="Decode an ECM disc image")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        in_size, out_size = decode(args.source, args.destination)
    except (OSError, ValueError) as exc:
        print(f"unecm: {exc}", file=sys.stderr)
        return 1
    print(f"Decoded {args.source} ({in_size:,} bytes) -> {args.destination} ({out_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
