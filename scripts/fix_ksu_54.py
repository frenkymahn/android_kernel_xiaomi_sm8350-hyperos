import os, re

ksu_dir = "KernelSU-Next"

for root, _, files in os.walk(ksu_dir):
    for f in files:
        if not f.endswith((".c", ".h")):
            continue
        p = os.path.join(root, f)
        with open(p, "r", encoding="utf-8", errors="ignore") as fp:
            s = fp.read()
        orig = s

        # 1. Pin LINUX_VERSION_CODE checks inside KernelSU-Next to 5.4.255 (keeps UTS_RELEASE 6.15.10-NEXTGEN+)
        s = re.sub(r'\bLINUX_VERSION_CODE\b', 'KERNEL_VERSION(5, 4, 255)', s)

        # 2. 5.4.302 kernel API & header equivalents
        s = s.replace("strncpy_from_user_nofault", "strncpy_from_user")
        s = s.replace("copy_from_user_nofault", "copy_from_user")
        s = s.replace("copy_to_user_nofault", "copy_to_user")
        s = s.replace("dentry_open_nonotify", "dentry_open")
        s = s.replace("asm/text-patching.h", "asm/insn.h")
        s = s.replace("linux/pgtable.h", "asm/pgtable.h")
        s = s.replace("copy_to_kernel_nofault", "probe_kernel_write")
        s = s.replace("copy_from_kernel_nofault", "probe_kernel_read")
        s = re.sub(r'\bTWA_RESUME\b', 'true', s)
        s = re.sub(r'\bSECCOMP_ARCH_NATIVE_NR\b', '__NR_syscalls', s)
        s = re.sub(r'\bclose_fd\b', 'ksys_close', s)

        # 3. Missing 5.4.302 headers for task_struct & anon_inodes
        if ("put_task_struct" in s or "get_task_struct" in s) and "linux/sched/task.h" not in s:
            s = "#include <linux/sched/task.h>\n" + s
        if "anon_inode_getfd" in s and "linux/anon_inodes.h" not in s:
            s = "#include <linux/anon_inodes.h>\n" + s

        # 4. Linux 5.4.302 struct seccomp has no filter_count field
        if f == "app_profile.c":
            s = s.replace("atomic_set(&current->seccomp.filter_count, 0);", "/* 5.4 has no seccomp.filter_count */")

        # 5. Ensure struct selinux_policy is visible in sepolicy.c on 5.4.302
        if f == "sepolicy.c":
            s = s.replace("KERNEL_VERSION(5, 4, 255) >= KERNEL_VERSION(5, 8, 0)", "1")
            s = s.replace("KERNEL_VERSION(5, 4, 255) < KERNEL_VERSION(5, 8, 0)", "0")

        # 6. Fix fsnotify_ops .handle_inode_event -> .handle_event for Linux 5.4.302
        if f == "pkg_observer.c":
            s = "#include <asm/unistd.h>\n" + s
            new_sig = (
                "static int ksu_handle_event(struct fsnotify_group *group,\n"
                "\t\t\t    struct inode *inode, u32 mask, const void *data,\n"
                "\t\t\t    int data_type, const struct qstr *file_name,\n"
                "\t\t\t    u32 cookie, struct fsnotify_iter_info *iter_info)"
            )
            s = re.sub(
                r'static int ksu_handle_inode_event\s*\([^)]*\)',
                new_sig,
                s,
                flags=re.DOTALL
            )
            s = s.replace(".handle_inode_event = ksu_handle_inode_event,", ".handle_event = ksu_handle_event,")

        if f == "seccomp_cache.c":
            s = "#include <asm/unistd.h>\n" + s

        if s != orig:
            with open(p, "w", encoding="utf-8") as fp:
                fp.write(s)
            print(f"[fix_ksu_54] Patched {p}")
