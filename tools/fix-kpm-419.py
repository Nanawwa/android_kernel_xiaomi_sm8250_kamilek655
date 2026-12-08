import io, os, sys

path = sys.argv[1] if len(sys.argv) > 1 else 'drivers/kernelsu/kpm/kpm.c'
if not os.path.exists(path):
    print(f"skip: {path} not found")
    sys.exit(0)

s = io.open(path, encoding='utf-8').read()
if 'kpm_access_ok' in s:
    print("already patched")
    sys.exit(0)

# 1) 先把调用改名（避免与包装函数递归）
s = s.replace('access_ok(', 'kpm_access_ok(')

# 2) 在最后一个 #include 之后插入版本兼容包装
lines = s.split('\n')
idx = 0
for i, l in enumerate(lines):
    if l.strip().startswith('#include'):
        idx = i

wrapper = '''
#if LINUX_VERSION_CODE < KERNEL_VERSION(5, 0, 0)
/* Linux 4.19: access_ok(type, addr, size) */
static inline int kpm_access_ok(const void __user *addr, unsigned long size)
{
	return access_ok(VERIFY_READ, addr, size);
}
#else
static inline int kpm_access_ok(const void __user *addr, unsigned long size)
{
	return access_ok(addr, size);
}
#endif
'''
lines.insert(idx + 1, wrapper)
s2 = '\n'.join(lines)

io.open(path, 'w', encoding='utf-8').write(s2)
print(f"patched {path}")
print("calls:", s2.count('kpm_access_ok('))
