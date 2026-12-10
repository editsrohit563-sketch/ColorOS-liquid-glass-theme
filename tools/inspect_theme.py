#!/usr/bin/env python3
"""Read-only inspector for ZIP-based theme packages.

The tool never extracts archive members. It lists paths, detects nested ZIP
files, and summarizes parseable XML files while enforcing size limits.
Only Python's standard library is required.
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import PurePosixPath
from typing import Any
from xml.etree import ElementTree

MAX_MEMBERS = 20_000
MAX_XML_BYTES = 2_000_000
MAX_TOTAL_UNCOMPRESSED = 2_000_000_000


def _safe_name(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def inspect_archive(path: str) -> dict[str, Any]:
    report: dict[str, Any] = {
        "archive": path,
        "valid_zip": False,
        "member_count": 0,
        "total_uncompressed_bytes": 0,
        "unsafe_paths": [],
        "nested_archives": [],
        "xml_files": [],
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

            for info in infos:
                name = info.filename
                if not _safe_name(name):
                    report["unsafe_paths"].append(name)
                    continue

                if name.lower().endswith((".zip", ".theme", ".mtz")):
                    report["nested_archives"].append(name)

                if name.lower().endswith(".xml") and info.file_size <= MAX_XML_BYTES:
                    try:
                        raw = archive.read(info)
                        root = ElementTree.fromstring(raw)
                        report["xml_files"].append({
                            "path": name,
                            "root_tag": root.tag,
                            "root_attributes": root.attrib,
                        })
                    except (ElementTree.ParseError, OSError, RuntimeError) as exc:
                        report["xml_files"].append({
                            "path": name,
                            "parse_error": str(exc),
                        })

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
