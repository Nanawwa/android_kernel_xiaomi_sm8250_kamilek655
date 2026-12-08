import io, re, sys

path = sys.argv[1] if len(sys.argv) > 1 else 'KernelSU/kernel/supercall/dispatch.c'
s = io.open(path, encoding='utf-8').read()
orig = s

# 1) SUS_PATH 块里的 UID_FILTER case（树内 SUSFS 2.1.0 没有该常量）
blk1 = """    case CMD_SUSFS_SET_SUS_PATH_UID_FILTER: {
        susfs_set_sus_path_uid_filter(arg);
        return 0;
    }
"""
if blk1 in s:
    s = s.replace(blk1, "")
    print("removed CMD_SUSFS_SET_SUS_PATH_UID_FILTER case")

# 2) PRIORITY_UID_FILTER 整块（含 ifdef/endif）
pat = re.compile(r'#ifdef CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER\s*\n.*?#endif[^\n]*CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER[^\n]*\n', re.S)
s, n = pat.subn('', s)
print(f"removed PRIORITY_UID_FILTER block: {n}")

if s == orig:
    print("WARN: nothing changed (already patched?)")
else:
    io.open(path, 'w', encoding='utf-8').write(s)
    print("dispatch.c patched OK")

# 校验残留
left = [l for l in s.split('\n') if 'UID_FILTER' in l]
print("remaining UID_FILTER refs:", len(left))
for l in left[:5]:
    print("   ", l.strip())
