#!/usr/bin/env python3
"""Lossless full-game reinserter + unmodified-baseline round-trip verifier.

Writes translated (or verified English) text entries from batch JSON files back into
SLPM_866.51 and FILE.ARC (Slots 8, 9, 10, 882..978) using exact byte-capacity fitting,
preserving every pointer table, control opcode, MIPS code hook, and high-2bpp kanji plane.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import record_codec as rc

INLINE_TOKENS = {
    "<PLAYER>": 0xFFFB,
    "<VAR>": 0xFFF4,
    "<FFF0>": 0xFFF0,
    "<FFF1>": 0xFFF1,
    "<TAG_FFF7>": 0xFFF7,
}
TOKEN_RE = re.compile(r"(<PLAYER>|<VAR>|<FFF0>|<FFF1>|<TAG_FFF7>|\n)")


def tokenize_text(text: str, use_english_table: bool = False) -> list[tuple[str, int]]:
    """Split text into ('char', gid) or ('ctrl', word) tokens."""
    rev = (
        {ch: code for code, ch in rc.ENGLISH_GLYPH_TABLE.items()}
        if use_english_table
        else rc.REVERSE_GLYPH_TABLE
    )
    tokens: list[tuple[str, int]] = []
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            for ch in text[pos : m.start()]:
                if ch not in rev:
                    raise ValueError(f"Unsupported glyph {ch!r} in text: {text!r}")
                tokens.append(("char", rev[ch]))
        tok = m.group(0)
        if tok == "\n":
            tokens.append(("ctrl", 0xFFFE))
        else:
            tokens.append(("ctrl", INLINE_TOKENS[tok]))
        pos = m.end()
    if pos < len(text):
        for ch in text[pos:]:
            if ch not in rev:
                raise ValueError(f"Unsupported glyph {ch!r} in text: {text!r}")
            tokens.append(("char", rev[ch]))
    return tokens


def encode_tokens_packed(tokens: list[tuple[str, int]]) -> list[int]:
    """Encode tokens with packed-8bit pairs ((c1+6)<<8 | c2) for maximum compactness."""
    words: list[int] = []
    buf: list[int] = []

    def flush() -> None:
        idx = 0
        while idx + 1 < len(buf):
            c1, c2 = buf[idx], buf[idx + 1]
            # Verify packed range
            if c1 > 0xF8 or c2 > 0xFF:
                words.append(c1)
                idx += 1
            else:
                words.append(((c1 + 6) << 8) | c2)
                idx += 2
        if idx < len(buf):
            words.append(buf[idx])
        buf.clear()

    for kind, val in tokens:
        if kind == "ctrl":
            flush()
            words.append(val)
        else:
            buf.append(val)
    flush()
    return words


def encode_tokens_single(tokens: list[tuple[str, int]]) -> list[int]:
    return [val for _, val in tokens]


def encode_tokens_fitted(
    tokens: list[tuple[str, int]],
    cap_bytes: int,
    allow_packed: bool,
    fixed_pad_lines: bool = False,
) -> tuple[list[int], int]:
    """Encode tokens to fit cleanly inside cap_bytes without excessive trailing space padding.

    When allow_packed is True and compact packed encoding leaves > 8 bytes of slack
    relative to cap_bytes, selectively keep leading char runs single-16bit (hybrid mode)
    so trailing 0x0000 space padding stays minimal (never risking dialogue line wrap!).
    Returns (words, trailing_pad_words).
    """
    cap_words = cap_bytes // 2

    if not allow_packed:
        if fixed_pad_lines:
            # 3x16 single-16bit description block (100 bytes = 50 words)
            lines: list[list[int]] = [[]]
            for kind, val in tokens:
                if kind == "ctrl" and val == 0xFFFE:
                    lines.append([])
                elif kind == "char":
                    lines[-1].append(val)
            while len(lines) < 3:
                lines.append([])
            words: list[int] = []
            for li in range(3):
                ln = lines[li][:16]
                ln = ln + [0x0000] * (16 - len(ln))
                words.extend(ln)
                if li < 2:
                    words.append(0xFFFE)
            if len(words) > cap_words:
                raise ValueError(f"fixed_pad_lines overflow: {len(words)*2} > {cap_bytes}")
            return words, cap_words - len(words)

        words = encode_tokens_single(tokens)
        if len(words) > cap_words:
            raise ValueError(
                f"Single-16bit overflow: need {len(words)*2}B > cap {cap_bytes}B"
            )
        return words, cap_words - len(words)

    # First check compact packed length
    packed = encode_tokens_packed(tokens)
    if len(packed) > cap_words:
        raise ValueError(
            f"Packed-8bit overflow: need {len(packed)*2}B > cap {cap_bytes}B"
        )

    # Preserve leading space at index 0 as packed if tokens[0] is space ('char', 0) and tokens[1] is char!
    start_k = 2 if (len(tokens) >= 2 and tokens[0] == ("char", 0) and tokens[1][0] == "char") else 0
    prefix_words = encode_tokens_packed(tokens[:start_k]) if start_k else []

    # If remaining tokens also fit in single-16bit, prefer prefix_words + single; else find hybrid split `k`!
    single_tail = encode_tokens_single(tokens[start_k:])
    if len(prefix_words) + len(single_tail) <= cap_words:
        cand = prefix_words + single_tail
        return cand, cap_words - len(cand)

    best_words = packed
    for k in range(len(tokens), start_k, -1):
        cand = prefix_words + encode_tokens_single(tokens[start_k:k]) + encode_tokens_packed(tokens[k:])
        if len(cand) <= cap_words:
            best_words = cand
            break

    pad_words = cap_words - len(best_words)
    return best_words, pad_words


def require_reinsert_span(buf: bytes | bytearray, offset: int, cap_bytes: int, target: str) -> None:
    """Fail closed unless the write stays inside `buf` and `cap_bytes` is even."""
    if not isinstance(offset, int) or isinstance(offset, bool):
        raise ValueError(f"{target}: offset must be an integer, got {offset!r}")
    if not isinstance(cap_bytes, int) or isinstance(cap_bytes, bool):
        raise ValueError(f"{target}: cap_bytes must be an integer, got {cap_bytes!r}")
    if cap_bytes < 0 or cap_bytes % 2 != 0:
        raise ValueError(f"{target}: cap_bytes must be a non-negative even integer, got {cap_bytes}")
    if offset < 0 or offset + cap_bytes > len(buf):
        raise ValueError(
            f"{target}: write [{offset}, {offset + cap_bytes}) exceeds buffer size {len(buf)}"
        )


def resolve_reinsert_buffer(
    target: str,
    exe_mut: bytearray,
    slot_bufs: dict[int, bytearray],
) -> bytearray:
    if target == "SLPM_866.51":
        return exe_mut
    if target.startswith("SLOT_"):
        try:
            slot = int(target.split("_")[1])
        except (IndexError, ValueError) as exc:
            raise ValueError(f"Unknown target {target}") from exc
        if slot not in slot_bufs:
            raise ValueError(f"Missing slot buffer for {target}")
        return slot_bufs[slot]
    raise ValueError(f"Unknown target {target}")


def load_arc_members(arc: bytes) -> dict[int, tuple[int, int]]:
    members: dict[int, tuple[int, int]] = {}
    for slot in range(1024):
        off, sz = struct.unpack_from("<II", arc, slot * 8)
        if off == 0 and sz == 0 and slot > 0:
            continue
        if off + sz > len(arc):
            break
        if sz > 0:
            members[slot] = (off, sz)
    return members


def apply_batches(
    exe_in: bytes,
    arc_in: bytes,
    batches_dir: Path,
    use_english: bool = False,
) -> tuple[bytes, bytes, dict]:
    exe_mut = bytearray(exe_in)
    arc_mut = bytearray(arc_in)
    members = load_arc_members(arc_in)

    # Prepare mutable member buffers
    slot_bufs: dict[int, bytearray] = {}
    for slot in [8, 9, 10] + list(range(882, 979)):
        if slot in members:
            off, sz = members[slot]
            slot_bufs[slot] = bytearray(arc_in[off : off + sz])

    # Clear ZeroHash leftover untranslated kanji 0x0124 in Slot 10 'I see' messages
    if 10 in slot_bufs:
        s10 = slot_bufs[10]
        for k_off in (0x016034, 0x01604C, 0x016064, 0x016ECC, 0x016EE0, 0x016EF4):
            for p in range(k_off - 8, k_off + 12, 2):
                if struct.unpack_from("<H", s10, p)[0] == 0x0124:
                    struct.pack_into("<H", s10, p, 0x0000)

    stats = {"total": 0, "patched": 0, "overflows": [], "max_pad_words": 0}
    seen_ranges: dict[str, list[tuple[int, int, str]]] = {}

    for batch_path in sorted(batches_dir.glob("batch_*.json")):
        entries = json.loads(batch_path.read_text(encoding="utf-8"))
        for entry in entries:
            stats["total"] += 1
            if use_english:
                text = entry["en"]
            else:
                text = entry.get("es") or ""
                if not text.strip():
                    raise ValueError(f"Empty Spanish translation in {batch_path.name}: {entry['id']}")
                if entry.get("trailing_nl") and not text.endswith("\n"):
                    text = text + "\n"

            tokens = tokenize_text(text, use_english_table=use_english)
            target = entry["target"]
            off = entry["offset"]
            cap_bytes = entry["cap_bytes"]
            dest = resolve_reinsert_buffer(target, exe_mut, slot_bufs)
            require_reinsert_span(dest, off, cap_bytes, target)
            try:
                words, pad_words = encode_tokens_fitted(
                    tokens,
                    cap_bytes,
                    allow_packed=bool(entry["allow_packed"]),
                    fixed_pad_lines=bool(entry.get("fixed_pad_lines", False)),
                )
            except ValueError as exc:
                stats["overflows"].append(f"{entry['id']} ({entry['target']}+0x{entry['offset']:X}): {exc}")
                continue

            if not use_english and pad_words > stats["max_pad_words"] and entry["region"] in ("slot10_dialogue", "event_script"):
                stats["max_pad_words"] = pad_words

            # CRITICAL: If words ends in 0xFFFE (\n) and pad_words > 0, place 0x0000 padding
            # BEFORE the trailing 0xFFFE (just like ZeroHash) so it never wraps an empty line after \n!
            if pad_words > 0 and words and words[-1] == 0xFFFE and not entry.get("fixed_pad_lines", False):
                out_words = list(words[:-1]) + ([0x0000] * pad_words) + [0xFFFE]
            else:
                out_words = list(words) + ([0x0000] * pad_words)
            out_bytes = rc.encode_words(out_words)
            if len(out_bytes) != entry["cap_bytes"]:
                raise AssertionError(
                    f"{entry['id']}: expected {entry['cap_bytes']}B, got {len(out_bytes)}B"
                )

            seen_ranges.setdefault(target, []).append((off, off + len(out_bytes), entry["id"]))

            dest[off : off + len(out_bytes)] = out_bytes
            stats["patched"] += 1

    # Overlap guard
    for target, spans in seen_ranges.items():
        spans.sort()
        for (s1, e1, id1), (s2, e2, id2) in zip(spans, spans[1:]):
            if e1 > s2:
                raise AssertionError(f"Overlap in {target}: {id1} [{s1:X}..{e1:X}] vs {id2} [{s2:X}..{e2:X}]")

    # Write mutated buffers back into FILE.ARC (preserving exact offsets/sizes!)
    for slot, buf in slot_bufs.items():
        off, sz = members[slot]
        if len(buf) != sz:
            raise AssertionError(f"Slot {slot} size mutated: {len(buf)} != {sz}")
        arc_mut[off : off + sz] = buf

    return bytes(exe_mut), bytes(arc_mut), stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-dir", type=Path, required=True)
    ap.add_argument("--batches-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--verify-english", action="store_true", help="Reinsert unmodified en text for lossless round-trip check")
    args = ap.parse_args()

    exe_in = (args.in_dir / "SLPM_866.51").read_bytes()
    arc_in = (args.in_dir / "FILE.ARC").read_bytes()
    exe_out, arc_out, stats = apply_batches(exe_in, arc_in, args.batches_dir, use_english=args.verify_english)

    if stats["overflows"]:
        print(f"OVERFLOWS ({len(stats['overflows'])}):", file=sys.stderr)
        for line in stats["overflows"][:30]:
            print("  " + line, file=sys.stderr)
        raise SystemExit(1)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "SLPM_866.51").write_bytes(exe_out)
    (args.out_dir / "FILE.ARC").write_bytes(arc_out)
    print(f"Reinserted {stats['patched']}/{stats['total']} entries with 0 overflows (max_pad_words={stats['max_pad_words']}).")


if __name__ == "__main__":
    main()
