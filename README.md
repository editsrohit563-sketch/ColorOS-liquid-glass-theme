# ColorOS Liquid Glass Theme

An experimental, no-root theme project for investigating and building a Liquid Glass-inspired visual theme for the Realme Narzo 90x 5G (RMX5264) running ColorOS 17.

## Project status

**Research and tooling scaffold only.** This repository does not yet contain an installable theme package.

### Target appearance
- Frosted/translucent panels and cards
- Coordinated quick-settings and media-player artwork
- Matching lock-screen, notification, wallpaper, and icon styling
- A consistent glass-inspired visual language

### Non-negotiable constraints
- No root, bootloader unlock, LSPosed, or SystemUI patching
- Prefer the official Realme/ColorOS theme application path
- Do not assume that a generic ColorOS theme package is compatible with this exact Realme device
- Do not claim that a visual asset can change system blur, layout, or animations unless verified on-device

## Repository layout

- `docs/RESEARCH_NOTES.md` — verified facts, open questions, and compatibility boundaries
- `tools/inspect_theme.py` — safe, read-only archive inspection utility
- `tests/` — automated tests for the inspector
- `.github/workflows/ci.yml` — runs tests on pushes and pull requests

## Theme input

A genuine, legally usable ColorOS 17 theme/template is still required before a device-specific package can be built. Do not use an arbitrary Xiaomi `.mtz` or an unrelated vendor theme as if it were a compatible ColorOS package.

## Inspecting a theme archive

The inspector uses only the Python standard library and does not extract files:

```bash
python tools/inspect_theme.py path/to/theme-file
```

It reports archive entries, nested ZIP archives, and parseable XML files. It is an analysis tool, not a theme compiler.

## Compatibility policy

A package is considered compatible only after its format and import path are established and it has been tested on the target device. Build success alone does not prove Theme Store acceptance or correct SystemUI rendering.


## Latest engineering progress (2026-12-10)

- The read-only inspector now identifies ZIP-based nested theme subpackages (including subpackages without filename extensions), inventories their members, and summarizes XML metadata.
- Automated tests cover outer archive parsing, theme metadata, nested package inspection, unsafe paths, and invalid ZIP files.
- GitHub Actions CI has passed for the nested-package inspector test update.
- Official realme UI 7.0 documentation has been reviewed. Flux theme customization is documented for wallpapers, lock screen, home screen, widgets, and AOD; Control Center restyling and public third-party import are not documented there.
- No installable RMX5264 theme has been built. A lawful compatible source template and verified import path remain the gating requirements.


## Archive-safety improvement (2026-12-10)

- The inspector now rejects ZIP member paths that use Windows-style traversal separators, absolute/UNC paths, drive-letter paths, and embedded NUL characters, in addition to POSIX-style traversal.
- A regression test covers Windows traversal and drive-letter paths.
- GitHub Actions run #8 executed the unit-test step successfully after this change.


## Additional research update (2026-12-10)

- Official realme UI 7 marketing confirms built-in Light Glass styling and a Misty Glass Control Center.
- The official manual documents Flux customization for lock screen, home screen, wallpaper, widgets, and AOD, but does not document third-party `.theme` import or Control Center restyling.
- The researched third-party ColorOS 17 Theme Studio requires a real `.theme` template; its public repository does not include one. Its local builder is not a ready-made hosted build service.
- No lawful public template with confirmed RMX5264 compatibility has been found yet. See `docs/RESEARCH_NOTES.md` for sources and boundaries.


## Public template audit (2026-12-10)

A second read-only audit checked two more public GitHub candidates. ColorOS17-Theme-Studio has no visible license and ships no template archive; Coloros-themes has an MIT repository license but no committed `.theme` archive, uses root/LSPosed-oriented workflows, and has no RMX5264 test evidence. Neither is an eligible source template. No package was built. See [research notes](docs/RESEARCH_NOTES.md) for the candidate-by-candidate evidence and remaining gates.
