"""Wrap a raw Cortex-M flash image into a minimal ARM ELF32 (one .text section + symtab)."""
import sys, struct
src, dst, base = sys.argv[1], sys.argv[2], int(sys.argv[3], 16)
data = open(src, 'rb').read()
entry = struct.unpack_from('<I', data, 4)[0]
syms = [(b'reset_handler', entry & ~1, 2)]  # name, addr, type FUNC
# extra syms: name=hexaddr pairs from argv
for a in sys.argv[4:]:
    n, v = a.split('=')
    syms.append((n.encode(), int(v, 16) & ~1, 2))

shstr = b'\0.text\0.symtab\0.strtab\0.shstrtab\0'
strtab = b'\0'
symtab = b'\0' * 16
for n, v, t in syms:
    off = len(strtab); strtab += n + b'\0'
    # st_name, st_value, st_size, st_info, st_other, st_shndx ; $t mapping: thumb func => value|1
    symtab += struct.pack('<IIIBBH', off, v | 1, 0, (1 << 4) | t, 0, 1)
# mapping symbol $t at base so disassemblers use thumb
off = len(strtab); strtab += b'$t\0'
symtab += struct.pack('<IIIBBH', off, base, 0, 0, 0, 1)

ehsz, phsz, shsz = 52, 32, 40
text_off = 0x1000
sym_off = text_off + len(data)
str_off = sym_off + len(symtab)
shs_off = str_off + len(strtab)
sh_off = (shs_off + len(shstr) + 3) & ~3
out = bytearray()
out += b'\x7fELF' + bytes([1, 1, 1, 0]) + b'\0' * 8
out += struct.pack('<HHIIIIIHHHHHH', 2, 40, 1, entry, ehsz, sh_off, 0x05000400,
                   ehsz, phsz, 1, shsz, 5, 4)
out += struct.pack('<IIIIIIII', 1, text_off, base, base, len(data), len(data), 5, 0x1000)
out += b'\0' * (text_off - len(out))
out += data + symtab + strtab + shstr
out += b'\0' * (sh_off - len(out))
def sh(name, typ, flags, addr, off, size, link=0, info=0, align=1, entsize=0):
    return struct.pack('<IIIIIIIIII', name, typ, flags, addr, off, size, link, info, align, entsize)
out += sh(0, 0, 0, 0, 0, 0)
out += sh(1, 1, 6, base, text_off, len(data), align=4)
out += sh(7, 2, 0, 0, sym_off, len(symtab), link=3, info=1, align=4, entsize=16)
out += sh(15, 3, 0, 0, str_off, len(strtab))
out += sh(23, 3, 0, 0, shs_off, len(shstr))
open(dst, 'wb').write(out)
print('ok entry', hex(entry))
