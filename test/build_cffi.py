import re
from cffi import FFI

def build_cffi(module ,cdef, csrc):
    ffibuilder = FFI()
    ffibuilder.cdef(cdef)
    ffibuilder.set_source(module, csrc)
    return ffibuilder


def simpleh2cffi(src: str):
    PRELUDE = """
    typedef unsigned char __u8;
    typedef unsigned short __u16;
    typedef unsigned int __u32;
    typedef unsigned long long __u64;
    """

    out = []
    lines = src.split("\n")
    for line in lines:
        s = line.strip()
        if s.startswith(("#include", "#ifndef", "#ifdef",
                "#endif", "#if", "#else", "#pragma")):
            continue
        if re.match(r"#define\s+\w+\s*$", s):
            continue
        s = re.sub(r"#define\s+(\w+EVFS\w+)\s+_IO[WR]*.*$", r"#define \1 ...", s)
        out.append(s)

    return PRELUDE + "\n".join(out)


libc_builder = build_cffi("shared.libc", """
    int syncfs(int fd);
""","""
    #define _GNU_SOURCE
    #include <unistd.h>
""")


ext4_evfs_builder = build_cffi("shared.evfs.ext4",
    simpleh2cffi(open("/usr/include/linux/evfs/ext4.h").read()),"""
    #include <linux/ioctl.h>
    #include <linux/evfs/ext4.h>
""")

f2fs_evfs_builder = build_cffi("shared.evfs.f2fs",
    simpleh2cffi(open("/usr/include/linux/evfs/f2fs.h").read()), """
    #include <linux/ioctl.h>
    #include <linux/evfs/f2fs.h>
""")


if __name__ == "__main__":
    libc_builder.compile(verbose=True)
    ext4_evfs_builder.compile(verbose=True)
    f2fs_evfs_builder.compile(verbose=True)

