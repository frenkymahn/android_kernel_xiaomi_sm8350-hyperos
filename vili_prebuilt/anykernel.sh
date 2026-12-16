### AnyKernel3 Ramdisk Mod Script
## osm0sis @ xda-developers

### AnyKernel setup
# global properties
properties() { '
kernel.string=5.4.302-NEXTGEN Kernel (Pure Vili DTB+DTBO | KSU-Next + SUSFS) by FrenkyMahn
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

## vendor_boot - flash pure vili DTB + clear stock modules.load
BLOCK=vendor_boot;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

reset_ak;

split_boot;
unpack_ramdisk;

# Clear stock modules.load & modules.dep (all drivers are built-in to NEXTGEN kernel)
find $AKHOME/ramdisk/lib/modules -name "modules.load" -exec sh -c 'echo -n > {}' \;
find $AKHOME/ramdisk/lib/modules -name "modules.dep" -exec sh -c 'echo -n > {}' \;

repack_ramdisk;
flash_boot;
## end vendor_boot install

## dtbo - flash pure vili-sm8350-overlay.dtbo (Harman Kardon Audio + 120W Charging)
BLOCK=dtbo;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

reset_ak;

flash_dtbo;
## end dtbo install
