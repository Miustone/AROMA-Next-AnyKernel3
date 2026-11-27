### AnyKernel3 Ramdisk & Kernel Mod Script (AROMA-Next Edition)
## Base by osm0sis @ xda-developers | AROMA-Next Integration by Miustone
## Compatible with modern Android 10–16+ (GKI 2.0 & Non-GKI, Virtual A/B)

### AnyKernel setup
# global properties
properties() { '
kernel.string=MyCustomKernel (AROMA-Next + AnyKernel3)
do.devicecheck=0
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanuponabort=0
device.name1=
device.name2=
device.name3=
device.name4=
device.name5=
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; } # end properties


### AnyKernel install
## boot files attributes
boot_attributes() {
set_perm_recursive 0 0 755 644 $RAMDISK/*;
set_perm_recursive 0 0 750 750 $RAMDISK/init* $RAMDISK/sbin;
} # end attributes

# Universal modern Android 10-16+ auto-detection:
#   BLOCK=auto           -> auto-locates boot partition across QCOM/Tensor/Exynos/MTK
#   IS_SLOT_DEVICE=auto  -> auto-detects A/B & Virtual A/B active slot (_a / _b) or A-only
BLOCK=auto;
IS_SLOT_DEVICE=auto;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

# Import osm0sis's core AnyKernel3 library + AROMA-Next live config bridge
. tools/ak3-core.sh;
. tools/ak3-aroma.sh;

### Read live user selections from AROMA-Next (works in BOTH Recovery GUI & App VolKey!)
VARIANT="$(ak3_aroma_prop variant.prop selected.0 1)"
CPU_GOV="$(ak3_aroma_prop kernel_tuning.prop cpu_gov default)"
IO_SCHED="$(ak3_aroma_prop kernel_tuning.prop io_sched default)"
TCP_BBR="$(ak3_aroma_prop kernel_tuning.prop tcp_bbr 0)"
PERMISSIVE="$(ak3_aroma_prop kernel_tuning.prop permissive 0)"
ZRAM_EN="$(ak3_aroma_prop kernel_tuning.prop zram_en 0)"
ZRAM_MB="$(ak3_aroma_prop zram.prop zram_mb 4096)"

ak3_aroma_progress 0.15 "Preparing kernel variant..."
case "$VARIANT" in
  2) ak3_aroma_select_variant "ksu" ;;
  3) ak3_aroma_select_variant "performance" ;;
  *) ak3_aroma_select_variant "standard" ;;
esac

### Template Dry-Run Safety Guard:
# When flashing the bare template ZIP before a kernel developer drops in an Image / zImage,
# NEVER touch boot/init_boot or /data/adb/ — display a live dry-run summary instead!
HAS_KERNEL_PAYLOAD=0
for kp in "$AKHOME/Image" "$AKHOME/Image.gz" "$AKHOME/Image.lz4" \
          "$AKHOME/Image.gz-dtb" "$AKHOME/Image.lz4-dtb" "$AKHOME/zImage" "$AKHOME/zImage-dtb"; do
  [ -f "$kp" ] && HAS_KERNEL_PAYLOAD=1 && break
done

if [ "$HAS_KERNEL_PAYLOAD" = "0" ]; then
  ak3_aroma_progress 0.40 "Template Dry-Run Mode (no kernel Image in ZIP)..."
  ui_print " "
  ui_print "=============================================="
  ui_print " AROMA-Next-AnyKernel3 — TEMPLATE DRY-RUN"
  ui_print "=============================================="
  ui_print " No kernel Image found in ZIP / variants/."
  ui_print " Your boot partition and /data/adb/ were NOT"
  ui_print " modified! Drop your Image into the ZIP root"
  ui_print " or variants/<name>/ to enable real flashing."
  ui_print " "
  ui_print " Live selections captured from AROMA-Next:"
  ui_print "  • Variant:    $VARIANT"
  ui_print "  • CPU Gov:    $CPU_GOV"
  ui_print "  • I/O Sched:  $IO_SCHED"
  ui_print "  • TCP BBR:    $TCP_BBR"
  ui_print "  • Permissive: $PERMISSIVE"
  ui_print "  • ZRAM:       enabled=$ZRAM_EN (${ZRAM_MB} MB)"
  ui_print "=============================================="
  sleep 1
  ak3_aroma_progress 1.00 "Dry-Run complete (boot untouched)!"
  exit 0
fi

### Detect GKI 2.0 (Android 13+ with separate init_boot ramdisk) vs Classic boot ramdisk
# On GKI 2.0 devices where init_boot exists, boot.img has no ramdisk (hdr v4) -> use split_boot / flash_boot!
# On Android 10–12 / Non-GKI devices where boot.img holds ramdisk -> use dump_boot / write_boot!
HAS_INIT_BOOT=0
for cand in /dev/block/by-name/init_boot${SLOT} /dev/block/bootdevice/by-name/init_boot${SLOT}; do
  [ -e "$cand" ] && HAS_INIT_BOOT=1 && break
done

ak3_aroma_progress 0.35 "Dumping current boot image..."
if [ "$HAS_INIT_BOOT" = "1" ]; then
  ui_print "- GKI 2.0 (init_boot) device detected — using split_boot / flash_boot for boot"
  split_boot;
else
  dump_boot;
fi

### Apply live cmdline patches selected in AROMA-Next
ak3_aroma_progress 0.55 "Applying live AROMA-Next kernel parameters..."
if [ "$PERMISSIVE" = "1" ]; then
  ak3_aroma_cmdline_add "androidboot.selinux=permissive"
fi

### Build boot-completed sysfs tuning script from user's live selections
TWEAK_BODY=""
if [ "$CPU_GOV" != "default" ]; then
  TWEAK_BODY="${TWEAK_BODY}
for g in /sys/devices/system/cpu/cpufreq/policy*/scaling_governor; do
  [ -w \"\$g\" ] && echo '${CPU_GOV}' > \"\$g\" 2>/dev/null
done"
fi

if [ "$IO_SCHED" != "default" ]; then
  TWEAK_BODY="${TWEAK_BODY}
for q in /sys/block/sd*/queue/scheduler /sys/block/mmcblk*/queue/scheduler; do
  [ -w \"\$q\" ] && echo '${IO_SCHED}' > \"\$q\" 2>/dev/null
done"
fi

if [ "$TCP_BBR" = "1" ]; then
  TWEAK_BODY="${TWEAK_BODY}
[ -w /proc/sys/net/ipv4/tcp_congestion_control ] && echo 'bbr' > /proc/sys/net/ipv4/tcp_congestion_control 2>/dev/null"
fi

if [ "$ZRAM_EN" = "1" ] && [ -n "$ZRAM_MB" ]; then
  ZRAM_BYTES=$((ZRAM_MB * 1048576))
  TWEAK_BODY="${TWEAK_BODY}
if [ -b /dev/block/zram0 ] && [ -w /sys/block/zram0/disksize ]; then
  swapoff /dev/block/zram0 2>/dev/null
  echo 1 > /sys/block/zram0/reset 2>/dev/null
  echo ${ZRAM_BYTES} > /sys/block/zram0/disksize 2>/dev/null
  mkswap /dev/block/zram0 >/dev/null 2>&1
  swapon /dev/block/zram0 2>/dev/null
fi"
fi

if [ -n "$TWEAK_BODY" ]; then
  ak3_aroma_install_boot_tweak "99-ak3-aroma-tuning" "$TWEAK_BODY"
fi

### Flash boot image (preserving Magisk / KernelSU / APatch)
ak3_aroma_progress 0.80 "Flashing kernel image..."
if [ "$HAS_INIT_BOOT" = "1" ]; then
  flash_boot;
else
  write_boot;
fi

### Optional GKI 2.0 vendor_boot / vendor_kernel_boot / dtbo flashing:
# Uncomment the blocks below if your custom kernel ships vendor_boot / vendor_kernel_boot / dtbo payloads!
#
# if [ -f "$AKHOME/dtb" ] || [ -d "$AKHOME/vendor_ramdisk" ]; then
#   BLOCK=vendor_boot;
#   IS_SLOT_DEVICE=auto;
#   RAMDISK_COMPRESSION=auto;
#   PATCH_VBMETA_FLAG=auto;
#   reset_ak;
#   split_boot;
#   flash_boot;
# fi

ak3_aroma_progress 1.00 "Kernel installation complete!"
