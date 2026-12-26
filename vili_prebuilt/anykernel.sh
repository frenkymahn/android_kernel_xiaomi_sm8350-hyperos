### AnyKernel3 Ramdisk Mod Script
## osm0sis @ xda-developers

### AnyKernel setup
# global properties
properties() { '
kernel.string=5.4.302-NEXTGEN Kernel by FrenkyMahn
do.devicecheck=1
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanuponabort=0
device.name1=Xiaomi 11T Pro
device.name2=milahaina
device.name3=vili
device.name4=vili_in
supported.versions=11.0-17.0
supported.patchlevels=
supported.vendorpatchlevels=
'; } # end properties

### AnyKernel install
## boot shell variables
BLOCK=boot;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

# import functions/variables and setup patching - see for reference (DO NOT REMOVE)
. tools/ak3-core.sh && passthrough;

# FUSE Passthrough
if [ ! "$(getprop persist.sys.fuse.passthrough.enable)" ]; then
  mount -o rw,remount /system 2>/dev/null
  patch_prop /system/build.prop "persist.sys.fuse.passthrough.enable" "true"
fi

# boot install - MIUI/HyperOS: replace kernel in boot partition
dump_boot;
write_boot;
## end boot install

## dtbo install - flash our compiled vili-sm8350-overlay dtbo.img (matching phandles with our DTB)
BLOCK=dtbo;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

reset_ak;
flash_generic dtbo;
## end dtbo install

## vendor_boot - flash our DTB + empty modules.load
BLOCK=vendor_boot;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

reset_ak;

split_boot;
unpack_ramdisk;

# Empty modules.load & modules.dep
find $AKHOME/ramdisk/lib/modules -name "modules.load" -exec sh -c 'echo -n > {}' \;
find $AKHOME/ramdisk/lib/modules -name "modules.dep" -exec sh -c 'echo -n > {}' \;

repack_ramdisk;
flash_boot;
## end vendor_boot install
