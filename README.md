# Archives of Our Projects

A long-term, structured archive for the research, source-code work, reverse engineering, tools, reports, tests, and assets produced across our projects.

## Archive status

The repository is being prepared for the first full-library import.

- Source inventory: **1,096 files**
- Original uncompressed size: **464,818,210 bytes** (about **443 MiB**)
- Export package: `ChatGPT_Library_Export_2026-12-31.zip`
- The import preserves original file bytes, versioned copies, and source checksums. It does not silently discard duplicates.
- Files whose project cannot be identified safely are placed in `90-Needs-Classification/` for later review.

**Important:** the repository currently contains the archive layout, inventory, and import tool. The 1,096 source files have not yet been committed to this repository. Follow [the Arabic import guide](docs/IMPORT_GUIDE_AR.md) to add the payload from the downloaded ZIP using Git on Windows.

## Top-level structure

| Path | Contents |
|---|---|
| `00-Metadata/` | Export index, original and generated SHA-256 manifests, import report, and file catalog |
| `01-Corp_Engine/` | Corp_Engine, memory layer, platform foundation, ABI, and related work |
| `02-miniaudio/` | miniaudio source-fix work, patches, tests, comparisons, and validation |
| `03-Carnivores/` | Carnivores Remake, Ice Age research, executable/source comparisons, and map assets |
| `04-Other-Projects/` | Clearly identifiable work that belongs to another project |
| `90-Needs-Classification/` | Files kept intact but not assigned to a project without enough evidence |

## Import

See:

- [Arabic import guide](docs/IMPORT_GUIDE_AR.md)
- [Archive layout and classification rules](docs/ARCHIVE_LAYOUT.md)
- [Library inventory](docs/LIBRARY_INVENTORY.csv)
- [Organizer script](tools/organize_chatgpt_export.py)

## Preservation rules

1. Never overwrite an existing file during import.
2. Keep version suffixes such as `(1)`, `v10`, `v12`, and `fixed_v17`.
3. Preserve source files, logs, test results, patches, maps, executables, and compressed packages as distinct artifacts.
4. Do not treat a generated file as disposable solely because it is generated.
5. Record SHA-256 for every imported payload file.
6. Do not classify uncertain material by guesswork; leave it in the review queue.
