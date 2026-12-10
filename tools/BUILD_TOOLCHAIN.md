# Build toolchain

This project keeps its Liquid Glass integration tools separate from the upstream
ProjectDozG ROM builder. The builder is checked out at a pinned commit during CI;
its multi-gigabyte source tree is not copied into this repository.

## Required host environment

The GitHub Actions runner is Ubuntu 24.04. The workflow installs these system
packages before running ProjectDozG:

- Java 25 (Temurin): required for the pinned signing/build utilities.
- Python 3, pip, and the Python requirements in
  `GoFileDownloader/requirements.txt`.
- Archive and compression: `p7zip-full`, `zip`, `unzip`, `lz4`,
  `zstd`, `brotli`, `pv`.
- Android image utilities: `android-sdk-libsparse-utils`, `zipalign`.
- Filesystem/image utilities: `erofs-utils`, `f2fs-tools`, `e2fsprogs`,
  `fuse2fs`, `fuse3`.
- Build/runtime utilities: `build-essential`, `bc`, `jq`, `perl`,
  `xxd`, `kmod`, `curl`, `wget`, `git`.
- LZ4 development libraries: `liblz4-1`, `liblz4-dev`.
- Zstandard runtime/development libraries: `libzstd1`, `libzstd-dev`.

The workflow also attempts to install the matching
`linux-modules-extra-$(uname -r)` package and load the F2FS module. That kernel
module is optional for builds that do not need to mount F2FS images.

## Preflight

`tools/check_build_tools.sh` runs before firmware download. It checks required
commands, Java version, the APKTool JAR, expected ProjectDozG checkout files,
Python package consistency, and the actual bundled ProjectDozG binaries\n(`lpmake`, `lpunpack`, `make_ext4fs`, `mkfs.f2fs`, `sload.f2fs`, EROFS tools,\nfirmware decoder scripts, samloader, signing JARs, and Android Image Kitchen scripts).\nIt writes
`toolchain-report/toolchain-check.txt` for upload as a GitHub Actions artifact.

A successful preflight means the declared tools are present. It does not prove
that a ROM can be built or that the resulting ZIP is flashable; those require a
complete CI build and device testing.

## Scope

This stage is only about build prerequisites and diagnostics. It does not edit
donor firmware or apply the Liquid Glass UI.
