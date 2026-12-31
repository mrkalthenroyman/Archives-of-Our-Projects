# Archive layout and classification rules

This document describes the proposed repository structure for the export dated 2026-12-31.

## Project areas

### `01-Corp_Engine/`

Contains Corp_Engine and memory-system work: phases, WP1 contracts, ABI/versioning material, platform and memory foundation work, validation, tests, logs, and packaged snapshots.

### `02-miniaudio/`

Contains the miniaudio repair/re-engineering archive: source fragments, C/C++ tests, patch files, diffs, strict-warning output, sanitizer results, build logs, comparisons, and packaged snapshots. Versioned files remain separate.

### `03-Carnivores/`

- `Remake/`: engine foundation, Audio Engine platform foundation, legacy project reviews, and later remake documentation.
- `Ice-Age-Research/`: AI19 comparisons, executable references, disassembly, and version research.
- `Map-Research/`: AREA maps/resources, PRJ/GRP analysis, bridge/terrain work, Blender packages, and reconstruction reports.
- `General-Research/`: other clearly identified Carnivores research and tools.

### `04-Other-Projects/`

For material clearly associated with a different, identifiable project. It is deliberately not used as a catch-all.

### `90-Needs-Classification/`

A temporary, explicit review queue for root-level files whose names do not provide enough evidence for reliable assignment. Keeping these files here is safer than guessing.

### `00-Metadata/`

Contains the original export index and manifest, a newly generated manifest for the organized repository paths, a CSV catalog, and a machine-readable import report.

## How root-level files are classified

The organizer uses conservative filename rules. Existing folder context takes priority over filename matching. Root-level items are assigned in this order:

1. miniaudio / `ma_` material → `02-miniaudio/`
2. Corp_Engine, WP, memory-layer, or ABI material → `01-Corp_Engine/`
3. AREA, map/resource, terrain, bridge, Blender, PRJ, or GRP material → `03-Carnivores/Map-Research/`
4. Carnivores, Ice Age, AI19, executable, hunter/creature, or legacy-engine material → the relevant `03-Carnivores/` area
5. Everything else → `90-Needs-Classification/`. The `04-Other-Projects/` area is reserved for files that a later human review can confidently associate with a separate project; the current automatic pass does not guess at those assignments.

The rules are intentionally conservative. Later review can move a file without changing its bytes; the original export manifest remains available for provenance.

## Duplicate and integrity policy

- Files with distinct original names remain distinct, including names ending in `(1)` and version tags.
- If two archive entries map to the same repository path, the organizer adds a deterministic `__duplicate_N` suffix. It never overwrites an existing file.
- Every imported file receives a SHA-256 entry in `00-Metadata/MANIFEST_SHA256.txt`.
- `00-Metadata/FILE_CATALOG.csv` records the ZIP entry name, final repository path, byte size, extension, and SHA-256.
- The organizer rejects path traversal and symbolic-link entries.
