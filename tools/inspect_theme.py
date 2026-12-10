#!/usr/bin/env python3
"""Read-only inspector for ZIP-based ColorOS-style theme packages.

No archive members are extracted. The tool inventories top-level files,
recognizes ZIP-based nested packages, and parses small XML metadata files.
Only Python's standard library is required.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import zipfile
from pathlib import PurePosixPath
from typing import Any
from xml.etree import ElementTree

MAX_MEMBERS = 20_000
MAX_XML_BYTES = 2_000_000
MAX_TOTAL_UNCOMPRESSED = 2_000_000_000
MAX_NESTED_PACKAGES = 100
MAX_NESTED_BYTES = 64_000_000
MAX_NESTED_MEMBERS = 10_000


def _safe_name(name: str) -> bool:
    # ZIP paths conventionally use '/', but reject Windows-style traversal too.
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    first_part = path.parts[0] if path.parts else ""
    return (
        "\x00" not in name
        and not path.is_absolute()
        and not normalized.startswith("//")
        and not re.match(r"^[A-Za-z]:", normalized)
        and not re.fullmatch(r"[A-Za-z]:", first_part)
        and ".." not in path.parts
    )


def _xml_summary(raw: bytes) -> dict[str, Any]:
    root = ElementTree.fromstring(raw)
    summary: dict[str, Any] = {
        "root_tag": root.tag,
        "root_attributes": root.attrib,
    }
    if root.tag.lower().endswith("themeinfo"):
        summary["metadata"] = {
            child.tag: (child.text or "").strip()
            for child in root
            if child.text and child.text.strip()
        }
    return summary


def _inspect_nested(name: str, raw: bytes) -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": name,
        "valid_zip": False,
        "member_count": 0,
        "members": [],
        "xml_files": [],
        "errors": [],
    }
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            result["valid_zip"] = True
            result["member_count"] = len(infos)
            if len(infos) > MAX_NESTED_MEMBERS:
                result["errors"].append("Nested member count exceeds safety limit.")
                return result
            if sum(item.file_size for item in infos) > MAX_NESTED_BYTES:
                result["errors"].append("Nested uncompressed size exceeds safety limit.")
                return result
            for info in infos:
                result["members"].append(info.filename)
                if not _safe_name(info.filename):
                    result["errors"].append(f"Unsafe nested path: {info.filename}")
                    continue
                if info.filename.lower().endswith(".xml") and info.file_size <= MAX_XML_BYTES:
                    try:
                        result["xml_files"].append({
                            "path": info.filename,
                            **_xml_summary(archive.read(info)),
                        })
                    except (ElementTree.ParseError, OSError, RuntimeError) as exc:
                        result["xml_files"].append({
                            "path": info.filename,
                            "parse_error": str(exc),
                        })
    except (zipfile.BadZipFile, OSError, ValueError) as exc:
        result["errors"].append(str(exc))
    return result


def inspect_archive(path: str) -> dict[str, Any]:
    report: dict[str, Any] = {
        "archive": path,
        "valid_zip": False,
        "member_count": 0,
        "total_uncompressed_bytes": 0,
        "unsafe_paths": [],
        "nested_archives": [],
        "packages": [],
        "xml_files": [],
        "theme_info": None,
        "errors": [],
    }

    try:
        with zipfile.ZipFile(path) as archive:
            infos = archive.infolist()
            report["valid_zip"] = True
            report["member_count"] = len(infos)

            if len(infos) > MAX_MEMBERS:
                report["errors"].append(
                    f"Member count exceeds safety limit ({MAX_MEMBERS})."
                )
                return report

            total_size = sum(info.file_size for info in infos)
            report["total_uncompressed_bytes"] = total_size
            if total_size > MAX_TOTAL_UNCOMPRESSED:
                report["errors"].append(
                    "Total uncompressed size exceeds safety limit."
                )
                return report

            nested_count = 0
            for info in infos:
                name = info.filename
                if not _safe_name(name):
                    report["unsafe_paths"].append(name)
                    continue

                if name.lower().endswith((".zip", ".theme", ".mtz")):
                    report["nested_archives"].append(name)

                if name.lower().endswith(".xml") and info.file_size <= MAX_XML_BYTES:
                    try:
                        summary = {"path": name, **_xml_summary(archive.read(info))}
                        report["xml_files"].append(summary)
                        if name.lower() == "themeinfo.xml":
                            report["theme_info"] = summary
                    except (ElementTree.ParseError, OSError, RuntimeError) as exc:
                        report["xml_files"].append({
                            "path": name,
                            "parse_error": str(exc),
                        })

                # ColorOS theme subpackages may be ZIP files without a suffix.
                if (not info.is_dir() and info.file_size <= MAX_NESTED_BYTES
                        and nested_count < MAX_NESTED_PACKAGES):
                    try:
                        raw = archive.read(info)
                        if raw.startswith(b"PK") and zipfile.is_zipfile(io.BytesIO(raw)):
                            report["packages"].append(_inspect_nested(name, raw))
                            nested_count += 1
                    except (OSError, RuntimeError, zipfile.BadZipFile):
                        continue

    except (zipfile.BadZipFile, OSError, ValueError) as exc:
        report["errors"].append(str(exc))

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to a ZIP-based theme/archive file")
    args = parser.parse_args(argv)

    result = inspect_archive(args.archive)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["valid_zip"] and not result["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
