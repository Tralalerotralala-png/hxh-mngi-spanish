# Context review queue

This file tracks resolution of previously ambiguous glyph/context items and remaining genuine localization context questions.

## 1. Resolved legacy collisions (2026-12-06 audit)

Once `tools/record_codec.py` solved the mixed-case single-16bit and packed-8bit encodings, every legacy "collision" in `FILE.ARC` resolved cleanly without duplicate glyph aliases:

| Legacy item | Offset | Raw words | True decoded token | Full decoded context |
| --- | --- | --- | --- | --- |
| `YUNI` / `SUWA` #1 | `0x001419CA` | `003D 0050 0042 004E` | `bugs` | `"Desert Horn Bug / Gather 5 desert / horn bugs."` |
| `YUNI` / `SUWA` #2 | `0x00143E44` | `002D 003C 0044 0055` | `Raiz` | `"Slime Cull / Cull the slimes / swarming in Raiz / Plains."` |
| `TRAP` / `KARI` | `0x00141236` | `0041 004D 004A 0048` | `from` | `"Dinosaur Hide / Gather hide from / 5 dinosaurs."` |
| `SLEEP` alias `004E=S` | `0x001412D4` | `004E 004B 0040 0040 003F` | `speed` | `"Speed Rat / Hunt 2 speed / rats to eat."` |
| `CAVE` alias `0042=C` | `0x04B55742` | `0042 004A 0049 0040` | `gone` | `"gone."` |
| `TAR` (`CONTEXT_TERM_CANDIDATES`) | `0x0013CBF2`, `0x0013E30A` | `0041 004A 004D` | `for` | `"for"` / `"for / m"` |
| `MOS` (`CONTEXT_TERM_CANDIDATES`) | `0x0014DB74` | `0034 0020 002E` | `YES` | `"  YES "` |

## 2. Genuine open context questions (post-audit)

1. **`0x0038` numeric template slot (`########J`)**: Confirmed as the variable digit-field placeholder (`width=11`) in `"On hand: ########J"` and `"Comes to #######Jenny."`. Confirm rendered glyph in DuckStation (likely space-padded digit frame or blank slot).
2. **`0x0056` (`♪`), `0x0059` (`♣`), `0x00AF` (`"`)**: Visual glyph shapes require screenshot confirmation in emulator (`0x0056` and `0x0059` appear as emotive sentence suffixes; `0x00AF` has width `7` adjacent to `0x00AE` `'` width `4`).
3. **`Town Underground Mall` (`TownMall`)**: Verify against Japanese `FILE.ARC` / `RIBAIAN` walkthrough whether `Town` is an English proper name or generic `Ciudad` (`Centro comercial subterráneo`).
4. **8-char / 10-char Spanish UI abbreviations**: Confirm final Spanish abbreviations for `SLPM_866.51` fixed-width slots (`SmithBnd` → `BndHerr`, `DarkLens` → `LntOscur`, `TigrBoot` → `BotTigre`, `AngelBreth` → `AlientoÁng`, etc.) and Japanese character register (`tú` vs `usted`) once clean logical extraction runs locally.

## 3. Affinity prompt and opening briefing (v1.0.3)

The Japanese retail disc is the reference for this comparison. The Japanese original and the English patch use different record offsets for the briefing, so align the scene by speaker and turn order.

- Both affinity panels use «Por último, / Afinidad de Nen». The packed encoding fits the 38- and 42-byte slots.
- The Nen requirement appears in the Japanese scene at Slot 10 +386828 (speaker 003A). The v1.0.4 wording «El juego exige Nen. / Ni siquiera puedo entrar...» emphasizes the barrier to entering Greed Island.
- The reply at Japanese Slot 10 +387134 (speaker 003B) acknowledges Cameri's request and takes it on. «Entiendo lo que pide. / Nos encargamos.» keeps the shift from the individual speaker to the group.
- At Japanese Slot 10 +387284, speaker 003B asks about the backup arrangements. The same term recurs at +388230, and the next reply describes tracking Nen from outside the game. Version 1.0.6 restores «¿El respaldo es fiable, / verdad?» to retain the explicit question about reliability.

Last updated: 2026-12-07
