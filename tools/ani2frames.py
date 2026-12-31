"""Convert Windows .ani cursors to vertical sprite-strip PNGs for Mousecape (macOS).

Usage: python tools/ani2frames.py [cursors_dir] [out_dir]
No third-party dependencies. Handles 8/24/32-bpp BMP frames and PNG frames.
Prints frame count, frame duration and hotspot (in pixels) for each cursor.
"""

import glob
import os
import struct
import sys
import zlib


def parse_ani(data):
    end = struct.unpack("<I", data[4:8])[0] + 8
    off = 12
    anih = None
    icons = []
    seq = None
    while off < end - 8:
        cid = data[off : off + 4]
        size = struct.unpack("<I", data[off + 4 : off + 8])[0]
        if cid == b"anih":
            anih = struct.unpack("<9I", data[off + 8 : off + 8 + 36])
        elif cid == b"LIST" and data[off + 8 : off + 12] == b"fram":
            o, e = off + 12, off + 8 + size
            while o < e - 8:
                c2 = data[o : o + 4]
                s2 = struct.unpack("<I", data[o + 4 : o + 8])[0]
                if c2 == b"icon":
                    icons.append(data[o + 8 : o + 8 + s2])
                elif c2 == b"seq ":
                    seq = struct.unpack("<%dI" % (s2 // 4), data[o + 8 : o + 8 + s2])
                o += 8 + s2 + (s2 & 1)
        off += 8 + size + (size & 1)
    if seq:
        icons = [icons[i] for i in seq]
    return anih, icons


def decode_bmp_frame(payload, w, h):
    hdr = struct.unpack("<IiiHHIIiiII", payload[:40])
    bpp = hdr[4]
    clr_used = hdr[9]
    xor_h = h  # biHeight covers XOR + AND mask
    off = 40
    palette = []
    if bpp <= 8:
        count = clr_used or (1 << bpp)
        palette = [payload[off + 4 * i : off + 4 * i + 4] for i in range(count)]
        off += 4 * count
    stride = ((w * bpp + 31) // 32) * 4
    xor = payload[off : off + stride * xor_h]
    off += stride * xor_h
    mask_stride = ((w + 31) // 32) * 4
    and_mask = payload[off : off + mask_stride * xor_h]

    rows = []
    for y in range(xor_h):
        src = (xor_h - 1 - y) * stride  # bottom-up
        row = bytearray()
        for x in range(w):
            if bpp == 8:
                b, g, r, _ = palette[xor[src + x]]
                a = 255
            elif bpp == 24:
                b, g, r = xor[src + 3 * x : src + 3 * x + 3]
                a = 255
            else:  # 32
                b, g, r, a = xor[src + 4 * x : src + 4 * x + 4]
            mrow = (xor_h - 1 - y) * mask_stride
            if and_mask[mrow + x // 8] & (0x80 >> (x % 8)):
                a = 0
            row += bytes((r, g, b, a))
        rows.append(bytes(row))
    if bpp == 32 and all(row[x * 4 + 3] == 0 for row in rows for x in range(w)):
        # alpha channel unused: fall back to AND mask only
        rows = [
            bytes(
                row[x * 4 : x * 4 + 3]
                + bytes((0 if and_mask[(xor_h - 1 - y) * mask_stride + x // 8] & (0x80 >> (x % 8)) else 255,))
                for x in range(w)
            )
            for y, row in enumerate(rows)
        ]
    return rows


def decode_png_frame(payload):
    pos = 8
    width = height = None
    idat = b""
    while pos < len(payload):
        size = struct.unpack(">I", payload[pos : pos + 4])[0]
        ctype = payload[pos + 4 : pos + 8]
        chunk = payload[pos + 8 : pos + 8 + size]
        if ctype == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
            if depth != 8 or color != 6 or interlace:
                raise ValueError("only 8-bit RGBA non-interlaced PNG frames supported")
        elif ctype == b"IDAT":
            idat += chunk
        pos += 12 + size
    raw = zlib.decompress(idat)
    stride = width * 4
    rows = []
    prev = bytearray(stride)
    p = 0
    for _ in range(height):
        f = raw[p]
        p += 1
        line = bytearray(raw[p : p + stride])
        p += stride
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        rows.append(bytes(line))
        prev = line
    return width, height, rows


def decode_icon(container):
    count = struct.unpack("<H", container[4:6])[0]
    best = None
    for i in range(count):
        e = container[6 + 16 * i : 22 + 16 * i]
        w, h = e[0] or 256, e[1] or 256
        hx, hy, size, off = struct.unpack("<HHII", e[4:16])
        if best is None or w * h > best[0] * best[1]:
            best = (w, h, hx, hy, container[off : off + size])
    w, h, hx, hy, payload = best
    if payload[:8] == b"\x89PNG\r\n\x1a\n":
        w, h, rows = decode_png_frame(payload)
    else:
        rows = decode_bmp_frame(payload, w, h)
    return w, h, hx, hy, rows


def write_png(path, width, rows):
    def chunk(ctype, data):
        return (
            struct.pack(">I", len(data))
            + ctype
            + data
            + struct.pack(">I", zlib.crc32(ctype + data))
        )

    raw = b"".join(b"\x00" + row for row in rows)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, len(rows), 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cursors_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "cursors")
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "mac", "frames")
    os.makedirs(out_dir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(cursors_dir, "*.ani"))):
        name = os.path.splitext(os.path.basename(path))[0]
        with open(path, "rb") as f:
            anih, icons = parse_ani(f.read())
        frames = [decode_icon(ic) for ic in icons[: anih[1]]]
        w, h, hx, hy, _ = frames[0]
        rows = [row for _, _, _, _, fr in frames for row in fr]
        out = os.path.join(out_dir, name + ".png")
        write_png(out, w, rows)
        duration = anih[7] / 60.0
        print(f"{name}: {len(frames)} frames, {duration:g}s/frame, hotspot ({hx},{hy}), strip {w}x{h * len(frames)}")


if __name__ == "__main__":
    main()