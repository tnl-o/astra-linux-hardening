#!/usr/bin/env python3
"""Идемпотентно добавляет ioapic и IOMMU в XML одной ВМ libvirt."""
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

if len(sys.argv) < 3 or sys.argv[1] == "" or sys.argv[2] not in ("intel", "amd"):
    raise SystemExit("usage: astra117-vm-iommu VM_NAME intel|amd [--check]")
name, vendor = sys.argv[1], sys.argv[2]
check = "--check" in sys.argv[3:]
if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
    raise SystemExit("unsafe VM name")
xml = subprocess.run(["virsh", "-c", "qemu:///system", "dumpxml", name],
                     check=True, text=True, capture_output=True).stdout
root = ET.fromstring(xml)
features = root.find("features")
devices = root.find("devices")
ioapic = features.find("ioapic") if features is not None else None
iommu = devices.find("iommu") if devices is not None else None
driver = iommu.find("driver") if iommu is not None else None
changed = (
    features is None or devices is None or ioapic is None
    or ioapic.get("driver") != "qemu" or iommu is None
    or iommu.get("model") != vendor or driver is None
    or driver.get("intremap") != "on" or driver.get("caching_mode") != "on"
)
if not changed:
    print("UNCHANGED")
    raise SystemExit(0)
if features is None:
    features = ET.SubElement(root, "features")
if ioapic is None:
    ioapic = ET.SubElement(features, "ioapic")
ioapic.set("driver", "qemu")
if devices is None:
    devices = ET.SubElement(root, "devices")
if iommu is None:
    iommu = ET.SubElement(devices, "iommu")
iommu.set("model", vendor)
if driver is None:
    driver = ET.SubElement(iommu, "driver")
driver.set("intremap", "on")
driver.set("caching_mode", "on")
ET.indent(root, space="  ")
updated = ET.tostring(root, encoding="unicode", xml_declaration=True)
print("CHANGED")
if not check:
    with tempfile.NamedTemporaryFile("w", prefix="astra117-iommu-", suffix=".xml", delete=False) as f:
        f.write(updated)
        temp = f.name
    try:
        subprocess.run(["virsh", "-c", "qemu:///system", "define", temp], check=True)
    finally:
        Path(temp).unlink(missing_ok=True)
