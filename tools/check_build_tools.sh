#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
APKTOOL="${APKTOOL:-}"
REPORT_DIR="${REPORT_DIR:-$PROJECT_ROOT/toolchain-report}"
mkdir -p "$REPORT_DIR"
REPORT="$REPORT_DIR/toolchain-check.txt"
: > "$REPORT"

missing=0
warn=0
{
  echo "A12s Liquid Glass build-toolchain preflight"
  echo "Project root: $PROJECT_ROOT"
  echo "Date (UTC): $(date -u +%FT%TZ)"
  echo
  echo "[Required commands]"
} | tee -a "$REPORT"

required_commands=(
  java python3 git curl wget 7z zip lz4 zstd simg2img img2simg
  mkfs.erofs fsck.erofs mkfs.f2fs fuse2fs e2fsck
  zipalign unzip jq perl xxd modprobe brotli pv bc sha256sum file xz mount mountpoint
)

for cmd in "${required_commands[@]}"; do
  if command -v "$cmd" >/dev/null 2>&1; then
    printf 'OK      %s -> %s\n' "$cmd" "$(command -v "$cmd")" | tee -a "$REPORT"
  else
    printf 'MISSING %s\n' "$cmd" | tee -a "$REPORT"
    missing=$((missing + 1))
  fi
done

echo | tee -a "$REPORT"
echo "[Java runtime]" | tee -a "$REPORT"
if command -v java >/dev/null 2>&1; then
  java -version 2>&1 | tee -a "$REPORT"
  java_major="$(java -version 2>&1 | awk -F '[".]' '/version/ {print $2; exit}')"
  if [[ "${java_major:-0}" =~ ^[0-9]+$ ]] && (( java_major >= 25 )); then
    echo "OK      Java major version $java_major (>=25)" | tee -a "$REPORT"
  else
    echo "MISSING Java 25 or newer is required by the pinned ProjectDozG build scripts." | tee -a "$REPORT"
    missing=$((missing + 1))
  fi
fi

echo | tee -a "$REPORT"
echo "[APKTool]" | tee -a "$REPORT"
if [[ -n "$APKTOOL" && -f "$APKTOOL" ]]; then
  echo "APKTool jar: $APKTOOL" | tee -a "$REPORT"
  java -jar "$APKTOOL" --version 2>&1 | tee -a "$REPORT" || {
    echo "MISSING APKTool jar could not execute." | tee -a "$REPORT"
    missing=$((missing + 1))
  }
else
  echo "MISSING APKTOOL must point to the APKTool jar from the pinned ProjectDozG checkout." | tee -a "$REPORT"
  missing=$((missing + 1))
fi

echo | tee -a "$REPORT"
echo "[ProjectDozG checkout files]" | tee -a "$REPORT"
for path in scripts/ProjectDozG.sh scripts/device_utils.sh scripts/debloat.sh installer GoFileDownloader/requirements.txt; do
  if [[ -e "$PROJECT_ROOT/$path" ]]; then
    echo "OK      $path" | tee -a "$REPORT"
  else
    echo "MISSING $path" | tee -a "$REPORT"
    missing=$((missing + 1))
  fi
done

echo | tee -a "$REPORT"
echo "[ProjectDozG bundled tool binaries]" | tee -a "$REPORT"
bundled_files=(
  "external-bin/java/apktool.jar"
  "external-bin/java/omc-decoder.jar"
  "external-bin/lp/lpmake"
  "external-bin/lp/lpunpack"
  "external-bin/ext4/make_ext4fs"
  "external-bin/f2fs-tools/mkfs.f2fs"
  "external-bin/f2fs-tools/sload.f2fs"
  "external-bin/erofs-utils/mkfs.erofs"
  "external-bin/erofs-utils/extract.erofs"
  "external-bin/py_scripts/imgextractor.py"
  "external-bin/py_scripts/sdat2img.py"
  "external-bin/samloader/samloader"
  "external-bin/signapk/signapk.jar"
  "external-bin/signapk/apksigner.jar"
  "external-bin/AIK/unpackimg.sh"
  "external-bin/AIK/repackimg.sh"
)
for path in "${bundled_files[@]}"; do
  if [[ -f "$PROJECT_ROOT/$path" ]]; then
    printf 'OK      %s\\n' "$path" | tee -a "$REPORT"
  else
    printf 'MISSING %s\\n' "$path" | tee -a "$REPORT"
    missing=$((missing + 1))
  fi
done

echo | tee -a "$REPORT"
echo "[Python package consistency]" | tee -a "$REPORT"
if python3 -m pip check >>"$REPORT" 2>&1; then
  echo "OK      pip dependency check" | tee -a "$REPORT"
else
  echo "MISSING pip reports dependency conflicts; inspect report." | tee -a "$REPORT"
  missing=$((missing + 1))
fi

echo | tee -a "$REPORT"
if (( missing == 0 )); then
  echo "RESULT: PASS (all required tool checks passed)" | tee -a "$REPORT"
else
  echo "RESULT: FAIL ($missing required check(s) failed)" | tee -a "$REPORT"
fi
echo "Report: $REPORT"

(( missing == 0 ))
