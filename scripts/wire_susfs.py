import re

# 1. Wire susfs_init() into KernelSU-Next init.c
init_f = "KernelSU-Next/kernel/core/init.c"
s = open(init_f).read()
if "susfs_init" not in s:
    s = "#include <linux/susfs.h>\n" + s
    s = s.replace(
        "ksu_feature_init();",
        "ksu_feature_init();\n#ifdef CONFIG_KSU_SUSFS\n\tsusfs_init();\n#endif",
    )
    open(init_f, "w").write(s)

# 2. Parse exact CMD_SUSFS_* macros & susfs_* function prototypes from kernel headers
def_txt = ""
for h in ["include/linux/susfs_def.h", "include/linux/susfs.h"]:
    try:
        def_txt += open(h).read() + "\n"
    except FileNotFoundError:
        pass

cmds = set(re.findall(r"#define\s+(CMD_SUSFS_[A-Z0-9_]+)", def_txt))
funcs = set(re.findall(r"\b(susfs_[a-z0-9_]+)\s*\(", def_txt))

# Complete Titan-style mapping covering all SUSFS v1.5.2+ -> v1.5.5+ variants
mapping = [
    ("CMD_SUSFS_ADD_SUS_PATH", "susfs_add_sus_path"),
    ("CMD_SUSFS_ADD_SUS_PATH_LOOP", "susfs_add_sus_path_loop"),
    ("CMD_SUSFS_SET_HIDE_SUS_MNTS_FOR_NON_SU_PROCS", "susfs_set_hide_sus_mnts_for_non_su_procs"),
    ("CMD_SUSFS_HIDE_SUS_MNTS_FOR_ALL_PROCS", "susfs_set_hide_sus_mnts_for_all_procs"),
    ("CMD_SUSFS_ADD_SUS_MOUNT", "susfs_add_sus_mount"),
    ("CMD_SUSFS_ADD_SUS_KSTAT", "susfs_add_sus_kstat"),
    ("CMD_SUSFS_ADD_SUS_KSTAT_STATICALLY", "susfs_add_sus_kstat"),
    ("CMD_SUSFS_UPDATE_SUS_KSTAT", "susfs_update_sus_kstat"),
    ("CMD_SUSFS_ADD_TRY_UMOUNT", "susfs_add_try_umount"),
    ("CMD_SUSFS_SET_UNAME", "susfs_set_uname"),
    ("CMD_SUSFS_ENABLE_LOG", "susfs_enable_log"),
    ("CMD_SUSFS_SET_CMDLINE_OR_BOOTCONFIG", "susfs_set_cmdline_or_bootconfig"),
    ("CMD_SUSFS_ADD_OPEN_REDIRECT", "susfs_add_open_redirect"),
    ("CMD_SUSFS_RUN_UMOUNT_FOR_CURRENT_UID", "susfs_run_umount_for_current_uid"),
    ("CMD_SUSFS_ENABLE_AVC_LOG_SPOOFING", "susfs_set_avc_log_spoofing"),
    ("CMD_SUSFS_GET_ENABLED_FEATURES", "susfs_get_enabled_features"),
    ("CMD_SUSFS_SHOW_VARIANT", "susfs_show_variant"),
    ("CMD_SUSFS_SHOW_VERSION", "susfs_show_version"),
    ("CMD_SUSFS_ADD_SUS_MAP", "susfs_add_sus_map"),
]

cases = []
matched_names = []
for cmd, fn in mapping:
    if cmd in cmds and fn in funcs:
        cases.append(f"        case {cmd}:\n            {fn}(arg);\n            return 0;")
        matched_names.append(cmd)

assert len(cases) >= 8, f"Too few SUSFS commands matched ({len(cases)}): {matched_names}"

# 3. Wire supercall handler cleanly into KernelSU-Next supercall.c
sc_f = "KernelSU-Next/kernel/supercall/supercall.c"
d = open(sc_f).read()
if "magic2 == 0xdeadbeef" not in d:
    d = "#ifdef CONFIG_KSU_SUSFS\n#include <linux/susfs.h>\n#endif\n" + d
    hook = (
        "\n#ifdef CONFIG_KSU_SUSFS\n"
        "    if (magic2 == 0xdeadbeef) {\n"
        "        void __user *uptr = arg ? *arg : NULL;\n"
        "        unsigned long subcmd = 0;\n"
        "        if (!uptr || copy_from_user(&subcmd, uptr, sizeof(subcmd)))\n"
        "            return -EFAULT;\n"
        "        if (current_uid().val != 0)\n"
        "            return -EPERM;\n"
        "        switch (subcmd) {\n"
        + "\n".join(cases) + "\n"
        "        default:\n"
        "            break;\n"
        "        }\n"
        "    }\n"
        "#endif\n"
    )
    target = "if (magic2 == CHANGE_MANAGER_UID) {"
    assert target in d, "Target anchor not found in supercall.c!"
    d = d.replace(target, hook + "\n    " + target)
    open(sc_f, "w").write(d)

print(f"SUCCESS: Wired {len(cases)} verified SUSFS commands into supercall.c:")
for m in matched_names:
    print("  ->", m)
