# shortcut-icons

A small Python script that generates crisp multi-resolution `.ico` files (16–256px) from code —
no image editor needed. Uses [Pillow](https://python-pillow.org/) with supersampling for smooth
antialiased edges.

Handy for giving desktop shortcuts, scripts, and little tools their own real icons.

## Setup

```bash
pip install pillow
```

## Use

```bash
python make_icons.py
```

Writes the `.ico` files next to the script. Each icon is drawn by a small function — edit or add
your own:

- `draw_gear` — a settings/config gear
- `draw_star` — a gold star
- `draw_arcade` — a neon arcade tile (glowing joystick + rainbow buttons)

Each drawer renders every size in `SIZES` and they're packed into one multi-resolution `.ico` so
Windows picks the right one for the desktop, taskbar, etc.

## License

MIT
