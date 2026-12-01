"""Convert the portrait and light rig to multicolor bitmap, glyph and pose data."""

import itertools
import json
from collections import Counter
from pathlib import Path

import numpy as np
from palette import PAL, show_idx
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates

PROJECT = Path(__file__).resolve().parents[1]
R = PROJECT / "build" / "art"
R.mkdir(parents=True, exist_ok=True)

W, H = 160, 200
Y, X = np.mgrid[:H, :W]
pat = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
bayer = (pat[Y % 4, X % 4] + 0.5) / 16
BAND = (12, 42, 137, 137)
raw = Image.open(PROJECT / "art/band.png").convert("RGB")
source = np.array(
    raw.resize((BAND[2], BAND[3]), Image.Resampling.LANCZOS).filter(
        ImageFilter.UnsharpMask(1.1, 125, 2)
    )
)
skin_dark = source.max(axis=2) < 30
source[skin_dark] = 0


def base_image(pose=-1):
    """Compose the stage, with optional local shifts for one performer."""
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)

    def line(points, c, width=1):
        d.line(points, fill=tuple(PAL[c]), width=width)

    def rect(box, c):
        d.rectangle(box, fill=tuple(PAL[c]))

    # Stage wings, flown PA cabinets, carpet and upstage wood risers.
    for s in (0, 1):

        def mirror(x, side=s):
            return x if not side else W - 1 - x

        for i in range(4):
            x0, x1 = sorted((mirror(0), mirror(9 - i // 2)))
            rect((x0, 65 + 9 * i, x1, 72 + 9 * i), 11)
            rect((x0 + 1, 66 + 9 * i, x1 - 1, 70 + 9 * i), 0)
            for k in range(3):
                if x0 + 2 * k + 1 <= x1:
                    d.point((x0 + 2 * k + 1, 70 + 9 * i), fill=tuple(PAL[12]))
        for x in (2, 8):
            line([(mirror(x), 51), (mirror(x), 65)], 11)
    for y in range(162, 182):
        for x in range(W):
            if (x * 11 + y * 17) % 19 < 3:
                d.point((x, y), fill=tuple(PAL[9 if y % 4 else 11]))
    xx, yy, w, h = BAND
    rgb = source
    if pose >= 0:
        sy, sx = np.mgrid[:h, :w].astype(float)
        # Organic movement localized to heads, picking hands, keys and cymbals.
        spots = [
            [(0.12, 0.25, 8, 10, 0, -1.6), (0.15, 0.46, 10, 5, 1.3, 1.6)],
            [
                (0.32, 0.18, 8, 10, 1.5, 1),
                (0.33, 0.45, 8, 6, -1.7, 2),
                (0.43, 0.34, 5, 7, 1.4, -1.2),
            ],
            [
                (0.61, 0.19, 8, 9, -1.4, 1.4),
                (0.57, 0.43, 6, 6, 1.4, 1.8),
                (0.70, 0.34, 6, 6, -2, 0.8),
            ],
            [
                (0.88, 0.29, 8, 9, 0, -1.7),
                (0.80, 0.34, 7, 11, 1.5, -3.1),
                (0.93, 0.48, 5, 7, -1.4, -2.3),
            ],
        ][pose]
        dx = np.zeros_like(sx)
        dy = np.zeros_like(sy)
        for px, py, wx, wy, ux, uy in spots:
            z = np.exp(-(((sx - px * w) / wx) ** 2) - ((sy - py * h) / wy) ** 2)
            dx += z * ux
            dy += z * uy
        rgb = np.stack(
            [
                map_coordinates(
                    source[:, :, k], [sy - dy, sx - dx], order=1, mode="nearest"
                )
                for k in range(3)
            ],
            axis=2,
        ).astype("uint8")
    a = np.array(im)
    area = a[yy : yy + h, xx : xx + w]
    mask = rgb.max(axis=2) > 21
    area[mask] = rgb[mask]
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    # The front row is a little darker than the deck, with occasional rim-lit hands.
    rng = np.random.default_rng(444)
    for x in range(-3, W, 4):
        y = int(rng.integers(178, 185))
        rad = int(rng.integers(2, 4))
        d.ellipse((x - rad, y - rad, x + rad, y + 3), fill=(0, 0, 0))
        if x % 3 == 1:
            d.point((x - 1, y - rad), fill=tuple(PAL[11]))
    for x, y in [(7, 173), (30, 178), (115, 172), (151, 174)]:
        line([(x - 1, 182), (x, y + 4), (x - 1, y), (x, y + 2), (x + 2, y - 1)], 0, 2)
    rect((0, 182, 159, 199), 0)
    for i, c in enumerate([6, 14, 3]):
        line([(0, 182 + i), (W - 1, 182 + i)], c)
    # A small hand-drawn chrome italic PHISH wordmark plus the title, all in bitmap memory.
    font = {
        "A": ["010", "101", "111", "101", "101"],
        "C": ["111", "100", "100", "100", "111"],
        "D": ["110", "101", "101", "101", "110"],
        "E": ["111", "100", "110", "100", "111"],
        "F": ["111", "100", "110", "100", "100"],
        "H": ["101", "101", "111", "101", "101"],
        "I": ["111", "010", "010", "010", "111"],
        "L": ["100", "100", "100", "100", "111"],
        "N": ["1001", "1101", "1011", "1001", "1001"],
        "O": ["111", "101", "101", "101", "111"],
        "P": ["110", "101", "110", "100", "100"],
        "S": ["111", "100", "111", "001", "111"],
        "T": ["111", "010", "010", "010", "010"],
        "W": ["10001", "10001", "10101", "11011", "10001"],
        "9": ["111", "101", "111", "001", "111"],
        "5": ["111", "100", "111", "001", "111"],
        "'": ["1", "1", "0", "0", "0"],
        " ": ["0"] * 5,
    }

    def letters(msg, x, y, cols, italic=False, wide=1, tall=1):
        for ch in msg:
            mat = font[ch]
            for iy, row in enumerate(mat):
                for ix, on in enumerate(row):
                    if on == "1":
                        dx = x + ix * wide + (int((4 - iy) / 2) if italic else 0)
                        rect(
                            (dx, y + iy * tall, dx + wide - 1, y + (iy + 1) * tall - 1),
                            cols[iy],
                        )
            x += (len(mat[0]) + 1) * wide

    letters("PHISH", 3, 187, [3, 1, 15, 14, 4], True, 2, 2)
    letters("DOWN WITH DISEASE", 52, 190, [15, 1, 1, 15, 15])
    letters("FALL '95", 128, 190, [14, 3, 3, 14, 14])
    return np.array(im)


# Rebuild a chevron of fixed overhead PAR banks, with complementary low side fans.
lamps = []
for side in [0, 1]:
    for i in range(6):
        u = 12 + 8 * i
        y = 23 - 3 * i
        lamps.append((159 - u if side else u, y, (-1 if side else 1), i, 0))
    for i in range(4):
        u = 1 + 3 * i
        y = 44 + i * 5
        lamps.append((159 - u if side else u, y, (-1 if side else 1), i, 1))
    for i in range(3):
        u = 52 + i * 9
        y = 22 + i * 5
        lamps.append((159 - u if side else u, y, (-1 if side else 1), i, 2))


def lights(pos):
    """Rasterize one fan angle into background, two beams and their highlight."""
    a = np.zeros((H, W))
    b = a.copy()
    hardware = np.zeros((H, W), np.uint8)
    pic = Image.fromarray(hardware)
    g = ImageDraw.Draw(pic)
    # Truss chords and cross-bracing in the dark ceiling.
    for inv in (False, True):

        def xval(x, mirrored=inv):
            return 159 - x if mirrored else x

        for lo, hi, yt, slope in [(8, 58, 21, -0.36), (49, 77, 19, 0.56)]:
            for yoff in (0, 3):
                g.line(
                    [
                        (xval(lo), yt + yoff),
                        (xval(hi), int(yt + (hi - lo) * slope) + yoff),
                    ],
                    fill=2,
                )
            for u in range(lo, hi - 4, 5):
                v = yt + (u - lo) * slope
                g.line(
                    [(xval(u), int(v)), (xval(u + 4), int(v + 3 + 4 * slope))], fill=2
                )
    for x, y, sign, i, bank in lamps:
        z = Y - y
        if bank == 0:
            slope = 0.21 + 0.068 * i + pos * (0.19 if i % 2 == 0 else 0.095)
            width = 0.035 + 0.006 * (i % 3)
            length = 116
        elif bank == 1:
            slope = 0.74 - 0.105 * i - pos * 0.18
            width = 0.055
            length = 95
        else:
            slope = -0.29 + 0.13 * i + pos * 0.17
            width = 0.040
            length = 102
        center = x + sign * z * slope
        dist = np.abs(X - center)
        w = np.maximum(0.6, 0.6 + np.maximum(z, 0) * width)
        power = (
            np.exp(-0.67 * (dist / w) ** 2)
            * (1 - 0.63 * np.clip(z / length, 0, 1))
            * (z >= 2)
            * (z < length)
        )
        target = a if (bank == 0 or (bank == 2 and i % 2)) else b
        if bank == 0 and i % 2:
            power *= 0.71
        target[:] = np.maximum(target, power)
        g.line([(x - sign, y - 2), (x, y)], fill=2)
        g.line([(x - 1, y), (x + 1, y)], fill=3)
    pick = np.where(a * 1.02 > b, 1, 2)
    strength = np.maximum(a, b)
    q = np.where(strength > (0.10 + 0.64 * bayer), pick, 0)
    q[(np.minimum(a, b) > 0.48) & (bayer < 0.33)] = 3
    q[(strength > 0.76) & (bayer < 0.21)] = 3
    rig = np.asarray(pic)
    q[rig > 0] = rig[rig > 0]
    return q.astype(np.uint8)


# Base artwork under the live light rig. Preserve the band in partly occupied cells.
base = base_image()
lightframes = np.array([lights(p) for p in np.linspace(-1, 1, 16)])
fallback = PAL[np.array([0, 6, 4, 14])][lightframes[8]]


def combo(art):
    mask = (art.max(2) > 18) | (Y >= 178)
    return np.where(mask[:, :, None], art, fallback)


combined = combo(base)


def lab(rgb):
    v = rgb.astype(float) / 255
    v = np.where(v > 0.04045, ((v + 0.055) / 1.055) ** 2.4, v / 12.92)
    z = v @ np.array(
        [
            [0.412456, 0.212673, 0.019334],
            [0.357576, 0.715152, 0.119192],
            [0.180438, 0.072175, 0.950304],
        ]
    )
    z /= np.array([0.95047, 1, 1.08883])
    z = np.where(z > 0.008856, np.cbrt(z), 7.787 * z + 0.137931)
    return np.stack(
        [
            116 * z[..., 1] - 16,
            500 * (z[..., 0] - z[..., 1]),
            200 * (z[..., 1] - z[..., 2]),
        ],
        -1,
    )


labpal = lab(PAL)


def distances(rgb):
    delta = lab(rgb)[:, :, None, :] - labpal
    return np.sum(delta**2 * np.array([1.4, 0.68, 0.68]), axis=3)


d = distances(combined)
cmb = np.array([(0, *p) for p in itertools.combinations(range(1, 16), 3)])
bitmap = np.zeros((1000, 8), np.uint8)
colors = np.zeros((1000, 4), np.uint8)
live = []
shades = []
artcells = []


def encode(q):
    # Four double-width pixels fit in one bitmap byte, most significant first.
    return (q[:, 0] << 6) | (q[:, 1] << 4) | (q[:, 2] << 2) | q[:, 3]


def qt(dist, cols):
    return np.argmin(dist[:, :, cols], axis=2).astype("u1")


for k in range(1000):
    row, col = divmod(k, 40)
    y, x = 8 * row, 4 * col
    block = base[y : y + 8, x : x + 4]
    can_light = row <= 19 and np.max(block) <= 21
    if can_light:
        if np.any(lightframes[:, y : y + 8, x : x + 4]):
            live.append(k)
            # Each bank has its own gel and level, as do the more distant rigging and side light.
            shades.append(
                (0 if col < 10 or col >= 30 else 1 if col < 17 or col >= 23 else 2)
                + (3 if row > 10 else 0)
            )
        colors[k] = [0, 5, 6, 3]
        bitmap[k] = encode(lightframes[0, y : y + 8, x : x + 4])
        continue
    dd = d[y : y + 8, x : x + 4]
    # Select the local three pigments that retain facial and instrument detail.
    vals = dd.reshape(32, 16)
    err = vals[:, cmb].min(2).sum(0)
    cols = cmb[err.argmin()]
    colors[k] = cols
    bitmap[k] = encode(qt(dd, cols))
    artcells.append(k)
# Animate poses by generating the sparse XOR against the same cell pigments. The C64 applies these masks in small batches.
for pose in range(4):
    dp = distances(combo(base_image(pose)))
    rec = []
    for k in artcells:
        row, col = divmod(k, 40)
        y, x = 8 * row, 4 * col
        coded = encode(qt(dp[y : y + 8, x : x + 4], colors[k]))
        for j, (u, v) in enumerate(zip(bitmap[k], coded)):
            if u != v:
                rec.append((0xE000 + k * 8 + j, int(u ^ v)))
    (R / f"pose{pose}.bin").write_bytes(
        b"".join(bytes([a & 255, a >> 8, v]) for a, v in rec)
    )
    print("pose", pose, len(rec))


def form_tiles(frame):
    return [
        bytes(
            encode(
                frame[
                    (k // 40) * 8 : (k // 40) * 8 + 8, (k % 40) * 4 : (k % 40) * 4 + 4
                ]
            )
        )
        for k in live
    ]


alltiles = [form_tiles(f) for f in lightframes]
cnt = Counter(t for f in alltiles for t in f)
# A 256-glyph dictionary minimizes supply data. Nearest-raster assignment preserves cone texture.
top = [a for a, b in cnt.most_common(256)]
candidates = np.array([list(v) for v in top], np.uint8)
pc = np.array([int(i).bit_count() for i in range(256)])
cache = {t: i for i, t in enumerate(top)}
for t in cnt:
    if t in cache:
        continue
    v = np.frombuffer(t, "u1") ^ candidates
    cache[t] = int(np.argmin(pc[(v | (v >> 1)) & 85].sum(1)))
maps = bytes(cache[t] for fr in alltiles for t in fr)
(R / "lightmaps.bin").write_bytes(maps)
(R / "glyphs.bin").write_bytes(candidates.T.copy().tobytes())
(R / "bitmap.bin").write_bytes(bitmap.tobytes())
(R / "screen.bin").write_bytes(((colors[:, 1] << 4) | colors[:, 2]).tobytes())
(R / "colram.bin").write_bytes(colors[:, 3].tobytes())
(R / "live.json").write_text(json.dumps([live, shades]))
print("live tiles", len(live), "unique glyphs", len(cnt), "maps", len(maps))


def preview(fr):
    vals = np.repeat(np.repeat(colors.reshape(25, 40, 4), 8, 0), 4, 1)
    bmp = bitmap.copy()
    for j, k in enumerate(live):
        bmp[k] = candidates[cache[alltiles[fr][j]]]
        y, x = k // 40 * 8, k % 40 * 4
        vals[y : y + 8, x : x + 4] = [0, 5, 6, 3]
    q = (
        np.stack([(bmp >> sh) & 3 for sh in [6, 4, 2, 0]], -1)
        .reshape(25, 40, 8, 4)
        .transpose(0, 2, 1, 3)
        .reshape(200, 160)
    )
    pic = np.take_along_axis(vals, q[:, :, None], axis=2)[:, :, 0]
    show_idx(np.repeat(pic, 2, axis=1), R / "stage-preview.png", 2)


preview(8)
