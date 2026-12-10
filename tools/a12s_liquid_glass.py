#!/usr/bin/env python3
"""Audit Samsung firmware APK resources before applying the A12s Liquid Glass theme.

This first stage is deliberately non-destructive: it decodes SystemUI and Settings,
records real resource names/IDs, and produces a JSON report. Theme patches must be
mapped to resources that actually exist in the selected donor firmware.
"""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

KEYWORDS = (
    "quick", "qs_", "panel", "notification", "volume", "brightness",
    "slider", "dialog", "card", "background", "ripple", "lockscreen",
    "lock_screen", "about", "device",
)
TARGETS = ("systemui", "settings")

def find_apks(root: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for apk in root.rglob("*.apk"):
        name = apk.name.lower()
        if name == "framework-res.apk":
            found["framework-res"] = apk
        elif name == "systemui.apk" or ("systemui" in name and "plugin" not in name):
            found.setdefault("systemui", apk)
        elif name == "settings.apk" or name.startswith("settings"):
            found.setdefault("settings", apk)
    return found

def run(command: list[str]) -> None:
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n"
            f"{result.stdout[-3000:]}\n{result.stderr[-5000:]}"
        )

def resource_inventory(decoded: Path) -> list[dict[str, str]]:
    public_xml = decoded / "res" / "values" / "public.xml"
    if not public_xml.exists():
        return []
    root = ET.parse(public_xml).getroot()
    items: list[dict[str, str]] = []
    for node in root.findall("public"):
        kind = node.attrib.get("type", "")
        name = node.attrib.get("name", "")
        if name and any(word in name.lower() for word in KEYWORDS):
            items.append({"type": kind, "name": name, "id": node.attrib.get("id", "")})
    return sorted(items, key=lambda item: (item["type"], item["name"]))

def audit(firmware: Path, apktool: str, output: Path) -> dict:
    firmware = firmware.resolve()
    output.mkdir(parents=True, exist_ok=True)
    apks = find_apks(firmware)
    report: dict = {
        "firmware_root": str(firmware),
        "mode": "audit-only",
        "changes_applied_to_firmware": False,
        "targets": {},
        "warnings": [],
    }
    framework = apks.get("framework-res")
    if not framework:
        report["warnings"].append("framework-res.apk was not found.")
    for target in TARGETS:
        apk = apks.get(target)
        if not apk:
            report["warnings"].append(f"{target} APK was not found.")
            continue
        with tempfile.TemporaryDirectory(prefix=f"lg-{target}-") as temp_name:
            temp = Path(temp_name)
            framework_dir = temp / "framework"
            framework_dir.mkdir()
            if framework:
                run(["java", "-jar", apktool, "if", "-p", str(framework_dir), str(framework)])
            decoded = temp / "decoded"
            run(["java", "-jar", apktool, "d", "-f", "-s", "-p", str(framework_dir),
                 "-o", str(decoded), str(apk)])
            resources = resource_inventory(decoded)
            report["targets"][target] = {
                "apk_path": str(apk),
                "candidate_resource_count": len(resources),
                "candidate_resources": resources,
            }
    (output / "resource-audit.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    summary = [
        "A12s Liquid Glass resource audit (read-only)",
        f"Firmware: {firmware}",
        "Firmware changes: NONE",
    ]
    for target, data in report["targets"].items():
        summary.append(f"{target}: {data['candidate_resource_count']} candidate resources")
        for item in data["candidate_resources"]:
            summary.append(f"  {item['type']}/{item['name']} [{item['id']}]")
    summary.extend(f"WARNING: {warning}" for warning in report["warnings"])
    (output / "resource-audit.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    return report

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    audit_parser = sub.add_parser("audit", help="Inventory target APK resources without modifying firmware")
    audit_parser.add_argument("--firmware", required=True, type=Path)
    audit_parser.add_argument("--apktool", required=True)
    audit_parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = audit(args.firmware, args.apktool, args.out)
    except (OSError, RuntimeError, ET.ParseError) as exc:
        print(f"Liquid Glass audit failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "mode": report["mode"],
        "changes_applied_to_firmware": report["changes_applied_to_firmware"],
        "targets_found": list(report["targets"]),
        "warnings": report["warnings"],
    }, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
