from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "fruits"
SCALE = 3
SIZE = 320


def canvas():
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (255, 255, 255, 0))
    return image, ImageDraw.Draw(image)


def ellipse(draw, box, fill, outline="#263238", width=5):
    draw.ellipse(tuple(int(v * SCALE) for v in box), fill=fill, outline=outline, width=width * SCALE)


def polygon(draw, points, fill, outline="#263238", width=5):
    pts = [(int(x * SCALE), int(y * SCALE)) for x, y in points]
    draw.polygon(pts, fill=fill)
    draw.line(pts + [pts[0]], fill=outline, width=width * SCALE, joint="curve")


def line(draw, points, fill="#4e342e", width=7):
    draw.line([(int(x * SCALE), int(y * SCALE)) for x, y in points], fill=fill, width=width * SCALE, joint="curve")


def save(name, painter):
    image, draw = canvas()
    painter(draw)
    image.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(OUT / f"{name}.png")


def apple(draw):
    ellipse(draw, (62, 82, 176, 244), "#e53935")
    ellipse(draw, (145, 82, 258, 244), "#ef5350")
    line(draw, [(160, 92), (170, 48)], width=9)
    polygon(draw, [(172, 58), (226, 48), (204, 91)], "#43a047", width=3)


def banana(draw):
    draw.arc((44 * SCALE, 42 * SCALE, 274 * SCALE, 274 * SCALE), 18, 150, fill="#263238", width=58 * SCALE)
    draw.arc((44 * SCALE, 42 * SCALE, 274 * SCALE, 274 * SCALE), 18, 150, fill="#fdd835", width=48 * SCALE)
    draw.arc((66 * SCALE, 66 * SCALE, 255 * SCALE, 254 * SCALE), 18, 150, fill="#fff59d", width=8 * SCALE)


def cherries(draw):
    line(draw, [(158, 148), (164, 60), (116, 38)], "#2e7d32", 7)
    line(draw, [(164, 60), (214, 46), (225, 144)], "#2e7d32", 7)
    ellipse(draw, (64, 132, 164, 240), "#d32f2f")
    ellipse(draw, (174, 132, 274, 240), "#e53935")
    polygon(draw, [(155, 63), (202, 45), (188, 87)], "#43a047", width=3)


def grapes(draw):
    line(draw, [(160, 86), (184, 42)], width=8)
    polygon(draw, [(176, 64), (238, 52), (204, 102)], "#43a047", width=3)
    for x, y in [(115, 105), (160, 96), (205, 105), (92, 145), (138, 143), (182, 143), (228, 145), (116, 183), (160, 181), (204, 183), (139, 220), (183, 220), (161, 251)]:
        ellipse(draw, (x - 27, y - 27, x + 27, y + 27), "#7e57c2", width=3)


def lemon(draw):
    polygon(draw, [(42, 160), (82, 112), (235, 104), (278, 160), (235, 216), (82, 208)], "#fdd835")
    ellipse(draw, (74, 105, 246, 215), "#ffee58", width=3)
    line(draw, [(118, 91), (145, 65)], "#2e7d32", 6)
    polygon(draw, [(143, 70), (205, 55), (171, 100)], "#43a047", width=3)


def orange(draw):
    ellipse(draw, (58, 72, 262, 264), "#fb8c00")
    ellipse(draw, (86, 95, 236, 235), "#ffa726", outline="#f57c00", width=3)
    line(draw, [(161, 83), (170, 45)], width=8)
    polygon(draw, [(170, 58), (235, 54), (199, 98)], "#43a047", width=3)


def pear(draw):
    ellipse(draw, (102, 55, 218, 180), "#9ccc65")
    ellipse(draw, (62, 128, 258, 276), "#8bc34a")
    line(draw, [(162, 67), (170, 35)], width=8)
    polygon(draw, [(168, 50), (232, 43), (198, 86)], "#43a047", width=3)


def pineapple(draw):
    ellipse(draw, (82, 91, 238, 278), "#fbc02d")
    for segment in [
        [(102, 126), (208, 254)],
        [(93, 164), (177, 264)],
        [(122, 104), (230, 235)],
        [(153, 96), (234, 190)],
        [(218, 126), (112, 254)],
        [(227, 164), (143, 264)],
        [(198, 104), (90, 235)],
        [(167, 96), (86, 190)],
    ]:
        line(draw, segment, "#f57f17", 3)
    for points in [
        [(160, 105), (125, 28), (173, 82)],
        [(160, 102), (169, 20), (187, 84)],
        [(154, 102), (215, 37), (187, 105)],
        [(151, 104), (91, 43), (132, 112)],
    ]:
        polygon(draw, points, "#43a047", width=3)


def strawberry(draw):
    polygon(draw, [(68, 102), (252, 102), (226, 225), (160, 283), (94, 225)], "#e53935")
    for x, y in [(108, 145), (160, 136), (212, 145), (132, 188), (188, 188), (160, 226)]:
        ellipse(draw, (x - 5, y - 8, x + 5, y + 8), "#fff176", outline="#f9a825", width=1)
    for points in [
        [(160, 112), (137, 61), (174, 96)],
        [(158, 112), (88, 82), (139, 119)],
        [(163, 112), (231, 82), (181, 119)],
    ]:
        polygon(draw, points, "#43a047", width=3)


def watermelon(draw):
    ellipse(draw, (47, 58, 273, 276), "#2e7d32")
    ellipse(draw, (66, 77, 254, 257), "#f06292", outline="#c8e6c9", width=12)
    for x, y in [(116, 127), (163, 108), (207, 136), (103, 183), (161, 166), (215, 195), (151, 221)]:
        ellipse(draw, (x - 5, y - 11, x + 5, y + 11), "#263238", outline="#263238", width=1)


def plum(draw):
    ellipse(draw, (74, 64, 246, 270), "#7b1fa2")
    ellipse(draw, (94, 84, 154, 236), "#ab47bc", outline="#7b1fa2", width=2)
    line(draw, [(164, 78), (175, 40)], width=8)
    polygon(draw, [(173, 53), (236, 48), (204, 91)], "#43a047", width=3)


def peach(draw):
    ellipse(draw, (62, 68, 258, 268), "#ffab91")
    ellipse(draw, (81, 89, 169, 242), "#ff8a80", outline="#ff8a80", width=1)
    draw.arc((126 * SCALE, 77 * SCALE, 224 * SCALE, 253 * SCALE), 88, 264, fill="#e76f51", width=5 * SCALE)
    line(draw, [(162, 78), (174, 42)], width=8)
    polygon(draw, [(172, 56), (238, 48), (204, 94)], "#43a047", width=3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, painter in {
        "apple": apple,
        "banana": banana,
        "cherries": cherries,
        "grapes": grapes,
        "lemon": lemon,
        "orange": orange,
        "pear": pear,
        "pineapple": pineapple,
        "strawberry": strawberry,
        "watermelon": watermelon,
        "plum": plum,
        "peach": peach,
    }.items():
        save(name, painter)
    print(f"wrote 12 fruit assets to {OUT}")


if __name__ == "__main__":
    main()
