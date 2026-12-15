### AnyKernel3 Ramdisk Mod Script
## osm0sis @ xda-developers

properties() { '
kernel.string=NEXTGEN Balanced Kernel (Clean Boot + Harman Kardon Sound + Battery Fixed) for vili
do.devicecheck=1
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanupabort=0
device.name1=Xiaomi 11T Pro
device.name2=milahaina
device.name3=vili
supported.versions=11.0-17.0
supported.patchlevels=
supported.vendorpatchlevels=
'; }

BLOCK=boot;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

. tools/ak3-core.sh && passthrough;

dump_boot;
write_boot;

if [ -f "$AKHOME/dtbo.img" ]; then
  ui_print "Flashing vili dtbo.img for Harman Kardon stereo audio...";
  BLOCK=dtbo;
  IS_SLOT_DEVICE=1;
  reset_ak;
  dd if="$AKHOME/dtbo.img" of="$BLOCK" bs=4096;
fi;
