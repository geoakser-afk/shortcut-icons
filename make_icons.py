import math
from PIL import Image, ImageDraw

SS = 8  # supersample factor for smooth edges
SIZES = [16, 24, 32, 48, 64, 128, 256]


def new_canvas(size):
    return Image.new("RGBA", (size, size), (0, 0, 0, 0))


def draw_gear(px):
    S = px * SS
    img = new_canvas(S)
    d = ImageDraw.Draw(img)
    cx = cy = S / 2
    teeth = 8
    r_out = S * 0.46
    r_in = S * 0.34
    tooth_half = math.radians(360 / teeth / 2 * 0.62)
    color = (90, 165, 255, 255)   # blue = "settings/config"

    pts = []
    for i in range(teeth):
        a = math.radians(i * 360 / teeth)
        for ang, r in ((a - tooth_half, r_out), (a + tooth_half, r_out)):
            pass
        # outer tooth edges
        pts.append((cx + r_out * math.cos(a - tooth_half), cy + r_out * math.sin(a - tooth_half)))
        pts.append((cx + r_out * math.cos(a + tooth_half), cy + r_out * math.sin(a + tooth_half)))
        # valley to next tooth
        nb = math.radians((i + 0.5) * 360 / teeth)
        pts.append((cx + r_in * math.cos(nb - tooth_half), cy + r_in * math.sin(nb - tooth_half)))
        pts.append((cx + r_in * math.cos(nb + tooth_half), cy + r_in * math.sin(nb + tooth_half)))
    d.polygon(pts, fill=color)

    # center hole (punch transparent)
    hole = S * 0.16
    d.ellipse([cx - hole, cy - hole, cx + hole, cy + hole], fill=(0, 0, 0, 0))
    return img.resize((px, px), Image.LANCZOS)


def draw_star(px):
    S = px * SS
    img = new_canvas(S)
    d = ImageDraw.Draw(img)
    cx = cy = S / 2
    r_out = S * 0.47
    r_in = r_out * 0.40
    color = (255, 200, 60, 255)   # gold star
    pts = []
    for i in range(10):
        a = math.radians(i * 36 - 90)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=color)
    return img.resize((px, px), Image.LANCZOS)


def _rounded_rect(d, box, r, fill):
    d.rounded_rectangle(box, radius=r, fill=fill)


def _glow_circle(base, cx, cy, r, color, glow=2.2):
    """Draw a soft neon glow + bright core onto `base` (RGBA)."""
    from PIL import ImageFilter
    S = base.size[0]
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    gr = r * glow
    ld.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=color[:3] + (150,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius=r * 0.6))
    base.alpha_composite(layer)
    d = ImageDraw.Draw(base)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color[:3] + (255,))
    # white-hot center
    d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
              fill=(255, 255, 255, 235))


def draw_arcade(px):
    """Neon arcade tile: dark rounded square, glowing joystick, rainbow buttons."""
    from PIL import ImageFilter
    S = px * SS
    img = new_canvas(S)
    d = ImageDraw.Draw(img)

    # dark rounded tile background with a subtle top glow
    pad = S * 0.05
    _rounded_rect(d, [pad, pad, S - pad, S - pad], r=S * 0.20, fill=(15, 17, 24, 255))
    _rounded_rect(d, [pad, pad, S - pad, S - pad + 1], r=S * 0.20, fill=None)
    # inner faint border
    d.rounded_rectangle([pad, pad, S - pad, S - pad], radius=S * 0.20,
                        outline=(60, 70, 95, 180), width=max(1, int(S * 0.008)))

    cx = S / 2
    # ---- joystick ----
    base_y = S * 0.70
    stick_top_y = S * 0.40
    # stick shaft (cyan glow)
    shaft = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shaft)
    sw = S * 0.045
    sd.line([(cx, base_y), (cx, stick_top_y)], fill=(0, 240, 255, 255), width=int(sw))
    shaft_glow = shaft.filter(ImageFilter.GaussianBlur(radius=S * 0.02))
    img.alpha_composite(shaft_glow)
    img.alpha_composite(shaft)
    # joystick base (dark ellipse)
    bw, bh = S * 0.26, S * 0.09
    d.ellipse([cx - bw, base_y - bh, cx + bw, base_y + bh], fill=(30, 34, 46, 255))
    # ball on top (magenta neon)
    _glow_circle(img, cx, stick_top_y, S * 0.13, (255, 60, 200, 255))

    # ---- three arcade buttons, rainbow accents ----
    by = S * 0.80
    br = S * 0.058
    for dx, col in ((-0.16, (95, 220, 150, 255)),   # green
                    (0.0,  (110, 180, 245, 255)),   # blue
                    (0.16, (235, 180, 90, 255))):   # amber
        _glow_circle(img, cx + dx * S, by, br, col)

    return img.resize((px, px), Image.LANCZOS)


def save_ico(fn, drawer):
    frames = [drawer(s) for s in SIZES]
    frames[0].save(fn, format="ICO", sizes=[(s, s) for s in SIZES],
                   append_images=frames[1:])
    print("wrote", fn)


import os
here = os.path.dirname(os.path.abspath(__file__))
save_ico(os.path.join(here, "gear.ico"), draw_gear)
save_ico(os.path.join(here, "star.ico"), draw_star)
save_ico(os.path.join(here, "neon_arcade.ico"), draw_arcade)
