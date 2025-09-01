#!/usr/bin/env python3
"""
remove_bg_replace_bg.py
Usage example:
  python remove_bg_replace_bg.py input/person.jpg backgrounds/beach.jpg output/result.png --scale --shadow
"""
from rembg import remove
from PIL import Image, ImageFilter
import argparse
import os

def calc_offset(position, canvas_size, fg_size, x_offset=0, y_offset=0):
    cw, ch = canvas_size
    fw, fh = fg_size
    if position == 'center':
        return ((cw - fw)//2 + x_offset, (ch - fh)//2 + y_offset)
    if position == 'top-left':
        return (0 + x_offset, 0 + y_offset)
    if position == 'top-right':
        return (cw - fw + x_offset, 0 + y_offset)
    if position == 'bottom-left':
        return (0 + x_offset, ch - fh + y_offset)
    if position == 'bottom-right':
        return (cw - fw + x_offset, ch - fh + y_offset)
    return ((cw - fw)//2 + x_offset, (ch - fh)//2 + y_offset)

def add_shadow_onto_bg(bg, fg_alpha, offset=(10,10), blur_radius=15, shadow_color=(0,0,0,140)):
    bw, bh = bg.size
    fw, fh = fg_alpha.size
    # blurred alpha mask
    blurred = fg_alpha.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    # make a mask the size of the background and paste the blurred alpha at the offset
    mask = Image.new("L", (bw, bh), 0)
    mask.paste(blurred, offset)
    # create shadow layer and paste using the mask
    shadow_layer = Image.new("RGBA", (bw, bh), (0,0,0,0))
    shadow_layer.paste(shadow_color, (0,0), mask)
    # composite shadow on background
    return Image.alpha_composite(bg, shadow_layer)

def process(fg_path, bg_path, out_path,
            position='center', scale_fg=True, scale_factor=0.6,
            add_shadow=False, shadow_offset=(10,10), shadow_blur=15):
    # load and remove background from foreground (returns RGBA)
    fg = Image.open(fg_path).convert("RGBA")
    fg_nobg = remove(fg)  # rembg -> returns PIL Image (RGBA)

    # load background
    bg = Image.open(bg_path).convert("RGBA")
    bw, bh = bg.size
    fw, fh = fg_nobg.size

    # optionally scale subject so it fits nicely on background
    if scale_fg:
        max_w = int(bw * scale_factor)
        max_h = int(bh * scale_factor)
        ratio = min(max_w / fw if fw else 1, max_h / fh if fh else 1, 1)
        if ratio < 1:
            new_size = (int(fw * ratio), int(fh * ratio))
            fg_nobg = fg_nobg.resize(new_size, Image.LANCZOS)
            fw, fh = fg_nobg.size

    # compute paste offset on the background
    offset = calc_offset(position, (bw, bh), (fw, fh))

    # optionally add a soft shadow under the subject
    if add_shadow:
        fg_alpha = fg_nobg.split()[-1]  # alpha channel (L)
        bg = add_shadow_onto_bg(bg, fg_alpha, offset=offset, blur_radius=shadow_blur)

    # paste subject onto background using its alpha channel as mask
    bg.paste(fg_nobg, offset, fg_nobg)
    # save
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    bg.save(out_path)
    print("Saved:", out_path)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Remove bg from image and place on a new background")
    p.add_argument("foreground", help="Path to source image (foreground)")
    p.add_argument("background", help="Path to background image")
    p.add_argument("output", help="Path to write result (eg output/result.png)")
    p.add_argument("--position", choices=['center','top-left','top-right','bottom-left','bottom-right'], default='center')
    p.add_argument("--no-scale", dest='scale', action='store_false', help="Don't scale the subject to fit the background")
    p.add_argument("--scale-factor", type=float, default=0.6, help="Max fraction of background the subject can occupy")
    p.add_argument("--shadow", dest='shadow', action='store_true', help="Add a soft shadow under subject")
    p.add_argument("--shadow-offset", type=int, nargs=2, default=(10,10), help="Shadow offset x y")
    p.add_argument("--shadow-blur", type=int, default=15, help="Shadow blur radius")
    args = p.parse_args()

    process(args.foreground, args.background, args.output,
            position=args.position, scale_fg=args.scale, scale_factor=args.scale_factor,
            add_shadow=args.shadow, shadow_offset=tuple(args.shadow_offset), shadow_blur=args.shadow_blur)
