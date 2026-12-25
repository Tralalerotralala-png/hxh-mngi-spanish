# Source handoff

> **Historical handoff.** The original next step was to validate the source dump and build a text extractor. That extractor now exists (`tools/extract_iso.py`, `tools/extract_all_text.py`). The current release is v1.0.15: `5,582` translated strings, `10/10` unit tests, and `patch/hxh-mngi-esp-v1.0.15.xdelta`. See [`STATUS.md`](STATUS.md) and [`../README.md`](../README.md).

Place a user-owned dump of the supported Japanese disc here only when it is
available locally. Do not commit or redistribute it.

Expected source properties:

- Serial: `SLPM-86651`
- Size: `129,124,800` bytes
- CRC32: `AA4F8A5E`
- MD5: `e45f41d921a446d9eeed52c16bbe94e4`
- SHA-1: `af7f343cb4b2f3f5055cef78a5238d490c63c7da`

The next implementation step is to validate the source and build an extractor
that inventories the game's text records without modifying the original image.
