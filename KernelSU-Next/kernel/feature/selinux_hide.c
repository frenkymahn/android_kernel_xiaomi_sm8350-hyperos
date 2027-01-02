#include <linux/init.h>
#include "selinux_hide.h"

void __init ksu_selinux_hide_init(void) {}
void __exit ksu_selinux_hide_exit(void) {}
void ksu_selinux_hide_drop_backup_if_unused(void) {}
void ksu_selinux_hide_handle_second_stage(void) {}
void ksu_selinux_hide_handle_post_fs_data(void) {}
