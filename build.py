#!/usr/bin/env python3
"""
Local packager for AROMA-Next-AnyKernel3.
Fetches AROMA-Next-Installer (ANI) binaries & UI assets from
Miustone/AROMA-Next-Installer releases (cached in .aroma-cache/ or supplied via
--aroma-zip for offline builds), overlays this AnyKernel3 repository on top,
and sets Unix 0755/0644 permissions & LF line endings.

In GitHub Actions, CI uses Miustone/aroma-next-action@v1 directly.
"""

import argparse
import json
import os
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / ".aroma-cache"

UPSTREAM_REPO = "Miustone/AROMA-Next-Installer"
ASSET_NAME = "AROMA-Next-Installer.zip"

EXCLUDE_PREFIXES = (".git/", ".github/", ".aroma-cache/", "dist/", "screenshots/", "__pycache__/")
EXCLUDE_NAMES = {"build.py", ".gitignore", ".DS_Store", "Thumbs.db", "README.md"}
LF_SUFFIXES = (".sh", ".edify", ".prop", ".lang", ".txt", ".rc")
LF_NAMES = {"aroma-config", "updater-script", "update-binary", "update-binary-installer"}
EXEC_NAMES = {
    "update-binary",
    "update-binary-installer",
    "busybox",
    "magiskboot",
    "magiskpolicy",
    "fec",
    "httools_static",
    "lptools_static",
    "snapshotupdater_static",
    "aroma_installer-arm64",
    "aroma_installer-arm32",
    "aroma_installer-x86_64",
    "sleep",
}


def should_exclude(rel: str, name: str) -> bool:
    if name in EXCLUDE_NAMES or rel.endswith(".zip"):
        return True
    return any(rel.startswith(p) for p in EXCLUDE_PREFIXES)


def maybe_lf(arc: str, data: bytes) -> bytes:
    p = Path(arc)
    if p.name in LF_NAMES or p.suffix in LF_SUFFIXES:
        return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return data


def mode_for(arc: str) -> int:
    p = Path(arc)
    if p.name in EXEC_NAMES or p.suffix == ".sh":
        return 0o755
    return 0o644


def gh_request(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "AROMA-Next-AnyKernel3/1.0"})
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def resolve_aroma_zip(version: str, local_zip: str) -> tuple[Path, str]:
    if local_zip:
        p = Path(local_zip).resolve()
        if not p.is_file():
            raise SystemExit(f"Local ANI ZIP not found: {p}")
        return p, f"local:{p.name}"

    if version.lower() == "latest":
        api_url = f"https://api.github.com/repos/{UPSTREAM_REPO}/releases/latest"
    else:
        api_url = f"https://api.github.com/repos/{UPSTREAM_REPO}/releases/tags/{version}"

    meta = json.loads(gh_request(api_url).decode("utf-8"))
    tag = meta.get("tag_name", version)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = CACHE_DIR / f"{tag}-{ASSET_NAME}"
    if cached.is_file():
        return cached, tag

    dl_url = None
    for a in meta.get("assets", []):
        if a.get("name") == ASSET_NAME:
            dl_url = a.get("browser_download_url")
            break
    if not dl_url:
        raise SystemExit(f"Asset '{ASSET_NAME}' not found in {UPSTREAM_REPO} release '{tag}'")

    print(f"[ani] Downloading {ASSET_NAME} ({tag}) -> {cached.relative_to(ROOT)} ...")
    cached.write_bytes(gh_request(dl_url))
    return cached, tag


def should_include_from_ani(arc: str, archs: set[str]) -> bool:
    if arc.startswith("META-INF/com/google/android/bin/aroma_installer-"):
        return arc.rsplit("-", 1)[-1] in archs
    if arc.startswith("META-INF/com/google/android/aroma/"):
        return not arc.endswith((".edify", "changelog.txt"))
    return False


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a flashable AROMA-Next-AnyKernel3 ZIP")
    ap.add_argument("-o", "--output", default="dist/AROMA-Next-AnyKernel3.zip", help="Output ZIP path")
    ap.add_argument("--aroma-version", default="latest", help="ANI release tag (default: latest)")
    ap.add_argument("--aroma-zip", default="", help="Optional local AROMA-Next-Installer.zip for offline builds")
    ap.add_argument("--architectures", default="arm64,arm32", help="Comma-separated ANI archs (default: arm64,arm32)")
    args = ap.parse_args()

    archs = {a.strip() for a in args.architectures.split(",") if a.strip()}
    ani_zip, resolved_tag = resolve_aroma_zip(args.aroma_version, args.aroma_zip)

    entries: dict[str, tuple[bytes, int]] = {}
    with zipfile.ZipFile(ani_zip, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            arc = info.filename
            if should_include_from_ani(arc, archs):
                entries[arc] = (maybe_lf(arc, zf.read(info)), mode_for(arc))

    # Overlay AnyKernel3 repository files on top
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if should_exclude(rel, p.name):
            continue
        entries[rel] = (maybe_lf(rel, p.read_bytes()), mode_for(rel))

    out_zip = (ROOT / args.output).resolve()
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arc in sorted(entries.keys()):
            data, mode = entries[arc]
            zi = zipfile.ZipInfo(arc)
            zi.create_system = 3  # Unix
            zi.external_attr = mode << 16
            zf.writestr(zi, data, compress_type=zipfile.ZIP_DEFLATED)

    print(f"[ok] Created {out_zip} ({out_zip.stat().st_size:,} bytes, {len(entries)} entries, ANI {resolved_tag})")


if __name__ == "__main__":
    main()
