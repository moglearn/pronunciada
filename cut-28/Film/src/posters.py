"""Film stills and editorial covers, composed independently in both layouts."""

from competition import royal
from PIL import Image
from press import FEED, FULL, INK, MUTED, WHITE, caption, image_frame, lockup
from render import frame
from soundprint import emblem, etching
from timecode import PUBLISH


def question(c, d):
    royal(c, d)
    for side in (1, -1):
        c.save()
        c.translate(d.cx, d.cy)
        c.scale(side, side)
        x = d.layout(290, 334 if side == 1 else 14)
        y = d.cy + d.layout(55, 0)
        etching(
            c,
            2.04 if side == 1 else 1.4,
            x,
            y,
            d.layout(2670, 1981),
            d.layout(550, 546),
            op=1,
            form=1,
            density=72,
            blend=1,
        )
        c.restore()
    lockup(c, d.cx, d.layout(240, 381), d.layout(477, 436), 1, WHITE, WHITE)
    for j, s in enumerate(["Can you hear", "what’s missing?"]):
        caption(
            c,
            s,
            d.cx,
            d.layout(454 + j * 166, 627 + j * 132),
            d.layout(166, 128),
            WHITE,
            1,
            500,
            -0.060,
        )
    caption(
        c,
        "On-device pronunciation scoring",
        d.cx,
        d.layout(815, 945),
        d.layout(65, 54),
        WHITE,
        0.97,
        420,
        -0.038,
    )


def challenger(c, d):
    x = d.layout(142, 79)
    logo = d.layout(450, 405)
    lockup(c, x + logo / 2, d.layout(158, 151), logo, 1)
    if d.tall:
        emblem(c, 844, 280, 401, 1.076)
    else:
        emblem(c, 1492, 540, 872, 1.186)
    for j, s in enumerate(["52 MB vs.", "Microsoft", "Azure."]):
        caption(
            c,
            s,
            x - 7,
            d.layout(385 + j * 173, 651 + j * 147),
            d.layout(175, 151),
            INK,
            1,
            500,
            -0.058,
            0,
        )
    caption(
        c,
        "On-device pronunciation scoring",
        x - 2,
        d.layout(920, 1164),
        d.layout(65, 59),
        MUTED,
        1,
        420,
        -0.043,
        0,
    )


def save(out, pixels, size=None):
    rgba = Image.fromarray(pixels)
    rgb = rgba.convert("RGB")
    if size and rgb.size != size:
        rgb = rgb.resize(size, Image.Resampling.LANCZOS)
    rgb.save(out, compress_level=8)


def write(out=PUBLISH):
    out.mkdir(parents=True, exist_ok=True)
    for comp, suffix in [(question, "cover"), (challenger, "cover-matchup")]:
        for d, fmt in [(FULL, ""), (FEED, "-LinkedIn")]:
            path = out / ("Pronunciada" + fmt + "-" + suffix + ".png")
            save(path, image_frame(comp, d, 2), (d.w, d.h))
    for b, label in [(67, "Chart"), (80, "Score")]:
        save(out / ("Pronunciada-" + label + "-4K.png"), frame(b, FULL, 2))
    print("Four covers and two UHD stills exported to", out)


if __name__ == "__main__":
    write()
