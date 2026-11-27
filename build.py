#!/usr/bin/env python3
"""
Package AROMA-Next-AnyKernel3 into a ready-to-flash ZIP archive
with proper Unix permissions (0755 on scripts/binaries) and LF line endings.
"""
import argparse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

EXCLUDE_PREFIXES = (".git/", ".github/", "dist/", "screenshots/", "__pycache__/")
EXCLUDE_NAMES = {"build.py", ".gitignore", ".DS_Store"}
LF_SUFFIXES = (".sh", ".edify", ".prop", ".lang", ".txt", ".rc")
EXEC_SUFFIXES = (".sh", "update-binary", "update-binary-installer", "busybox", "magiskboot",
                 "magiskpolicy", "fec", "httools_static", "lptools_static", "snapshotupdater_static",
                 "aroma_installer-arm64", "aroma_installer-arm32", "aroma_installer-x86_64", "sleep")


def should_exclude(rel: str, name: str) -> bool:
    if name in EXCLUDE_NAMES:
        return True
    return any(rel.startswith(p) for p in EXCLUDE_PREFIXES)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a flashable AROMA-Next-AnyKernel3 ZIP")
    ap.add_argument("-o", "--output", default="dist/AROMA-Next-AnyKernel3.zip", help="Output ZIP path")
    args = ap.parse_args()

    out_zip = (ROOT / args.output).resolve()
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(ROOT.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT).as_posix()
            if should_exclude(rel, p.name):
                continue
            data = p.read_bytes()
            if p.name in ("aroma-config", "updater-script", "update-binary", "update-binary-installer") or p.suffix in LF_SUFFIXES:
                data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            is_exec = p.name in EXEC_SUFFIXES or p.suffix == ".sh"
            zi = zipfile.ZipInfo(rel)
            zi.external_attr = (0o755 if is_exec else 0o644) << 16
            zf.writestr(zi, data, compress_type=zipfile.ZIP_DEFLATED)
            count += 1

    print(f"[ok] Created {out_zip} ({out_zip.stat().st_size:,} bytes, {count} entries)")


if __name__ == "__main__":
    main()
