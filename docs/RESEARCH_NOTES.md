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
