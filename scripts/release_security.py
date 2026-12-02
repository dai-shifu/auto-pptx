"""Scan exact release bytes and bind security evidence to a tagged build."""
import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from scripts.release import sha256, verified_assets


def verified_evidence(directory: Path, exe: Path, commit: str) -> list[Path]:
    sbom = directory / "sbom.cdx.json"
    report = directory / "release-security.json"
    bom = json.loads(sbom.read_text(encoding="utf-8"))
    data = json.loads(report.read_text(encoding="utf-8"))
    if (
        bom.get("bomFormat") != "CycloneDX"
        or not isinstance(bom.get("components"), list)
        or not bom["components"]
        or data.get("schemaVersion") != 1
        or data.get("commit") != commit
        or data.get("filename") != exe.name
        or data.get("sha256") != sha256(exe)
        or data.get("sbomSha256") != sha256(sbom)
        or data.get("scanner") != "ClamAV"
        or data.get("result") != "no detections"
        or not data.get("scannerVersion")
        or not isinstance(data.get("scannedAt"), str)
        or not data["scannedAt"]
    ):
        raise ValueError("Release security evidence does not match the executable")
    return [sbom, report]


def scan(directory: Path) -> None:
    info = json.loads((directory / "release-info.json").read_text(encoding="utf-8"))
    exe = verified_assets(directory, trial=info["trial"])[0]
    before = sha256(exe)
    if before != info["executable_sha256"]:
        raise ValueError("Scan input does not match package metadata")
    # A failed retry must never leave a stale successful report.
    (directory / "release-security.json").unlink(missing_ok=True)
    sbom = directory / "sbom.cdx.json"
    version = subprocess.check_output(["clamscan", "--version"], text=True, timeout=30).strip()
    # No remediation, no exclusions; any nonzero status (including errors) stops release.
    subprocess.run(
        ["clamscan", "--infected", "--no-summary", "--fail-if-cvd-older-than=2",
         "--max-filesize=128M", "--max-scansize=512M", "--alert-exceeds-max=yes", str(exe)],
        check=True, timeout=300,
    )
    if sha256(exe) != before:
        raise ValueError("Executable changed during scan")
    data = {
        "schemaVersion": 1, "commit": info["commit"], "filename": exe.name,
        "sha256": before, "sbomSha256": sha256(sbom), "scanner": "ClamAV",
        "scannerVersion": version, "result": "no detections",
        "scannedAt": datetime.now(timezone.utc).isoformat(),
        "scope": "Exact executable; a clean scan is not a guarantee of safety. SBOM covers locked Python dependencies, not every native component.",
    }
    (directory / "release-security.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )
    verified_evidence(directory, exe, info["commit"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    scan(parser.parse_args().directory)
