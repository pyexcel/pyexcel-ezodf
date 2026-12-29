# Memory: pyexcel-ezodf

Read alongside [AGENT.md](AGENT.md), including its changelog and version-bump rules. The repository listing has `CHANGELOG.rst` but no root `changelog.yml`, despite AGENT.md referring to one. Some inherited AGENT notes also name pyexcel-io and `pyexcel/` paths; preserve existing instructions, but verify the actual target before acting.

## Purpose and public API
- `ezodf` is a Python toolkit for creating, opening, reading, modifying and saving OpenDocument Format (ODF) files: text, spreadsheets, presentations, drawings and related document structures. It is not the pyexcel-io plugin; `pyexcel-ods3` uses the separate `pyexcel-ezodf` distribution as an ODS backend.
- `ezodf/__init__.py` re-exports the central API: `opendoc`, `newdoc`, text elements (`Paragraph`, `Heading`, `Span`, `Section`, `Hyperlink`, lists), spreadsheet `Table` as `Sheet`, `Cell`, page types, variables, whitespace helpers and `config`. Imports also register wrapper classes used by XML wrapping.
- Typical flow: `doc = ezodf.newdoc(doctype=..., filename=...)` or `ezodf.opendoc(path_or_stream)`, edit the document/body (for example `doc.sheets += ezodf.Sheet(...)`), then `doc.save()` / `doc.saveas(...)`. `newdoc(..., template=...)` opens a packaged template. `opendoc` detects packaged ODF ZIPs and flat XML ODF documents.

## Architecture
- `document.py`: `PackagedDocument` and `FlatXMLDocument`, MIME/type detection, new/open/template flows, document body setup, save and serialization. Packaged ODF delegates ZIP members to the file manager and registers content/meta/styles; flat XML serializes one XML tree.
- `filemanager.py` and `bytestreammanager.py`: packaged-file and stream storage, ZIP member access/registration, save/backup and byte serialization. ByteStreamManager serializes before opening a destination path. ZIP writes leave the mimetype entry registered even when serialization fails, so the same manager can retry. `content.py`, `meta.py`, `styles.py`, and `manifest.py` model the document's principal XML parts.
- `xmlns.py` and `base.py`: namespace-aware XML helpers, class registry/wrapping and `GenericWrapper` abstractions. Most public document elements wrap lxml nodes; preserve namespace, parent/child and wrapper-cache behavior when editing XML handling.
- `body.py`, `sheets.py`, `pages.py`, `drawingpage.py`, and `presentationpage.py`: document bodies and collections of spreadsheet sheets or presentation/drawing pages.
- `table.py`, `cells.py`, `tablerowcontroller.py`, `tablecolumncontroller.py`, `tableutils.py`, `tablenormalizer.py`, and `cellspancontroller.py`: spreadsheet table, cells, address/range access, row/column management, repeated cell normalization and spans. Repetition and sparse-cell structure are key ODF behaviors; test boundary cases when changing these.
- `text.py`, `whitespaces.py`, and `variables.py`: text structures, whitespace encoding/decoding, fields and document variables. `observer.py` broadcasts events such as `prepare_saving` and `post_saving`; `nodeorganizer.py` maintains prelude/epilogue XML blocks; `nodestructurechecker.py` validates XML structure.
- `conf.py`, `compatibility.py`, `const.py`, `timeparser.py`, `protection.py`, `propertymixins.py`, and `wrapcache.py` provide configuration, compatibility helpers, ODF constants, conversion, properties and support utilities.

## Dependencies, tests and tooling
- Runtime dependency is `lxml`; requirements additionally declare `weakrefset` only for Python <2.7. The README and packaging metadata are old and list Python 2.6/2.7 and early Python 3 versions; verify current compatibility rather than treating those declarations as current support guidance.
- Tests are a pytest-collected unittest suite under `tests/`, covering XML/namespaces, documents, tables, row/column management, text, variables, styles, pages, observers, templates and serialization. Test fixtures/examples and ODF specification files live in `specs/` and `examples/`.
- `test.sh`, `coverage.sh`, and GitHub Actions run pytest with coverage; `tox.ini` uses Python 3.9, 3.12, 3.13 and 3.14 environments. `Makefile` runs lint before tests. Test requirements include pytest, coverage, flake8, black, isort and moban tooling.

## Generated files and conventions
- `.moban.yml` imports shared pyexcel-mobans rules and uses `pyexcel-ezodf.yml`. Explicit generated targets include `README.rst`, `setup.py`, `ezodf/_version.py`, `tests/requirements.txt`, and `requirements.txt`. Check the project YAML, local `.moban.d/` templates and inherited configuration before editing generated outputs.
- `ezodf/_version.py` is generated. The project configuration says version `0.3.4`; check the requested release policy and AGENT notes before version-related edits. README says MIT, while source headers and packaging also describe MIT; retain existing copyright and license notices when touching modules.
