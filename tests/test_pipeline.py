#!/usr/bin/env python3
"""Deterministic verification suite for HxH MNGI Spanish translation tooling."""
from __future__ import annotations

import csv
import hashlib
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import apply_file_arc_replacements  # noqa: E402
import build_spanish_patch  # noqa: E402
import encode_translation_review  # noqa: E402
import extract_font_width_table  # noqa: E402
import extract_iso  # noqa: E402
import inventory_text  # noqa: E402
import patch_spanish_font  # noqa: E402
import rebuild_iso  # noqa: E402
import record_codec  # noqa: E402
import reinsert_all_text  # noqa: E402
import unecm  # noqa: E402
import validate_batch  # noqa: E402
import validate_translation_review  # noqa: E402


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
    sector[15] = 2  # MODE2
    # Form 1 subheader (submode=0x08 -> DATA, Form 1 bit 0x20 unset), repeated twice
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


def _build_synthetic_disc(slpm_bytes: bytes, file_arc_bytes: bytes) -> bytearray:
    # Layout:
    # LBA 0..15: zeroed system area
    # LBA 16: PVD pointing to root dir at LBA 18 (size 2048)
    # LBA 17: volume descriptor set terminator
    # LBA 18: root directory
    # LBA 20..22: SLPM_866.51 (up to 3 sectors)
    # LBA 24..28: FILE.ARC (up to 5 sectors)
    total_sectors = 32
    sectors = [bytearray(b"\x00" * 2048) for _ in range(total_sectors)]

    pvd = bytearray(2048)
    pvd[0] = 1
    pvd[1:6] = b"CD001"
    pvd[6] = 1
    # Root directory record in PVD at offset 156
    root_rec = _make_iso_dir_record("\x00", 18, 2048, flags=2)
    pvd[156 : 156 + len(root_rec)] = root_rec
    sectors[16] = pvd

    root_dir = bytearray(2048)
    entries = (
        _make_iso_dir_record("\x00", 18, 2048, flags=2)
        + _make_iso_dir_record("\x01", 18, 2048, flags=2)
        + _make_iso_dir_record("SLPM_866.51;1", 20, len(slpm_bytes), flags=0)
        + _make_iso_dir_record("FILE.ARC;1", 24, len(file_arc_bytes), flags=0)
    )
    root_dir[: len(entries)] = entries
    sectors[18] = root_dir

    for idx in range((len(slpm_bytes) + 2047) // 2048):
        chunk = slpm_bytes[idx * 2048 : (idx + 1) * 2048]
        sectors[20 + idx][: len(chunk)] = chunk
    for idx in range((len(file_arc_bytes) + 2047) // 2048):
        chunk = file_arc_bytes[idx * 2048 : (idx + 1) * 2048]
        sectors[24 + idx][: len(chunk)] = chunk

    image = bytearray()
    for lba, payload in enumerate(sectors):
        image.extend(_make_mode2_form1_sector(lba, bytes(payload)))
    return image


def _build_extract_cache_disc(
    system_cnf: bytes,
    slpm_bytes: bytes,
    file_arc_bytes: bytes,
    min_dat: bytes,
) -> bytearray:
    """Synthetic disc with the four files ensure_extracted() requires."""
    total_sectors = 32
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
        + _make_iso_dir_record("SYSTEM.CNF;1", 19, len(system_cnf), flags=0)
        + _make_iso_dir_record("SLPM_866.51;1", 20, len(slpm_bytes), flags=0)
        + _make_iso_dir_record("3MIN.DAT;1", 23, len(min_dat), flags=0)
        + _make_iso_dir_record("FILE.ARC;1", 24, len(file_arc_bytes), flags=0)
    )
    root_dir[: len(entries)] = entries
    sectors[18] = root_dir
    sectors[19][: len(system_cnf)] = system_cnf
    sectors[20][: len(slpm_bytes)] = slpm_bytes
    sectors[23][: len(min_dat)] = min_dat
    sectors[24][: len(file_arc_bytes)] = file_arc_bytes

    image = bytearray()
    for lba, payload in enumerate(sectors):
        image.extend(_make_mode2_form1_sector(lba, bytes(payload)))
    return image


class PipelineAuditTests(unittest.TestCase):
    def test_chunked_sector_verification_validates_only_changed_sectors(self) -> None:
        original = b"".join(
            bytes(_make_mode2_form1_sector(lba, bytes([lba % 256]) * 2048))
            for lba in range(build_spanish_patch.VERIFY_CHUNK_SECTORS + 2)
        )
        changed = bytearray(original)
        changed_lba = build_spanish_patch.VERIFY_CHUNK_SECTORS + 1
        start = changed_lba * 2352
        changed[start + 24] ^= 0x01
        changed_sector = bytearray(changed[start : start + 2352])
        unecm.eccedc_generate(changed_sector, 2)
        changed[start : start + 2352] = changed_sector

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            original_path = tmp_dir / "original.bin"
            changed_path = tmp_dir / "changed.bin"
            original_path.write_bytes(original)
            changed_path.write_bytes(changed)
            self.assertEqual(
                build_spanish_patch.verify_all_modified_sectors_ecc(
                    original_path, changed_path
                ),
                (build_spanish_patch.VERIFY_CHUNK_SECTORS + 2, 1),
            )

    def test_mode2_extract_and_rebuild_roundtrip_and_ecc(self) -> None:
        slpm = bytes((i * 7 + 3) % 251 for i in range(5000))
        file_arc = bytes((i * 13 + 11) % 249 for i in range(10000))
        disc = _build_synthetic_disc(slpm, file_arc)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src_bin = tmp_dir / "source.bin"
            src_bin.write_bytes(disc)

            extracted_dir = tmp_dir / "extracted"
            extract_iso.extract(src_bin, extracted_dir)

            # Verify zero sector-header/ECC leakage in extracted multi-sector files
            self.assertEqual((extracted_dir / "SLPM_866.51").read_bytes(), slpm)
            self.assertEqual((extracted_dir / "FILE.ARC").read_bytes(), file_arc)

            # Unchanged rebuild must be byte-for-byte identical
            unchanged_bin = tmp_dir / "unchanged.bin"
            rebuild_iso.rebuild(src_bin, unchanged_bin, extracted_dir)
            self.assertEqual(
                hashlib.sha256(unchanged_bin.read_bytes()).hexdigest(),
                hashlib.sha256(disc).hexdigest(),
            )

            # Modify FILE.ARC within allocated 5 sectors (10,000 -> 10,200 bytes)
            modified_arc = bytearray(file_arc)
            modified_arc[2040:2060] = b"SPANISH_BOUNDARY_OK!"
            modified_arc.extend(b"Z" * 200)
            (extracted_dir / "FILE.ARC").write_bytes(bytes(modified_arc))

            rebuilt_bin = tmp_dir / "rebuilt.bin"
            rebuild_iso.rebuild(src_bin, rebuilt_bin, extracted_dir)
            rebuilt_bytes = rebuilt_bin.read_bytes()

            # Check every sector preserves sync/MSF/subheader and has valid EDC/ECC
            for lba in range(len(rebuilt_bytes) // 2352):
                sector = bytearray(rebuilt_bytes[lba * 2352 : (lba + 1) * 2352])
                extract_iso.validate_mode2_form1_sector(sector, lba)
                expected_sector = bytearray(sector)
                unecm.eccedc_generate(expected_sector, 2)
                self.assertEqual(
                    sector[0x818:0x930],
                    expected_sector[0x818:0x930],
                    f"Invalid EDC/ECC at LBA {lba}",
                )

            # Re-extract and verify exact bytes match
            reextracted_dir = tmp_dir / "reextracted"
            extract_iso.extract(rebuilt_bin, reextracted_dir)
            self.assertEqual((reextracted_dir / "FILE.ARC").read_bytes(), bytes(modified_arc))
            self.assertEqual((reextracted_dir / "SLPM_866.51").read_bytes(), slpm)

            # Overflowing 5 sectors (10,240 bytes) must fail closed
            (extracted_dir / "FILE.ARC").write_bytes(bytes(modified_arc) + b"X" * 300)
            with self.assertRaises(ValueError):
                rebuild_iso.rebuild(src_bin, tmp_dir / "overflow.bin", extracted_dir)

    def test_dual_mode_codec_anchors_dialogue_and_fail_closed(self) -> None:
        anchor_hex = {
            "jewelry": "0045 0040 0052 0040 0047 004D 0054",
            "Gather": "0022 003C 004F 0043 0040 004D",
            "Survey": "002E 0050 004D 0051 0040 0054",
            "Potter": "002B 004A 004F 004F 0040 004D",
            "rock": "004D 004A 003E 0046",
            "from": "0041 004D 004A 0048",
            "Speed": "002E 004B 0040 0040 003F",
            "speed": "004E 004B 0040 0040 003F",
            "bugs": "003D 0050 0042 004E",
            "Raiz": "002D 003C 0044 0055",
            "Worm": "0032 004A 004D 0048",
            "Treek": "002F 004D 0040 0040 0046",
            "None": "0029 004A 0049 0040",
            "gone": "0042 004A 0049 0040",
            "for": "0041 004A 004D",
            "YES": "0034 0020 002E",
        }
        for expected, hex_str in anchor_hex.items():
            words = [int(w, 16) for w in hex_str.split()]
            self.assertEqual(record_codec.decode_text(words), expected)

        # Packed 2-character-per-word dialogue with odd trailing single word & controls
        sample_dialogue = "Alright. Let us go together.\nHere to train?"
        packed = record_codec.encode_packed_dialogue(sample_dialogue)
        self.assertEqual(record_codec.decode_text(packed), sample_dialogue)
        # Verify real FILE.ARC packed words: "Here to train?" (0x001414B8)
        real_here = [0x2940, 0x5340, 0x064F, 0x5000, 0x554D, 0x4244, 0x4F03, 0xFFFE, 0xFFFD, 0xFFFF]
        self.assertEqual(record_codec.decode_text(real_here), "Here to train?\n<WAIT><END>")

        # Single-glyph and packed Spanish ASCII round-trips
        for spanish in ("Velocidad", "Nadie", "Gusano de roca", "Nadie puede unirse."):
            self.assertEqual(record_codec.decode_text(record_codec.encode_single_glyph(spanish)), spanish)
            self.assertEqual(record_codec.decode_text(record_codec.encode_packed_dialogue(spanish)), spanish)

        # All 16 custom Spanish glyphs round-trip losslessly in single-16bit and packed-8bit modes
        for spanish_es in ("Sueño", "joyería", "¿Hola?", "¡Éxito! Pingüino ñandú ÁÉÍÓÚÜÑ"):
            self.assertEqual(record_codec.decode_text(record_codec.encode_single_glyph(spanish_es)), spanish_es)
            self.assertEqual(record_codec.decode_text(record_codec.encode_packed_dialogue(spanish_es)), spanish_es)

        # Unmapped characters outside the 103-glyph font must fail closed
        for unsupported in (";", "€", "漢"):
            with self.assertRaises(ValueError):
                record_codec.encode_single_glyph(unsupported)
            with self.assertRaises(ValueError):
                record_codec.encode_packed_dialogue(unsupported)

        # Sector splice detector catches raw MODE2 header leak and stays false on clean data
        self.assertTrue(
            record_codec.has_mode2_sector_splice(
                [0x00FF, 0x1300, 0x0248, 0x0000, 0x0008, 0x0000, 0x0008, 0x4A42]
            )
        )
        self.assertFalse(record_codec.has_mode2_sector_splice(real_here))

    def test_font_width_table_alignment(self) -> None:
        with (ROOT / "analysis" / "FONT_WIDTH_TABLE.tsv").open(encoding="utf-8") as fh:
            fw_rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(fw_rows), 256)
        table_bytes = bytes(int(r["advance_hex"], 16) for r in fw_rows)

        # Verify expected aligned slot widths
        widths = {int(r["source_code"], 16): int(r["advance_decimal"]) for r in fw_rows}
        expected_widths = {
            0x00: 6, 0x03: 12, 0x04: 5, 0x06: 4, 0x07: 4, 0x0C: 7,
            0x24: 5, 0x32: 15, 0x44: 5, 0x47: 4, 0x48: 13, 0x4D: 7,
            0x4F: 8, 0x52: 15, 0xAE: 4, 0xAF: 7,
            0xFC: 16, 0xFD: 16, 0xFE: 16, 0xFF: 16,
        }
        for code, exp_w in expected_widths.items():
            self.assertEqual(widths[code], exp_w, f"Width mismatch at slot 0x{code:02X}")

        # Synthesize logical SLPM_866.51 with table at logical 0x033918 + trailing 00000000
        with tempfile.TemporaryDirectory() as tmp:
            exe_path = Path(tmp) / "SLPM_866.51"
            exe = bytearray(b"\x55" * 0x040000)
            off = extract_font_width_table.LOGICAL_TABLE_OFFSET
            exe[off : off + 256] = table_bytes
            exe[off + 256 : off + 260] = b"\x00\x00\x00\x00"
            exe_path.write_bytes(exe)

            extracted = extract_font_width_table.extract_from_executable(
                exe_path, ROOT / "analysis" / "GLYPH_MAP.tsv"
            )
            self.assertEqual(len(extracted), 256)
            self.assertEqual(extracted[0x24]["mapped_glyph"], "I")
            self.assertEqual(extracted[0x24]["advance_decimal"], "5")

    def test_file_arc_variable_length_replacement(self) -> None:
        # Build synthetic FILE.ARC with directory in first 0x1000 bytes and two 0x800-aligned members
        member1_off = 0x1000
        member1_data = bytearray(b"\x00" * 64)
        word_bytes = record_codec.encode_words(record_codec.encode_single_glyph("None"))
        member1_data[16 : 16 + len(word_bytes)] = word_bytes
        member2_off = 0x1800
        member2_data = b"MEMBER2_INTEGRITY_CHECK" + (b"\xAA" * 100)

        # Force member1 to grow beyond 0x800 capacity (2048 -> 2060 bytes)
        pad_member1 = bytearray(2044)
        pad_member1[16 : 16 + len(word_bytes)] = word_bytes
        arc = bytearray(b"\x00" * 0x2000)
        struct.pack_into("<II", arc, 0, member1_off, len(pad_member1))
        struct.pack_into("<II", arc, 8, member2_off, len(member2_data))
        arc[member1_off : member1_off + len(pad_member1)] = pad_member1
        arc[member2_off : member2_off + len(member2_data)] = member2_data

        entries = apply_file_arc_replacements.parse_entries(bytes(arc))
        # Grow member1 at 0x1000 + 16 by 20 bytes -> total 2064 > 2048 -> shifts member2 by 0x800
        new_words = record_codec.encode_single_glyph("Nadie puede")  # 11 words = 22 bytes vs 8 bytes (+14 bytes -> 2058)
        new_member1 = apply_file_arc_replacements.apply_member_replacements(
            bytes(pad_member1),
            member1_off,
            [(member1_off + 16, word_bytes, record_codec.encode_words(new_words))],
        )
        rebuilt, delta, old_size = apply_file_arc_replacements.rebuild_member(
            bytes(arc), entries, member1_off, new_member1
        )
        self.assertEqual(old_size, 2044)
        self.assertEqual(delta, 0x800)
        new_entries = apply_file_arc_replacements.parse_entries(rebuilt)
        self.assertEqual(new_entries[0].size, len(new_member1))
        self.assertEqual(new_entries[1].start, member2_off + 0x800)
        self.assertEqual(rebuilt[new_entries[1].start : new_entries[1].start + len(member2_data)], member2_data)

    def test_review_validator_and_fail_closed_encoder(self) -> None:
        # Live TRANSLATION_REVIEW.tsv must pass offline decode check
        count = validate_translation_review.validate_manifest(ROOT / "analysis" / "TRANSLATION_REVIEW.tsv")
        self.assertEqual(count, 11)

        # Live TRANSLATION_ENCODED_PREVIEW.tsv must withhold production new_codes_hex on legacy rows
        with (ROOT / "analysis" / "TRANSLATION_ENCODED_PREVIEW.tsv").open(encoding="utf-8") as fh:
            preview_rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(preview_rows), 11)
        for row in preview_rows:
            self.assertEqual(row["offset_space"], "legacy-raw-interleaved-reextract-required")
            self.assertEqual(row["new_codes_hex"], "")

        # Duplicate character in GLYPH_MAP must fail closed
        with tempfile.TemporaryDirectory() as tmp:
            dup_map = Path(tmp) / "DUP_GLYPH_MAP.tsv"
            dup_map.write_text(
                "source_code\tcandidate_character\tstatus\tevidence\n"
                "0029\tC\tworking\ta\n"
                "0042\tC\tworking alias\tb\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                encode_translation_review.load_reverse_map(dup_map)

    def test_inventory_merge_gap(self) -> None:
        orig = b"AAAA hello world BBBB"
        base = b"XXXX hello world YYYY"
        # Wait: make only ' ' unchanged inside a single changed string:
        orig2 = b"AAAA" + b"\x00\x00" + b"BBBB"
        base2 = b"WXYZ" + b"\x00\x00" + b"PQRS"
        # With merge_gap=0 -> two 4-byte runs (< min_run=8 -> 0 runs!)
        self.assertEqual(list(inventory_text.changed_runs(orig2, base2, min_run=8, merge_gap=0)), [])
        # With merge_gap=4 -> merged into one 10-byte run
        runs = list(inventory_text.changed_runs(orig2, base2, min_run=8, merge_gap=4))
        self.assertEqual(runs, [(0, 10)])

    def test_spanish_font_patch_preserves_kanji_plane(self) -> None:
        # Build synthetic Slot 2 (100,352 bytes = 1,568 tiles) with distinct high-2bpp kanji nibbles (0xCC)
        slot2 = bytearray(100352)
        for idx in range(len(slot2)):
            slot2[idx] = ((idx * 37 + 13) % 256) & 0xCC

        # Populate source donor tiles (a, e, i, o, u, n, !, A, E, I, O, U, N, ?, ', space) in low-2bpp plane
        for ch in (" ", "a", "e", "i", "o", "u", "n", "!", "A", "E", "I", "O", "U", "N", "?", "'"):
            gid = record_codec.REVERSE_GLYPH_TABLE[ch]
            grid = [[0 for _ in range(16)] for _ in range(16)]
            if ch != " ":
                for y in range(4, 14):
                    for x in range(2, 10):
                        grid[y][x] = 1
            patch_spanish_font.write_low2bpp_tile(slot2, gid, grid)

        exe = bytearray(0x040000)
        slot2_out, exe_out = patch_spanish_font.apply_font_patch(bytes(slot2), bytes(exe))

        self.assertEqual(len(slot2_out), len(slot2))
        kanji_diffs = sum(1 for a, b in zip(slot2, slot2_out) if (a & 0xCC) != (b & 0xCC))
        self.assertEqual(kanji_diffs, 0)

        for ch, gid in record_codec.SPANISH_GLYPH_SLOTS.items():
            tile = patch_spanish_font.read_low2bpp_tile(slot2_out, gid)
            nonzero = sum(row.count(1) + row.count(2) + row.count(3) for row in tile)
            self.assertGreater(nonzero, 0, f"Empty bitmap tile for {ch!r} (0x{gid:02X})")
            self.assertEqual(
                exe_out[0x033918 + gid],
                record_codec.SPANISH_GLYPH_WIDTHS[gid],
                f"Wrong VWF width for {ch!r} (0x{gid:02X})",
            )

    def test_reinserter_padding_order_and_slack_fitting(self) -> None:
        tokens = reinsert_all_text.tokenize_text("Hola.\n", use_english_table=False)
        # Packed "Hola.\n" = 4 words (8B); in 12B single-16bit takes 6 words (pad=0)
        words_fit, pad_fit = reinsert_all_text.encode_tokens_fitted(
            tokens, cap_bytes=12, allow_packed=True, fixed_pad_lines=False
        )
        self.assertEqual(len(words_fit) * 2 + pad_fit * 2, 12)
        self.assertEqual(pad_fit, 0)
        self.assertEqual(words_fit[-1], 0xFFFE)

        # Single-16bit "Hola.\n" (6 words) inside 16B budget leaves pad_words=2 placed BEFORE trailing 0xFFFE
        words_single, pad_single = reinsert_all_text.encode_tokens_fitted(
            tokens, cap_bytes=16, allow_packed=False, fixed_pad_lines=False
        )
        self.assertEqual(pad_single, 2)
        out_words = list(words_single[:-1]) + ([0x0000] * pad_single) + [0xFFFE]
        self.assertEqual(out_words[-3:], [0x0000, 0x0000, 0xFFFE])
        self.assertEqual(record_codec.decode_text(out_words), "Hola.  \n")

        # Overflow must fail closed
        with self.assertRaises(ValueError):
            reinsert_all_text.encode_tokens_fitted(tokens, cap_bytes=6, allow_packed=True)

    def test_validate_batch_spanish_rules(self) -> None:
        widths = validate_batch.load_spanish_widths()
        base_entry = {
            "id": "TEST_ES_0001",
            "region": "slot10_dialogue",
            "en": "Hello!\n",
            "es": "¡Hola, pingüino!\n",
            "cap_bytes": 32,
            "allow_packed": True,
            "trailing_nl": True,
            "max_lines": 3,
            "max_chars_per_line": 28,
            "max_px_per_line": 250,
        }
        errs, _ = validate_batch.validate_entry(base_entry, widths)
        self.assertEqual(errs, [])

        # Missing opening inverted question mark
        bad_punct = dict(base_entry, es="Hola?\n")
        errs_p, _ = validate_batch.validate_entry(bad_punct, widths)
        self.assertTrue(any("¿" in e for e in errs_p), errs_p)

        # Unpaired ASCII '?' even when another question already has '¿'
        unpaired_q = dict(base_entry, es="?\n¿Seguro?\n")
        errs_u, _ = validate_batch.validate_entry(unpaired_q, widths)
        self.assertTrue(any("¿" in e for e in errs_u), errs_u)

        # Unpaired ASCII '!' even when another exclamation already has '¡'
        unpaired_e = dict(base_entry, es="!\n¡Listo!\n")
        errs_e, _ = validate_batch.validate_entry(unpaired_e, widths)
        self.assertTrue(any("¡" in e for e in errs_e), errs_e)

        # Documented short-UI exceptions keep ASCII ! / ?!
        for short in ("!", "?!", "!?"):
            short_entry = dict(base_entry, en=short, es=short, cap_bytes=8, max_chars_per_line=8)
            errs_short, _ = validate_batch.validate_entry(short_entry, widths)
            self.assertEqual(errs_short, [], short)

        # Unsupported semicolon glyph
        bad_semi = dict(base_entry, es="Hola;\n")
        errs_s, _ = validate_batch.validate_entry(bad_semi, widths)
        self.assertTrue(errs_s)

        # Non-neutral dialect (Spain vosotros / voseo)
        for bad_phrase in ("Venid vosotros.\n", "Vos sabés.\n"):
            bad_dial = dict(base_entry, es=bad_phrase)
            errs_d, _ = validate_batch.validate_entry(bad_dial, widths)
            self.assertTrue(any("non-neutral dialect" in e for e in errs_d), errs_d)

        # Byte overflow
        bad_over = dict(base_entry, cap_bytes=8)
        errs_o, _ = validate_batch.validate_entry(bad_over, widths)
        self.assertTrue(any("byte overflow" in e for e in errs_o), errs_o)

    def test_ensure_extracted_reuses_cache_only_for_matching_source_hash(self) -> None:
        system_cnf = b"BOOT=cdrom:\\SLPM_866.51;1\r\n"
        slpm = b"SLPM-ORIGINAL-BYTES"
        file_arc = b"FILE-ARC-ORIGINAL"
        min_dat = b"3MIN-ORIGINAL"
        disc = _build_extract_cache_disc(system_cnf, slpm, file_arc, min_dat)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src_bin = tmp_dir / "source.bin"
            src_bin.write_bytes(disc)
            extracted_dir = tmp_dir / "extracted"

            first = build_spanish_patch.ensure_extracted(src_bin, extracted_dir)
            self.assertEqual(first["SLPM_866.51"].read_bytes(), slpm)
            stamp = extracted_dir / build_spanish_patch.EXTRACT_STAMP_NAME
            self.assertEqual(
                stamp.read_text(encoding="utf-8").strip(),
                hashlib.sha256(disc).hexdigest(),
            )

            marker = b"STALE-CACHE-MARKER"
            (extracted_dir / "SLPM_866.51").write_bytes(marker)
            reused = build_spanish_patch.ensure_extracted(src_bin, extracted_dir)
            self.assertEqual(reused["SLPM_866.51"].read_bytes(), marker)

            changed = bytearray(disc)
            changed[-1] ^= 0x01
            src_bin.write_bytes(changed)
            refreshed = build_spanish_patch.ensure_extracted(src_bin, extracted_dir)
            self.assertEqual(refreshed["SLPM_866.51"].read_bytes(), slpm)
            self.assertEqual(
                stamp.read_text(encoding="utf-8").strip(),
                hashlib.sha256(changed).hexdigest(),
            )

            stamp.unlink()
            (extracted_dir / "SLPM_866.51").write_bytes(marker)
            unstamped = build_spanish_patch.ensure_extracted(src_bin, extracted_dir)
            self.assertEqual(unstamped["SLPM_866.51"].read_bytes(), slpm)


if __name__ == "__main__":
    unittest.main()
