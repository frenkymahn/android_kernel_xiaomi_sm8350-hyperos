init_f = "KernelSU-Next/kernel/core/init.c"
s = open(init_f).read()
if "susfs_init" not in s:
    s = "#include <linux/susfs.h>\n" + s
    s = s.replace("ksu_feature_init();", "ksu_feature_init();\n#ifdef CONFIG_KSU_SUSFS\n\tsusfs_init();\n#endif")
    open(init_f, "w").write(s)

disp_f = "KernelSU-Next/kernel/supercall/dispatch.c"
d = open(disp_f).read()
if "CMD_SUSFS_ADD_SUS_PATH" not in d:
    d = "#ifdef CONFIG_KSU_SUSFS\n#include <linux/susfs.h>\n#endif\n" + d
    hook = """
#ifdef CONFIG_KSU_SUSFS
    if (magic1 == LINUX_REBOOT_MAGIC1 && magic2 == LINUX_REBOOT_MAGIC2 && cmd == 0xdeadbeef) {
        void __user *uptr = arg ? *arg : NULL;
        unsigned long subcmd = 0;
        if (copy_from_user(&subcmd, uptr, sizeof(subcmd)))
            return -EFAULT;
        if (current_uid().val != 0)
            return -EPERM;
        switch (subcmd) {
        case CMD_SUSFS_ADD_SUS_PATH:
            susfs_add_sus_path(arg);
            return 0;
        case CMD_SUSFS_ADD_SUS_PATH_LOOP:
            susfs_add_sus_path_loop(arg);
            return 0;
        case CMD_SUSFS_SET_HIDE_SUS_MNTS_FOR_NON_SU_PROCS:
            susfs_set_hide_sus_mnts_for_non_su_procs(arg);
            return 0;
        case CMD_SUSFS_ADD_SUS_KSTAT:
            susfs_add_sus_kstat(arg);
            return 0;
        case CMD_SUSFS_ADD_SUS_KSTAT_STATICALLY:
            susfs_add_sus_kstat(arg);
            return 0;
        case CMD_SUSFS_UPDATE_SUS_KSTAT:
            susfs_update_sus_kstat(arg);
            return 0;
        case CMD_SUSFS_SET_UNAME:
            susfs_set_uname(arg);
            return 0;
        case CMD_SUSFS_ENABLE_LOG:
            susfs_enable_log(arg);
            return 0;
        case CMD_SUSFS_SET_CMDLINE_OR_BOOTCONFIG:
            susfs_set_cmdline_or_bootconfig(arg);
            return 0;
        case CMD_SUSFS_ADD_OPEN_REDIRECT:
            susfs_add_open_redirect(arg);
            return 0;
        case CMD_SUSFS_ENABLE_AVC_LOG_SPOOFING:
            susfs_set_avc_log_spoofing(arg);
            return 0;
        case CMD_SUSFS_GET_ENABLED_FEATURES:
            susfs_get_enabled_features(arg);
            return 0;
        case CMD_SUSFS_SHOW_VARIANT:
            susfs_show_variant(arg);
            return 0;
        case CMD_SUSFS_SHOW_VERSION:
            susfs_show_version(arg);
            return 0;
        case CMD_SUSFS_ADD_SUS_MAP:
            susfs_add_sus_map(arg);
            return 0;
        default:
            break;
        }
    }
#endif
"""
    target = "int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg)\n{"
    if target in d:
        d = d.replace(target, target + hook)
    open(disp_f, "w").write(d)
