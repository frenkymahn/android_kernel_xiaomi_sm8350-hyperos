### AnyKernel3 Ramdisk Mod Script
## osm0sis @ xda-developers

### AnyKernel setup
# global properties
properties() { '
kernel.string=5.4.302-NEXTGEN Kernel (Vili DTB + DTBO + Modules) | KSU-Next + SUSFS by FrenkyMahn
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

## vendor_boot - flash concatenated lahaina DTB + empty modules.load
BLOCK=vendor_boot;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

reset_ak;

split_boot;
unpack_ramdisk;

# Clear stock modules.load & modules.dep
find $AKHOME/ramdisk/lib/modules -name "modules.load" -exec sh -c 'echo -n > {}' \;
find $AKHOME/ramdisk/lib/modules -name "modules.dep" -exec sh -c 'echo -n > {}' \;

repack_ramdisk;
flash_boot;
## end vendor_boot install

# Install compiled .ko modules into KernelSU/Magisk systemless overlay (/vendor/lib/modules)
if [ -d "$AKHOME/vendor_modules" ] && [ "$(ls -A $AKHOME/vendor_modules/*.ko 2>/dev/null)" ]; then
  ui_print "Installing NEXTGEN kernel modules (Audio, 120W Charging, BT/WiFi)...";
  MOD_DIR="/data/adb/modules/nextgen_vili_modules/system/vendor/lib/modules";
  mkdir -p "$MOD_DIR";
  cp -f "$AKHOME/vendor_modules/"*.ko "$MOD_DIR/";
  chmod 0644 "$MOD_DIR/"*.ko;
  cat << 'MODPROP' > "/data/adb/modules/nextgen_vili_modules/module.prop"
id=nextgen_vili_modules
name=NEXTGEN Vili Kernel Modules
version=v1.0
versionCode=1
author=FrenkyMahn
description=Systemless vendor_dlkm modules (cs35l41, 120W charger, BT/WiFi) for NEXTGEN kernel
MODPROP
fi;
