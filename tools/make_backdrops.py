"""Build herdr backdrop GIFs from CC0 OpenGameArt assets.

usage: python -I make_backdrops.py <download dir> <output dir>

Sources (all CC0 / public domain):
  Warped City by ansimuz            https://opengameart.org/content/warped-city
  Skyline Background by FabinhoSC   https://opengameart.org/content/skyline-background
Most of each frame stays static; only props, drones, stars and water move, so
the terminal redraws few cells per frame.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

dl = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)


def rgba(path):
    return Image.open(path).convert("RGBA")


def save_gif(frames, path, ms):
    # One shared adaptive palette keeps colours stable between frames.
    base = frames[0].convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    pal = [f.convert("RGB").quantize(palette=base, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=ms, loop=0, optimize=False, disposal=1)
    print(path, frames[0].size, len(frames), "frames", path.stat().st_size // 1024, "KiB")


# --------------------------------------------------------------------------
# 1. Warped City: neon street with blinking signs, a monitor face and drones.
W = dl / "warped/warped city files"
env = W / "demo/assets/environment"
props = W / "ENVIRONMENT/props"
sky = rgba(env / "bg-1.png")
far = rgba(env / "bg-2.png")
near = rgba(env / "bg-3.png")
base = sky.copy()
base.alpha_composite(far)
base.alpha_composite(near.crop((0, 0, 384, 224)))


def seq(folder, stem, n):
    return [rgba(props / folder / f"{stem}-{i}.png") for i in range(1, n + 1)]


animated_props = [
    # (frames, position, ticks per frame)
    (seq("banner-neon", "banner-neon", 4), (126, 92), 2),
    (seq("banner-big", "banner-big", 4), (160, 128), 3),
    (seq("banner-side", "banner-side", 4), (6, 150), 2),
    (seq("banner-coke", "banner-coke", 3), (352, 136), 3),
    (seq("banner-sushi", "banner-sushi", 3), (190, 186), 2),
    (seq("banner-scroll", "banner-scroll", 4), (300, 60), 2),
    (seq("monitorface", "monitor-face", 4), (60, 70), 4),
]
drone = [rgba(W / f"SPRITES/misc/drone/drone-{i}.png") for i in range(1, 5)]
drone_small = [d.resize((d.width * 3 // 5, d.height * 3 // 5), Image.NEAREST) for d in drone]

rng = random.Random(7)
stars = [(rng.randrange(384), rng.randrange(70), rng.uniform(0, math.tau)) for _ in range(26)]

N = 120
frames = []
for i in range(N):
    f = base.copy()
    t = i / N
    for x, y, phase in stars:
        glow = 0.5 + 0.5 * math.sin(t * math.tau * 3 + phase)
        if glow > 0.55:
            v = int(150 + 105 * glow)
            f.putpixel((x, y), (v, v // 2 + 120, 255, 255))
    for seq_frames, pos, ticks in animated_props:
        f.alpha_composite(seq_frames[(i // ticks) % len(seq_frames)], pos)
    # Drone 1 crosses left -> right once per loop; drone 2 right -> left, smaller.
    x1 = int(-60 + t * (384 + 60))
    y1 = int(28 + 6 * math.sin(t * math.tau * 2))
    f.alpha_composite(drone[(i // 2) % 4], (x1, y1)) if 0 <= x1 + 60 and x1 < 384 else None
    x2 = int(384 - ((t + 0.5) % 1.0) * (384 + 40))
    d2 = drone_small[(i // 2) % 4].transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(d2, (max(min(x2, 384), -40), 52))
    frames.append(f)
save_gif(frames, out / "warped-city.gif", 100)

# --------------------------------------------------------------------------
# 2/3. Skyline: magenta night and blue night with clouds, rippling water.
S = dl / "skyline/Background_City_Skyline/Layers"


def layer(name):
    return rgba(S / f"Background_City_Skyline_{name}.png")


def water_top(img):
    box = img.getbbox()
    return box[1] if box else 140


def skyline(name, atm, back, front, water, extra=(), clouds=False):
    bg = layer(f"Atmosfere_{atm}")
    for e in extra:
        bg.alpha_composite(layer(e))
    cloud = layer("Cloud_01") if clouds else None
    city = layer(f"Back_{back}")
    city.alpha_composite(layer(f"Front_{front}"))
    wat = layer(f"Water_{water}")
    wy = water_top(wat)
    rng = random.Random(11)
    lit = [p for p in ((rng.randrange(250), rng.randrange(40, wy)) for _ in range(4000))
           if city.getpixel(p)[3] > 0 and sum(city.getpixel(p)[:3]) > 330][:40]
    n = 60
    out_frames = []
    for i in range(n):
        f = bg.copy()
        if cloud is not None:
            shift = int(i / n * 250)
            moved = Image.new("RGBA", cloud.size)
            moved.alpha_composite(cloud, (shift - 250, 0))
            moved.alpha_composite(cloud, (shift, 0))
            f.alpha_composite(moved)
        f.alpha_composite(city)
        # Ripple the water by shifting rows sideways.
        rippled = Image.new("RGBA", wat.size)
        rippled.alpha_composite(wat)
        for y in range(wy, wat.height):
            dx = round(1.5 * math.sin(y * 0.9 + i / n * math.tau * 2))
            if dx:
                row = wat.crop((0, y, wat.width, y + 1))
                rippled.paste(Image.new("RGBA", (wat.width, 1)), (0, y))
                rippled.alpha_composite(row, (dx, y))
        f.alpha_composite(rippled)
        for k, p in enumerate(lit):
            if (i // 3 + k * 7) % 11 == 0:
                f.putpixel(p, (20, 10, 40, 255))
        out_frames.append(f)
    save_gif(out_frames, out / name, 120)


skyline("neon-skyline.gif", "04", "04", "02", "01")
skyline("night-skyline.gif", "03", "03", "02", "03", extra=("Stars_01",), clouds=True)
