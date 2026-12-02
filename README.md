# AROMA-Next-AnyKernel3

> [!IMPORTANT]
> **🚀 FULL TOUCH GUI EVERYWHERE — Bye-bye Volume-Key menus! (`ANI V26.12-RC4`)**
> Flash **ANY** ANI ZIP (Modules, **AnyKernel3 Kernels**, Demo, ANF Filemanager, DFE+RO2RW) directly inside **Magisk, KernelSU & APatch Manager**, Kernel Flasher Apps, or **Custom Recovery** — opens the **exact same 60–120Hz Material 3 Touch GUI + Stereo Speaker Audio**, with **1-Tap Recovery Handover** (`openrecoveryscript` + preset replay) for live partition writes and zero leftover stub modules! *(Automatic Volume-Key fallback on Android <10 / headless)*

**Live interactive custom kernel installer template** combining **[osm0sis/AnyKernel3](https://github.com/osm0sis/AnyKernel3)** with **[AROMA-Next-Installer (`ANI`)](https://github.com/Miustone/AROMA-Next-Installer)** & **[AROMA-Next-Filemanager (`ANF`)](https://github.com/Miustone/AROMA-Next-Installer)** — supporting all modern **Android 10–17+**, **GKI 2.0**, **Non-GKI**, and **Virtual A/B** kernels!

Let your kernel users pick build variants, CPU governors, I/O schedulers, TCP BBR, SELinux mode, and **ZRAM swap size (via the interactive `slider(...)` control)** live while flashing — from **one** `aroma-config` that works in **both** Custom Recovery (`BOOTMODE=0`) and Kernel Flasher Apps (`BOOTMODE=1`)!

---

## Screenshots

<p align="center">
  <em>Captured on Google Pixel 7 Pro • OrangeFox R12.0 • AMOLED Modern (Monochrome White Default) — Click any thumbnail for full QHD+ resolution</em>
</p>

<div align="center">
  <table>
    <tr>
      <td align="center">
        <a href="screenshots/01-ak3-welcome.png">
          <img src="screenshots/thumbs/01-ak3-welcome.png" width="215" alt="AnyKernel3 Welcome Hero Card">
        </a><br>
        <sub><b>1. Welcome Hero Card &amp; Slot</b></sub>
      </td>
      <td align="center">
        <a href="screenshots/02-ak3-variant.png">
          <img src="screenshots/thumbs/02-ak3-variant.png" width="215" alt="Kernel Build Variant Selector">
        </a><br>
        <sub><b>2. Kernel Build Variants</b></sub>
      </td>
      <td align="center">
        <a href="screenshots/03-ak3-tuning.png">
          <img src="screenshots/thumbs/03-ak3-tuning.png" width="215" alt="CPU/IO/Network/Boot Flags">
        </a><br>
        <sub><b>3. Live Tuning &amp; Flags</b></sub>
      </td>
    </tr>
    <tr>
      <td align="center">
        <a href="screenshots/04-ak3-zram-slider.png">
          <img src="screenshots/thumbs/04-ak3-zram-slider.png" width="215" alt="Interactive ZRAM Slider">
        </a><br>
        <sub><b>4. Interactive ZRAM Slider</b></sub>
      </td>
      <td align="center">
        <a href="screenshots/05-ak3-ready.png">
          <img src="screenshots/thumbs/05-ak3-ready.png" width="215" alt="Ready to Flash Summary">
        </a><br>
        <sub><b>5. Live Config Review</b></sub>
      </td>
      <td align="center">
        <a href="screenshots/06-ak3-flash-log.png">
          <img src="screenshots/thumbs/06-ak3-flash-log.png" width="215" alt="Live AnyKernel3 Output & Dry-Run">
        </a><br>
        <sub><b>6. Live Output &amp; Safe Dry-Run</b></sub>
      </td>
    </tr>
  </table>
</div>

---

## Features

- **100% Authentic `osm0sis/AnyKernel3` Backend:** Keeps `osm0sis`'s untouched `update-binary` as `META-INF/com/google/android/update-binary-installer`, preserving full compatibility with `magiskboot`, `ak3-core.sh`, `init_boot`, `vendor_boot`, `vendor_kernel_boot`, `dtbo`, Virtual A/B, and Magisk / KernelSU / APatch ramdisk patching.
- **Built-In Template Dry-Run Safety Guard:** Flashing the bare template ZIP before dropping in a compiled kernel `Image` / `zImage` automatically runs in **safe Dry-Run mode** (leaves `boot` / `init_boot` and `/data/adb/` 100% untouched while printing all captured live selections!). As soon as you drop your `Image` into the root or `variants/<name>/`, real flashing activates automatically.
- **Universal Single Config (`BOOTMODE=0` + `BOOTMODE=1` — Full Touch GUI Everywhere!):**
  - **Custom Recovery (TWRP / OrangeFox / PitchBlack / SHRP / AERA / LOS):** Full 60–120Hz Material 3 Touch GUI (`ANI`) with **AMOLED Modern** theme (Monochrome White default + 8 Live Accent Colors), **17 redesigned icons**, **Top Status Bar**, interactive **`slider(...)`** control, **Full-Screen Landscape Rotation**, and built-in **ANF** (`3-Dot → Filemanager`).
  - **Magisk / KernelSU / APatch & Kernel Flasher Apps (`BOOTMODE=1` — Android 10–17+):** Automatically launches the **exact same 60–120Hz Material 3 Touch GUI + Stereo Speaker Audio** directly over Android via `ANI V26.12-RC4` (`SurfaceControl` + `AudioTrack` + exclusive `EVIOCGRAB` touch capture + Universal Root-App Bridge), with zero-failure automatic fallback to the native **Volume Key Selector** on Android <10 / headless!
  - **Unattended / OTA Mode:** Set `AROMA_SKIP_UI=1` or pass `AROMA_PRESET=/path/to/preset.prop` to flash with zero prompts.
- **Modern Android 10–16+ GKI 2.0 Ready:** `anykernel.sh` automatically detects `init_boot` (GKI 2.0 header v4 `split_boot`/`flash_boot`) vs classic `boot` ramdisk (`dump_boot`/`write_boot`), auto-detects `BLOCK=auto` & `IS_SLOT_DEVICE=auto`, and installs boot-time sysfs tweaks cleanly to `/data/adb/service.d/` and/or `overlay.d/`.
- **Clean Helper Library (`tools/ak3-aroma.sh`):**
  - `ak3_aroma_prop <file.prop> <key> [default]`
  - `ak3_aroma_progress <0.0..1.0> <section_title>`
  - `ak3_aroma_cmdline_add <param>` / `ak3_aroma_cmdline_remove <param>`
  - `ak3_aroma_select_variant <subdir>`
  - `ak3_aroma_install_boot_tweak <name> <shell_body>`

---

## Zero-Bloat CI Magic (`Miustone/aroma-next-action@v1`)

Notice how **clean and tiny** this repository is? There are **zero ~6 MB `ANI` binaries, zero fonts, and zero theme PNGs committed to Git** — `META-INF/com/google/android/` contains only the 4 authentic AnyKernel3 + `aroma-config` files!

```text
  This Tiny Repo (AnyKernel3 + aroma-config)    Miustone/AROMA-Next-Installer (Release)
  ├─ anykernel.sh + tools/ak3-aroma.sh          ├─ arm64-v8a & armeabi-v7a ANI+ANF binaries
  ├─ META-INF/.../aroma-config                  ├─ AMOLED Modern + 7 Classic Themes
  └─ Your kernel Image / variants/              └─ 17 Material 3 Icons + 7 SIL OFL Fonts
                         │                                       │
                         └──────────────────┬────────────────────┘
                                            ▼
                      [ Miustone/aroma-next-action@v1 (template: anykernel3) ]
                                            │
                                            ▼
                  dist/AROMA-Next-AnyKernel3.zip  (Full Touch GUI + VolKey + ANF!)
```

- **Zero Binary Bloat in Git:** 277 upstream `ANI` binaries & UI assets are fetched on the fly during CI (`.github/workflows/release.yml`) or cached locally in `.aroma-cache/` by `build.py`.
- **Automatic `ANI` & `ANF` Upgrades:** Every time `AROMA-Next-Installer` ships a new display fix, Material 3 UI upgrade, or `ANF` tool, your next kernel release automatically gets it with zero manual file copying!
- **Your Overrides Always Win:** `aroma-next-action` lays down the `ANI` base first and overlays your repository on top — preserving your authentic `osm0sis/AnyKernel3` `update-binary-installer`, custom `aroma-config`, and any custom splash/icons you add.

---

## Quick Start for Kernel Developers

1. **Drop your compiled kernel image** (`Image`, `Image.gz`, `Image.lz4`, `Image.gz-dtb`, `dtb`, `dtbo.img`) into the repository root — or place multiple variants in `variants/standard/`, `variants/ksu/`, `variants/performance/`.
2. **Edit `anykernel.sh`:** Set `kernel.string`, `do.devicecheck`, `device.name1..5`, and uncomment `vendor_boot` / `vendor_kernel_boot` / `dtbo` blocks if needed.
3. **Customize `META-INF/com/google/android/aroma-config`:** Tailor the wizard screens, `form(...)` options, and `slider(...)` ranges to your kernel's features.
4. **Push & Release (Automatic CI) — or build locally:**
   - **GitHub Actions (Built-In!):** Push a commit or tag `v*` — `.github/workflows/release.yml` automatically runs [`Miustone/aroma-next-action@v1`](https://github.com/Miustone/aroma-next-action), verifies ZIP integrity, permissions, LF endings & `sh -n`, and publishes the ready-to-flash ZIP + `SHA256SUMS.txt`!
   - **Local Build (auto-fetches & caches `ANI` into `.aroma-cache/`):**
     ```bash
     python build.py -o dist/MyCustomKernel-AROMA.zip
     # Offline build with a local AROMA-Next-Installer.zip:
     python build.py --aroma-zip /path/to/AROMA-Next-Installer.zip -o dist/MyCustomKernel-AROMA.zip
     ```

---

## Credits & Licenses

- **AnyKernel3** — Copyright (C) **[osm0sis](https://github.com/osm0sis/AnyKernel3)** (GPLv3, see `LICENSE`)
- **AROMA-Next-Installer (`ANI`) & Filemanager (`ANF`)** — Based on AROMA Installer (C) 2011–2013 Ahmad Amarullah (`amarullz`) | Modernized 64-bit DRM/KMS & VolKey Engine (C) 2026 **[Miustone](https://github.com/Miustone/AROMA-Next-Installer)** (Apache License 2.0)
