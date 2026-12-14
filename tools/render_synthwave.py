#!/usr/bin/env python3
"""Renders backdrops/synthwave.gif: sun, skyline, stars and a scrolling grid.

Every motion repeats within LOOP seconds, so the GIF loops without a jump.

    python3 tools/render_synthwave.py backdrops/synthwave.gif [WIDTH HEIGHT]

Needs ffmpeg. Original artwork, released with this plugin.
"""

import math
import os
import subprocess
import sys
import tempfile

LOOP = 20.0
FPS = 10


def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def hash2(a, b):
    m = 0xFFFFFFFF
    h = ((a * 0x9E3779B1) & m) ^ ((b * 0x85EBCA77) & m)
    h ^= h >> 15
    h = (h * 0x2C1B3C6D) & m
    h ^= h >> 12
    h = (h * 0x297A2D39) & m
    return h ^ (h >> 15)


class Scene:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.horizon = math.floor(height * 0.6)
        self.sun_r = max(3.0, min(width * 0.16, height * 0.3))
        self.sun_x = width * 0.5
        self.sun_y = self.horizon - self.sun_r * 0.55
        far_h = max(3.0, self.horizon * 0.34)
        near_h = max(2.0, self.horizon * 0.24)
        # Building tops per column, fixed so the skyline never jumps at the loop.
        self.far = [self.top(x // 5, 1, far_h) for x in range(width)]
        self.near = [self.top(x // 7, 2, near_h) for x in range(width)]

    def top(self, block, layer, max_h):
        bh = hash2(block, layer)
        return self.horizon - (0.25 + (bh % 100) / 100 * 0.75) * max_h, bh

    def pixel(self, x, y, t):
        return self.sky(x, y, t) if y < self.horizon else self.floor(x, y, t)

    def sky(self, x, y, time):
        t = y / max(1, self.horizon)
        if t < 0.55:
            color = mix((8, 3, 30), (42, 8, 72), t / 0.55)
        else:
            color = mix((42, 8, 72), (150, 30, 110), (t - 0.55) / 0.45)

        h = hash2(x, y)
        if t < 0.6 and h % 97 == 0:  # twinkling stars, 7 cycles per loop
            phase = (h >> 8) / 16777216 * math.tau
            glow = 0.5 + 0.5 * math.sin(time * math.tau * 7 / LOOP + phase)
            star = (120, 240, 255) if h % 3 == 0 else (255, 220, 255)
            color = mix(color, star, glow * (1 - t))

        cycle = LOOP / 2  # a shooting star twice per loop
        k = math.floor(time / cycle)
        local = time - k * cycle
        if local < 0.9:
            seed = hash2(k, 7)
            sx = (seed % 1000) / 1000 * self.w
            sy = ((seed >> 10) % 1000) / 1000 * self.horizon * 0.35
            hx = sx - local * self.w * 0.5
            hy = sy + local * self.horizon * 0.25
            along = hx - x
            if 0 <= along < 10 and abs(y - (hy - along * 0.5)) < 0.7:
                color = mix(color, (255, 255, 255), 1 - along / 10)

        dx, dy = x + 0.5 - self.sun_x, y + 0.5 - self.sun_y
        dist = math.hypot(dx, dy)
        if dist < self.sun_r:  # sun with scrolling stripe cut-outs
            v = (y - (self.sun_y - self.sun_r)) / (2 * self.sun_r)
            rel = (y - self.sun_y) / self.sun_r
            band = (y - time * 1.2) % 4.0
            if not (rel > -0.35 and band < (rel + 0.35) * 2.2):
                color = mix((255, 214, 40), (255, 40, 130), v)
        elif dist < self.sun_r * 1.6:
            glow = 1 - (dist - self.sun_r) / (self.sun_r * 0.6)
            color = mix(color, (255, 70, 150), glow * glow * 0.45)

        top, bh = self.far[x]
        if y >= top:
            color = (44, 14, 78)
            if hash2(x, y ^ bh) % 23 == 0 and x % 2 == 0 and y % 2 == 0:
                color = (180, 90, 220)
        top, bh = self.near[x]
        if y >= top:
            color = (14, 3, 28)
            local = x % 7
            if y < top + 1:
                color = (255, 42, 109)
            elif 0 < local < 6 and local % 2 == 1 and y % 2 == 0:
                w = hash2(bh ^ local, y)
                blink = (math.floor(time * 0.5 + (w % 50) / 10) + w) % 10
                if w % 4 == 0 and blink != 0:
                    color = (0, 240, 255) if w % 3 == 0 else (255, 200, 90)
        return color

    def floor(self, x, y, time):
        dy = y - self.horizon
        if dy < 1:
            return (255, 60, 170)
        depth = dy / max(1, self.h - self.horizon)
        color = mix((46, 6, 60), (12, 2, 24), math.sqrt(depth))
        speed = 1.6  # 32 grid rows per loop
        z0 = 70 / dy + time * speed
        z1 = 70 / (dy + 1) + time * speed
        horizontal = math.floor(z0) != math.floor(z1)
        cx = self.w * 0.5
        xs = [(px - cx) / (py * 0.9) for px, py in
              ((x, dy), (x + 1, dy), (x, dy + 1), (x + 1, dy + 1))]
        vertical = math.floor(min(xs)) != math.floor(max(xs))
        if horizontal or vertical:
            near = min(1.0, max(0.0, depth))
            line = mix((255, 40, 160), (0, 230, 255), near)
            color = mix(color, line, (0.35 + 0.65 * math.sqrt(near)) * min(1.0, dy / 8))
        return mix(color, (180, 40, 140), max(0.0, 1 - depth * 8) * 0.35)


def main():
    if len(sys.argv) not in (2, 4):
        raise SystemExit(__doc__.strip())
    out = sys.argv[1]
    width, height = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) == 4 else (200, 150)
    scene = Scene(width, height)
    frames = int(LOOP * FPS)
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "frames.rgb")
        with open(raw, "wb") as f:
            for n in range(frames):
                time = n / FPS
                buf = bytearray()
                for y in range(height):
                    for x in range(width):
                        r, g, b = scene.pixel(x, y, time)
                        buf += bytes((round(r), round(g), round(b)))
                f.write(buf)
        graph = ("split[a][b];[a]palettegen=max_colors=96:stats_mode=full[p];"
                 "[b][p]paletteuse=dither=none:diff_mode=rectangle")
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
                        "-r", str(FPS), "-i", raw, "-filter_complex", graph, "-loop", "0", out],
                       check=True)
    print(f"wrote {out} ({os.path.getsize(out) // 1024} KiB, {frames} frames)")


if __name__ == "__main__":
    main()
