# A12s Liquid Glass theme layer

This directory contains the first independently authored theme resources for the
SM-A127F One UI port.

## Visual target

The intended style is a full-system Liquid Glass treatment, not just a wallpaper
or a lightly blurred panel:

- Quick Panel / notification shade with translucent layered surfaces, edge
  reflections, depth, and readable text.
- Notification cards, volume and brightness controls, dialogs, and system
  surfaces using a consistent glass language.
- Lock screen and Settings styling, including an About Device artwork card based
  on the reference supplied in the project conversation.
- System app surfaces such as Messages, where the target APK exposes compatible
  resources.
- A replaceable boot animation. Its actual Samsung animation format and install
  location must be identified from the donor firmware before changing it.

## Current source assets

- res/values/colors.xml: translucent glass palette and readable text colors.
- res/drawable/liquid_glass_surface.xml: layered glass panel with edge highlights.
- res/drawable/liquid_glass_pill.xml: pill-shaped glass control surface.
- res/drawable/liquid_glass_highlight.xml: reflection/highlight layer.
- tools/a12s_liquid_glass.py: read-only inventory of actual SystemUI and Settings
  resources in the selected donor firmware.

## Integration status

The drawable resources are design primitives, not yet wired into Samsung APKs.
The audit must identify real resource names in the exact donor firmware before
replacing any SystemUI or Settings resources. Android runtime resource overlays
can replace existing resources, but cannot add arbitrary layouts or code; deeper
blur, refraction, and animation require app/framework-level implementation.

No firmware APK is modified by the audit stage. Do not label a ROM build as
Liquid Glass-integrated until the resources are mapped, patched, rebuilt, and
tested on the SM-A127F.
