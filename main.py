import os, zlib, struct

W = 96
S = 6  # upscale factor -> 576x576 png

def inside_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0

def inside_triangle(x, y, ax, ay, bx, by, cx, cy):
    def sign(px, py, qx, qy, rx, ry):
        return (px - rx) * (qy - ry) - (qx - rx) * (py - ry)
    d1 = sign(x, y, ax, ay, bx, by)
    d2 = sign(x, y, bx, by, cx, cy)
    d3 = sign(x, y, cx, cy, ax, ay)
    neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (neg and pos)

def render():
    px = []
    for y in range(W):
        row = []
        for x in range(W):
            c = (198, 231, 218)  # soft mint background
            if inside_ellipse(x, y, 20, 18, 9, 9) or inside_ellipse(x, y, 80, 26, 12, 12) or inside_ellipse(x, y, 70, 82, 10, 10):
                c = (214, 240, 228)  # bokeh dots
            # ears
            if inside_triangle(x, y, 26, 40, 38, 12, 48, 34):
                c = (240, 148, 64)
            if inside_triangle(x, y, 70, 40, 58, 12, 48, 34):
                c = (240, 148, 64)
            if inside_triangle(x, y, 31, 36, 38, 20, 45, 33):
                c = (250, 183, 197)
            if inside_triangle(x, y, 65, 36, 58, 20, 51, 33):
                c = (250, 183, 197)
            # head
            if inside_ellipse(x, y, 48, 56, 30, 27):
                c = (244, 156, 72)
            # forehead stripes
            if inside_ellipse(x, y, 48, 56, 30, 27) and y < 38 and abs(x - 48) < 3:
                c = (222, 124, 46)
            if inside_ellipse(x, y, 48, 56, 30, 27) and y < 36 and (abs(x - 38) < 2 or abs(x - 58) < 2):
                c = (222, 124, 46)
            # muzzle
            if inside_ellipse(x, y, 48, 68, 15, 10):
                c = (255, 244, 230)
            # eyes
            for ex in (36, 60):
                if inside_ellipse(x, y, ex, 52, 5, 7):
                    c = (64, 145, 84)
                if inside_ellipse(x, y, ex, 52, 2, 5):
                    c = (30, 30, 30)
                if inside_ellipse(x, y, ex - 1, 49, 1, 2):
                    c = (255, 255, 255)
            # nose and mouth
            if inside_triangle(x, y, 44, 63, 52, 63, 48, 67):
                c = (240, 110, 130)
            if y == 69 and 44 <= x <= 47:
                c = (150, 80, 60)
            if y == 69 and 49 <= x <= 52:
                c = (150, 80, 60)
            # whiskers
            if y in (64, 67) and (x < 26 or x > 70):
                c = (255, 255, 255)
            row.append(c)
        px.append(row)
    return px

def write_png(path, px):
    big = []
    for row in px:
        bigrow = []
        for c in row:
            bigrow.extend([c] * S)
        for _ in range(S):
            big.append(bigrow)
    raw = b""
    for row in big:
        raw += b"\x00" + b"".join(bytes(c) for c in row)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    size = W * S
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"), render())

if __name__ == "__main__":
    main()

# Entry for the make.fun bounty: Cutest Cat Picture Showdown (final)
