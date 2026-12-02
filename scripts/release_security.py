"""Scan the exact packaged executable; return its hash only after a clean scan."""
import argparse
import json
import os
import subprocess
from pathlib import Path

from scripts.release import sha256, verified_assets


def scan(directory: Path) -> str:
    info = json.loads((directory / "release-info.json").read_text(encoding="utf-8"))
    exe = verified_assets(directory, trial=info["trial"])[0]
    before = sha256(exe)
    if before != info["executable_sha256"]:
        raise ValueError("Scan input does not match package metadata")
    print(f"Scanning {exe.name} (SHA256 {before})", flush=True)
    subprocess.run(["clamscan", "--version"], check=True, timeout=30)
    # Any detection, scanner error, stale database or scan-limit alert stops release.
    subprocess.run(
        ["clamscan", "--infected", "--fail-if-cvd-older-than=2",
         "--max-filesize=128M", "--max-scansize=512M", "--alert-exceeds-max=yes", str(exe)],
        check=True, timeout=300,
    )
    if sha256(exe) != before:
        raise ValueError("Executable changed during scan")
    print(f"Scan completed with no detections: {exe.name} (SHA256 {before})", flush=True)
    return before


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    digest = scan(parser.parse_args().directory)
    # Emit a job output only after the exact binary passed scanning.
    if output := os.environ.get("GITHUB_OUTPUT"):
        with Path(output).open("a", encoding="utf-8") as stream:
            stream.write(f"sha256={digest}\n")


if __name__ == "__main__":
    main()
