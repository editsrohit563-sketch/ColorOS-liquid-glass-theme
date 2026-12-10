# Research notes and compatibility boundaries

## Target

- Device: Realme Narzo 90x 5G
- Model: RMX5264
- Software reported by the owner: ColorOS 17
- Desired installation: official theme application/import path
- Root or bootloader modification: out of scope

## Confirmed project constraints

1. The project must not require root, bootloader unlocking, LSPosed, or replacing SystemUI.
2. A theme archive builder and a full SystemUI modification are different things.
3. Generating an archive does not prove that the target Theme Store accepts it.
4. A visual asset replacement cannot be assumed to control blur intensity, panel geometry, system animations, or notification behavior.
5. A real, legally usable template/package is needed to determine the actual resource names and package structure.

## Not yet verified

- Whether RMX5264 on its current ColorOS 17 build accepts third-party theme imports.
- The exact theme archive format accepted by this device and region.
- Which SystemUI, Quick Settings, media-player, lock-screen, and notification resources are exposed to themes.
- Whether blur and translucency are controlled by theme resources or by system code.
- Whether a package built for another ColorOS/Realme UI device is portable to RMX5264.

## Required evidence before building an installable package

- Official or device-specific documentation for theme import.
- A legally usable ColorOS 17 theme package for structural inspection, or a documented public format.
- Resource inventory from that package.
- Exact device software build and Theme Store version.
- A safe test procedure that does not require weakening device security.

## Compatibility labels

Use these labels in future notes and reports:

- **Verified:** directly confirmed by authoritative documentation or a reproducible test on RMX5264.
- **Observed:** reported by the owner or seen in a reference, but not independently reproduced.
- **Hypothesis:** plausible, but needs evidence.
- **Unsupported:** outside the no-root/theme-engine scope.

## Current status

This repository currently contains analysis tooling only. No installable theme has been produced, and no claim of RMX5264 compatibility is made.


## Official realme UI 7.0 documentation findings (checked 2026-12-10)

Primary source: realme UI 7.0 User Manual
https://image01.realme.net/general/20251222/1766367044320e685db6f93624f6ca164990cc19c1237.pdf

### Verified documented customization

The manual documents Flux themes for changing wallpaper, display style, widgets, Always-On Display, Lock screen, and Home screen. It documents lock-screen widgets and quick-function shortcuts, and separately documents Home screen icon style and layout. It explicitly warns that available Flux themes and customization options may vary by device model.

Relevant manual sections:
- Flux themes, PDF pages 15–17 (manual's printed pages): https://image01.realme.net/general/20251222/1766367044320e685db6f93624f6ca164990cc19c1237.pdf#page=15
- Lock-screen widgets and quick functions: same manual, printed pages 14–15.
- Home-screen icon customization: same manual, printed page 18 onward.
- Control Center / Quick Settings: same manual, printed pages 31–33. It documents tiles, media controls, brightness and volume sliders, tile resizing/reordering, and split/classic modes.

### Important boundary

The manual describes how to customize Flux themes, but it does not document a public third-party theme import workflow or state that a user-created .theme archive can be imported. It also does not say that Flux themes can restyle Control Center / Quick Settings. Therefore:
- Lock screen, wallpaper, AOD, widgets, and home-screen styling are documented customization targets.
- Control Center appearance changes through a theme package remain unverified.
- A complete Liquid Glass Control Center cannot currently be promised through the official theme editor alone.

### Theme compatibility warning

OPPO support guidance says theme application can fail when the theme format does not meet the phone's requirements, and notes that services vary by model, region, and ColorOS version:
https://support.oppo.com/ (article mirrored at https://oppo-parts.trackit.co.in/support/unable-to-apply-a-theme-in-theme-store)

A separate OPPO support article says themes copied directly into storage may not apply on newer Theme Store versions and that themes are not universal across ColorOS versions:
https://oppo-parts.trackit.co.in/support/unable-to-apply-a-theme-in-the-theme-store-if-copy-it-to-the-phone-folder-directly

These are general support statements, not proof of exact RMX5264 behavior.

### Current decision

Do not generate a fake .theme archive or claim Theme Store compatibility without a verified package schema and import route. Continue investigating the actual RMX5264 Theme Store/Flux capabilities and publicly documented package formats. Keep all work inside the no-root/no-bootloader-unlock scope.


## Third-party ColorOS 17 theme-engine research (unofficial)

Inspected the public repository YL1526/ColorOS17-Theme-Studio:
https://github.com/YL1526/ColorOS17-Theme-Studio

Its README and source describe a builder that starts from an existing real ColorOS 17 .theme file, then modifies colors, wallpapers, icons, and selected interface images before repacking. The documented archive model is a ZIP container with themeInfo.xml and nested ZIP subpackages; the SystemUI subpackage may contain Quick Settings, notification, and volume-panel image/color resources. This is useful structural evidence, but it is an unofficial implementation based on the author's reverse-engineered theme sample, not an OPPO/realme specification.

Critical limitation: the builder requires a valid theme template. It does not establish that a new package can be generated from scratch or that a package for another model/region will import on RMX5264. Its README's import directions are not treated as verified for this device. The inspected repository did not expose a LICENSE file (LICENSE path returned 404), so its implementation is not being copied into this project; this project uses independently authored inspection code and public-format observations only.

### Resulting engineering direction

1. Build an independent, read-only inspector for the outer theme ZIP and nested package ZIPs. This has now been implemented in tools/inspect_theme.py.
2. Add tests using synthetic ZIP fixtures so the inspector can be validated without a proprietary or device-specific theme file.
3. Do not claim a buildable/installable Liquid Glass theme until a lawful compatible template and the RMX5264 import path are established.


## Inspector path-validation hardening (2026-12-10)

The archive inspector's path policy now normalizes backslashes before checking path components. It rejects parent-directory traversal using either slash convention, absolute and UNC paths, drive-letter paths, and embedded NUL characters. This is defensive validation only: the inspector still does not extract archive members or install packages. A regression test covers Windows-style traversal and drive paths; GitHub Actions run #8 completed the unit-test step successfully.


## Additional web research: Realme UI 7 and ColorOS 17 theme tooling (2026-12-10)

### Official Realme UI 7 visual baseline

Realme's official realme UI 7 page advertises Light Glass visual design with transparency and soft blur layers, and Misty Glass Control Center with a frosted-glass background.

Source: https://www.realme.com/in/realme-ui-7

This establishes a built-in glass visual treatment in the target software family. It does not establish that third-party themes can alter Control Center geometry, tile arrangement, slider shape, or blur parameters.

The realme UI 7 manual documents Flux theme editing for wallpaper, display style, widgets, Always-On Display, Lock screen, and Home screen. It notes that customization availability varies by theme/device. It does not document user-authored .theme import or Control Center restyling through Flux.

Source: https://image01.realme.net/general/20251222/1766367044320e685db6f93624f6ca164990cc19c1237.pdf

### Third-party ColorOS 17 Theme Studio: source inspection

Repository: https://github.com/YL1526/ColorOS17-Theme-Studio

The README and source describe a local Python/Pillow application with a local HTTP server, a .theme template directory, and an export/build flow. The source expects existing .theme files under a templates directory; the inspected public repository root did not contain a bundled templates directory or sample .theme file. It is a builder reference, not a ready-made theme/template download.

The README documents replacing wallpapers, icons, color resources, and selected images in a supplied template, then repacking. It describes a ZIP container with themeInfo.xml and nested ZIP packages, including a SystemUI package. This is reverse-engineered third-party evidence, not an official Realme package specification.

The inspected repository root has no visible LICENSE file. Do not copy its implementation or use its assets commercially without explicit permission or a suitable license. This project continues with independently authored inspection code.

The builder's documented startup is a local server (python server.py) and its source uses local filesystem directories for templates, uploads, and output. It is not a hosted build service as-is. Adapting the workflow to GitHub Actions would require a lawful template input and separate implementation/permission review; it cannot produce a theme without the template.

### Theme Store import compatibility warning

OPPO support guidance says theme formats are not universal across ColorOS versions and copying theme files into storage may fail on newer Theme Store versions. These are general support statements, not proof of RMX5264 behavior.

Sources:
- https://oppo-parts.trackit.co.in/support/unable-to-apply-a-theme-in-theme-store
- https://oppo-parts.trackit.co.in/support/unable-to-apply-a-theme-in-the-theme-store-if-copy-it-to-the-phone-folder-directly

### Search outcome and current decision

No lawful, publicly downloadable ColorOS 17 .theme template with confirmed RMX5264 / Realme UI 7 compatibility was located in this research pass. The ColorOS17 Theme Studio repository itself does not supply its required template. Do not fabricate a template or treat an arbitrary theme as compatible.

Continue with:
1. Search for an author-authorized or openly licensed ColorOS 17 sample template.
2. Establish the exact Theme Store import route and version behavior on RMX5264 before testing.
3. If no compatible template is found, build only documented Flux-customizable parts (wallpaper, lock screen, widgets, AOD, home screen, icons) and treat Control Center asset-level theming as unverified.
