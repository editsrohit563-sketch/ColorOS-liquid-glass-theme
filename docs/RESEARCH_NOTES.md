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
