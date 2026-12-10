# Build toolchain

This project keeps its Liquid Glass integration files separate from the upstream
ProjectDozG ROM builder. **The ProjectDozG tools have not been copied into this
repository.** The workflow checks out the upstream repository at a pinned commit
into the cloud runner. That checkout supplies its bundled APKTool, LP tools,
filesystem/image tools, Samsung firmware downloader, installer, and A12s
vendor/ODM prebuilts. This avoids maintaining a second, divergent copy of the
upstream source tree.

## Required host environment

The GitHub Actions runner is Ubuntu 24.04. The workflow installs these system
packages before running ProjectDozG:

- Java 25 (Temurin).
- Python 3, pip, and the Python requirements in
  `GoFileDownloader/requirements.txt`.
- Archive and compression: `p7zip-full`, `zip`, `unzip`, `lz4`,
  `zstd`, `brotli`, `pv`, `xz-utils`.
- Android image utilities: `android-sdk-libsparse-utils`, `zipalign`.
- Filesystem/image utilities: `erofs-utils`, `f2fs-tools`, `e2fsprogs`,
  `fuse2fs`, `fuse3`.
- Build/runtime utilities: `build-essential`, `bc`, `jq`, `perl`,
  `xxd`, `kmod`, `curl`, `wget`, `git`, `file`.
- LZ4 development libraries: `liblz4-1`, `liblz4-dev`.
- Zstandard runtime/development libraries: `libzstd1`, `libzstd-dev`.

The workflow also attempts to install the matching
`linux-modules-extra-$(uname -r)` package and load the F2FS module. That kernel
module is optional for builds that do not need to mount F2FS images.

## Upstream bundled tools

The pinned ProjectDozG checkout contains important tools under `external-bin/`,
including APKTool, OMC decoder, `lpmake`, `lpunpack`, `make_ext4fs`,
F2FS and EROFS utilities, image conversion scripts, samloader, signing JARs,
and Android Image Kitchen scripts. These are supplied by the upstream checkout
at build time; they are not currently stored as copies in this repository.

## Preflight

`tools/check_build_tools.sh` runs before firmware download. It checks required
system commands, Java version, APKTool execution, expected ProjectDozG checkout
files, Python package consistency, and the presence of the bundled upstream
tools. It writes `toolchain-report/toolchain-check.txt` for upload as a
GitHub Actions artifact.

A successful preflight means the declared tools are present. It does not prove
that a ROM can be built or that the resulting ZIP is flashable; those require a
complete CI build and device testing.

## Scope

This stage is only about build prerequisites and diagnostics. It does not edit
donor firmware or apply the Liquid Glass UI.

## Automated smoke test

The separate `toolchain-preflight.yml` workflow checks the build environment and
bundled utilities without downloading Samsung firmware or building a ROM. It
runs on matching pushes to the project branch and can also be started manually
from the GitHub Actions page.
