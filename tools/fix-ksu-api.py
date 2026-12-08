import io, os, re, sys

targets = sys.argv[1:] or ['drivers/kernelsu/ksu.c']
for path in targets:
    if not os.path.exists(path):
        print(f"skip: {path}")
        continue
    s = io.open(path, encoding='utf-8').read()
    if 'MODULE_IMPORT_NS' not in s:
        print(f"no MODULE_IMPORT_NS in {path}")
        continue
    orig = s

    # 1) 整块删除 #if ... MODULE_IMPORT_NS ... #endif
    s = re.sub(
        r'#if\s+LINUX_VERSION_CODE\s*>=\s*KERNEL_VERSION\(6,\s*13,\s*0\)\s*\n'
        r'(?:.*?\n)*?'
        r'#endif[^\n]*\n',
        '', s, count=1)

    # 2) 兜底：仍残留就整行删（含可能的孤立 #if/#else）
    if 'MODULE_IMPORT_NS' in s:
        lines = []
        for l in s.split('\n'):
            if 'MODULE_IMPORT_NS' in l:
                continue
            lines.append(l)
        s = '\n'.join(lines)
        s = re.sub(r'\n#else\s*\n\s*\n#endif\s*\n', '\n', s)

    if s != orig:
        io.open(path, 'w', encoding='utf-8').write(s)
        print(f"patched {path}: MODULE_IMPORT_NS removed")
    else:
        print(f"WARN: no change for {path}")

    left = [l for l in s.split('\n') if 'MODULE_IMPORT_NS' in l]
    print(" remaining:", len(left))
