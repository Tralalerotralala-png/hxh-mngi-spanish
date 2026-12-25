#!/usr/bin/env python3
"""Unit tests for ISO path confinement, reinserter bounds, and dump identity."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_spanish_patch  # noqa: E402
import extract_iso  # noqa: E402
import rebuild_iso  # noqa: E402
import reinsert_all_text  # noqa: E402
import unecm  # noqa: E402


SYNC = b"\x00" + (b"\xff" * 10) + b"\x00"


def _bcd(value: int) -> int:
    return ((value // 10) << 4) | (value % 10)


def _make_mode2_form1_sector(lba: int, user_data: bytes) -> bytearray:
    assert len(user_data) == 2048
    sector = bytearray(2352)
    sector[:12] = SYNC
    abs_frame = lba + 150
    minutes = abs_frame // (60 * 75)
    seconds = (abs_frame // 75) % 60
    frames = abs_frame % 75
    sector[12] = _bcd(minutes)
    sector[13] = _bcd(seconds)
    sector[14] = _bcd(frames)
    sector[15] = 2
    sector[16:20] = b"\x00\x00\x08\x00"
    sector[20:24] = b"\x00\x00\x08\x00"
    sector[24:2072] = user_data
    unecm.eccedc_generate(sector, 2)
    return sector


def _make_iso_dir_record(name: str, lba: int, size: int, flags: int = 0) -> bytes:
    name_bytes = name.encode("ascii")
    rec_len = 33 + len(name_bytes)
    if rec_len % 2:
        rec_len += 1
    rec = bytearray(rec_len)
    rec[0] = rec_len
    rec[2:6] = struct.pack("<I", lba)
    rec[6:10] = struct.pack(">I", lba)
    rec[10:14] = struct.pack("<I", size)
    rec[14:18] = struct.pack(">I", size)
    rec[25] = flags
    rec[28:32] = struct.pack("<HH", 1, 1)
    rec[32] = len(name_bytes)
    rec[33 : 33 + len(name_bytes)] = name_bytes
    return bytes(rec)


def _build_named_root_disc(file_name: str, payload: bytes) -> bytearray:
    """Synthetic MODE2/2352 image whose root contains one named file at LBA 20."""
    total_sectors = 24
    sectors = [bytearray(b"\x00" * 2048) for _ in range(total_sectors)]

    pvd = bytearray(2048)
    pvd[0] = 1
    pvd[1:6] = b"CD001"
    pvd[6] = 1
    root_rec = _make_iso_dir_record("\x00", 18, 2048, flags=2)
    pvd[156 : 156 + len(root_rec)] = root_rec
    sectors[16] = pvd

    root_dir = bytearray(2048)
    entries = (
        _make_iso_dir_record("\x00", 18, 2048, flags=2)
        + _make_iso_dir_record("\x01", 18, 2048, flags=2)
        + _make_iso_dir_record(file_name, 20, len(payload), flags=0)
    )
    root_dir[: len(entries)] = entries
    sectors[18] = root_dir

    for idx in range((len(payload) + 2047) // 2048):
        chunk = payload[idx * 2048 : (idx + 1) * 2048]
        sectors[20 + idx][: len(chunk)] = chunk

    image = bytearray()
    for lba, data in enumerate(sectors):
        image.extend(_make_mode2_form1_sector(lba, bytes(data)))
    return image


def _minimal_arc_with_slot8(slot_payload: bytes) -> bytes:
    arc = bytearray(0x2000)
    slot_off = 0x1000
    struct.pack_into("<II", arc, 8 * 8, slot_off, len(slot_payload))
    arc[slot_off : slot_off + len(slot_payload)] = slot_payload
    return bytes(arc)


def _write_batch(batches_dir: Path, entry: dict) -> None:
    batches_dir.mkdir(parents=True, exist_ok=True)
    (batches_dir / "batch_01_test.json").write_text(
        json.dumps([entry]), encoding="utf-8"
    )


def _base_entry(**overrides) -> dict:
    entry = {
        "id": "TEST_HARDEN_0001",
        "region": "exe",
        "en": "A",
        "es": "A",
        "cap_bytes": 4,
        "allow_packed": False,
        "target": "SLPM_866.51",
        "offset": 0,
    }
    entry.update(overrides)
    return entry


class IsoPathHardeningTests(unittest.TestCase):
    def test_validate_iso_filename_rejects_unsafe_names(self) -> None:
        unsafe = (
            "",
            ".",
            "..",
            "../escaped.txt",
            "..\\escaped.txt",
            "/tmp/abs.bin",
            "foo/bar.bin",
            "foo\\bar.bin",
            "foo..bar",
            "name with space",
            "bad;name",
        )
        for name in unsafe:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    extract_iso.validate_iso_filename(name)

        for name in ("SLPM_866.51", "FILE.ARC", "SYSTEM.CNF", "3MIN.DAT"):
            self.assertEqual(extract_iso.validate_iso_filename(name), name)

    def test_confined_child_path_rejects_symlink_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            root = tmp_dir / "out"
            outside = tmp_dir / "outside.bin"
            root.mkdir()
            outside.write_bytes(b"secret")
            (root / "FILE.ARC").symlink_to(outside)
            with self.assertRaises(ValueError):
                extract_iso.confined_child_path(root, "FILE.ARC")

    def test_extract_rejects_parent_directory_filename(self) -> None:
        payload = b"ESCAPED-PAYLOAD"
        disc = _build_named_root_disc("../ESCAPE.BIN;1", payload)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "crafted.bin"
            src.write_bytes(disc)
            output_dir = tmp_dir / "extracted"
            with self.assertRaises(ValueError):
                extract_iso.extract(src, output_dir)
            self.assertFalse((tmp_dir / "ESCAPE.BIN").exists())
            self.assertFalse((output_dir / "ESCAPE.BIN").exists())

    def test_extract_rejects_separator_and_absolute_names(self) -> None:
        payload = b"NOPE"
        for file_name in ("FOO/BAR.BIN;1", "/tmp/ABS.BIN;1"):
            with self.subTest(file_name=file_name):
                disc = _build_named_root_disc(file_name, payload)
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_dir = Path(tmp)
                    src = tmp_dir / "crafted.bin"
                    src.write_bytes(disc)
                    with self.assertRaises(ValueError):
                        extract_iso.extract(src, tmp_dir / "extracted")

    def test_extract_writes_safe_root_name_inside_output(self) -> None:
        payload = b"SAFE-ROOT-FILE"
        disc = _build_named_root_disc("FILE.ARC;1", payload)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "safe.bin"
            src.write_bytes(disc)
            output_dir = tmp_dir / "extracted"
            extract_iso.extract(src, output_dir)
            written = output_dir / "FILE.ARC"
            self.assertEqual(written.read_bytes(), payload)
            self.assertTrue(written.resolve().is_relative_to(output_dir.resolve()))

    def test_rebuild_rejects_parent_directory_short_name(self) -> None:
        payload = b"ORIGINAL"
        disc = _build_named_root_disc("../OUTSIDE.BIN;1", payload)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "crafted.bin"
            src.write_bytes(disc)
            files_dir = tmp_dir / "files"
            files_dir.mkdir()
            outside = tmp_dir / "OUTSIDE.BIN"
            outside.write_bytes(b"HIJACKED")
            with self.assertRaises(ValueError):
                rebuild_iso.rebuild(src, tmp_dir / "out.bin", files_dir)
            self.assertEqual(outside.read_bytes(), b"HIJACKED")

    def test_rebuild_rejects_symlink_escape_from_files_dir(self) -> None:
        payload = b"ORIGINAL"
        disc = _build_named_root_disc("FILE.ARC;1", payload)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "safe.bin"
            src.write_bytes(disc)
            files_dir = tmp_dir / "files"
            files_dir.mkdir()
            outside = tmp_dir / "outside.bin"
            outside.write_bytes(b"HIJACKED")
            (files_dir / "FILE.ARC").symlink_to(outside)
            with self.assertRaises(ValueError):
                rebuild_iso.rebuild(src, tmp_dir / "out.bin", files_dir)


class ReinserterBoundsTests(unittest.TestCase):
    def test_require_reinsert_span_rejects_out_of_range_and_odd_caps(self) -> None:
        buf = bytearray(16)
        reinsert_all_text.require_reinsert_span(buf, 0, 4, "SLPM_866.51")
        reinsert_all_text.require_reinsert_span(buf, 12, 4, "SLPM_866.51")

        with self.assertRaises(ValueError):
            reinsert_all_text.require_reinsert_span(buf, -2, 4, "SLPM_866.51")
        with self.assertRaises(ValueError):
            reinsert_all_text.require_reinsert_span(buf, 14, 4, "SLPM_866.51")
        with self.assertRaises(ValueError):
            reinsert_all_text.require_reinsert_span(buf, 16, 2, "SLPM_866.51")
        with self.assertRaises(ValueError):
            reinsert_all_text.require_reinsert_span(buf, 0, 3, "SLPM_866.51")
        with self.assertRaises(ValueError):
            reinsert_all_text.require_reinsert_span(buf, 0, -2, "SLPM_866.51")

    def test_apply_batches_in_range_write_does_not_grow_buffer(self) -> None:
        exe = bytes(32)
        arc = _minimal_arc_with_slot8(bytes(16))
        with tempfile.TemporaryDirectory() as tmp:
            batches = Path(tmp) / "batches"
            _write_batch(batches, _base_entry())
            exe_out, arc_out, stats = reinsert_all_text.apply_batches(
                exe, arc, batches, use_english=False
            )
        self.assertEqual(stats["patched"], 1)
        self.assertEqual(len(exe_out), len(exe))
        self.assertEqual(len(arc_out), len(arc))
        self.assertNotEqual(exe_out[:4], exe[:4])

    def test_apply_batches_rejects_exe_offset_past_end(self) -> None:
        exe = bytes(8)
        arc = _minimal_arc_with_slot8(bytes(16))
        with tempfile.TemporaryDirectory() as tmp:
            batches = Path(tmp) / "batches"
            _write_batch(batches, _base_entry(offset=6, cap_bytes=4))
            with self.assertRaises(ValueError):
                reinsert_all_text.apply_batches(exe, arc, batches, use_english=False)

    def test_apply_batches_rejects_negative_offset(self) -> None:
        exe = bytes(16)
        arc = _minimal_arc_with_slot8(bytes(16))
        with tempfile.TemporaryDirectory() as tmp:
            batches = Path(tmp) / "batches"
            _write_batch(batches, _base_entry(offset=-2, cap_bytes=4))
            with self.assertRaises(ValueError):
                reinsert_all_text.apply_batches(exe, arc, batches, use_english=False)

    def test_apply_batches_rejects_odd_cap_bytes(self) -> None:
        exe = bytes(16)
        arc = _minimal_arc_with_slot8(bytes(16))
        with tempfile.TemporaryDirectory() as tmp:
            batches = Path(tmp) / "batches"
            _write_batch(batches, _base_entry(cap_bytes=3))
            with self.assertRaises(ValueError):
                reinsert_all_text.apply_batches(exe, arc, batches, use_english=False)

    def test_apply_batches_rejects_slot_offset_past_member(self) -> None:
        exe = bytes(16)
        arc = _minimal_arc_with_slot8(bytes(8))
        with tempfile.TemporaryDirectory() as tmp:
            batches = Path(tmp) / "batches"
            _write_batch(
                batches,
                _base_entry(target="SLOT_8", offset=6, cap_bytes=4),
            )
            with self.assertRaises(ValueError):
                reinsert_all_text.apply_batches(exe, arc, batches, use_english=False)

    def test_apply_batches_rejects_missing_slot(self) -> None:
        exe = bytes(16)
        arc = _minimal_arc_with_slot8(bytes(16))
        with tempfile.TemporaryDirectory() as tmp:
            batches = Path(tmp) / "batches"
            _write_batch(batches, _base_entry(target="SLOT_9", offset=0, cap_bytes=4))
            with self.assertRaises(ValueError):
                reinsert_all_text.apply_batches(exe, arc, batches, use_english=False)

    def test_out_of_range_write_does_not_extend_bytearray(self) -> None:
        exe = bytearray(8)
        with self.assertRaises(ValueError):
            reinsert_all_text.require_reinsert_span(exe, 6, 4, "SLPM_866.51")
        self.assertEqual(len(exe), 8)


class DumpIdentityTests(unittest.TestCase):
    def test_published_constants_match_readme_and_patch_guide(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        patch_readme = (ROOT / "patch" / "README_PATCH.md").read_text(encoding="utf-8")
        self.assertIn("129,124,800", readme)
        self.assertIn("129,124,800", patch_readme)
        self.assertIn(build_spanish_patch.REDUMP_ORIGINAL_SHA256, readme)
        self.assertIn(build_spanish_patch.REDUMP_ORIGINAL_SHA256, patch_readme)

        validate_ps1 = (ROOT / "tools" / "Validate-Source.ps1").read_text(encoding="utf-8")
        self.assertIn("SHA256", validate_ps1)
        self.assertIn("SHA-256", validate_ps1)
        self.assertIn(
            build_spanish_patch.REDUMP_ORIGINAL_SHA256.upper(),
            validate_ps1,
        )

    def test_verify_original_dump_accepts_matching_synthetic_file(self) -> None:
        payload = b"synthetic-original-dump"
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "original.bin"
            path.write_bytes(payload)
            got = build_spanish_patch.verify_original_dump(
                path, expected_size=len(payload), expected_sha256=digest
            )
        self.assertEqual(got, digest)

    def test_verify_original_dump_rejects_wrong_size_and_hash(self) -> None:
        payload = b"synthetic-original-dump"
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "original.bin"
            path.write_bytes(payload)
            with self.assertRaises(ValueError):
                build_spanish_patch.verify_original_dump(path)
            with self.assertRaises(ValueError):
                build_spanish_patch.verify_original_dump(
                    path, expected_size=len(payload) + 1, expected_sha256=digest
                )
            with self.assertRaises(ValueError):
                build_spanish_patch.verify_original_dump(
                    path,
                    expected_size=len(payload),
                    expected_sha256="0" * 64,
                )

    def test_build_and_verify_refuses_non_redump_original(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            original = tmp_dir / "original.bin"
            original.write_bytes(b"not-a-redump")
            args = argparse.Namespace(
                original_bin=original,
                english_bin=tmp_dir / "english.bin",
                batches_dir=tmp_dir / "batches",
                work_dir=tmp_dir / "work",
                out_iso=tmp_dir / "out.bin",
                out_xdelta=tmp_dir / "out.xdelta",
                preview_dir=None,
                verify=False,
            )
            with self.assertRaises(ValueError):
                build_spanish_patch.build_and_verify(args)
            self.assertFalse((tmp_dir / "work").exists())


if __name__ == "__main__":
    unittest.main()
