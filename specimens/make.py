"""Renders specimen.png and the illustrations in specimens/ from the built font.

    python build.py && python specimens/make.py

Each scene is drawn at one screen pixel per font pixel (some text doubled), in
the PICO-8 palette, then enlarged with nearest-neighbour filtering, so every
pixel stays square. All text is rendered from fonts/LittleWonder.ttf by
FreeType (see render.py).
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render  # noqa: E402

OUT = ROOT / "specimens"
TTF = ROOT / "fonts" / "LittleWonder.ttf"
EM = 10          # one font pixel per screen pixel

P = [(0, 0, 0), (29, 43, 83), (126, 37, 83), (0, 135, 81), (171, 82, 54), (95, 87, 79),
     (194, 195, 199), (255, 241, 232), (255, 0, 77), (255, 163, 0), (255, 236, 39),
     (0, 228, 54), (41, 173, 255), (131, 118, 156), (255, 119, 168), (255, 204, 170)]
DEEP = (17, 14, 33)      # a night darker than PICO-8's darkest blue


def mask(s, scale=1):
    """The text's pixels, in a frame 10 font pixels tall: the baseline is 8
    down, capitals and kana fill rows 3-7, accents rows 0-1."""
    m = render.line(TTF, s, EM).point(lambda v: 255 if v else 0).convert("1")
    return m.resize((m.width * scale, m.height * scale), Image.NEAREST) if scale > 1 else m


def width(s, scale=1):
    return render.advance(TTF, s, EM) * scale


def text(im, xy, s, color, scale=1, outline=None, shadow=None):
    """Draws s with the top of its 10-pixel frame at xy."""
    m = mask(s, scale)
    x, y = xy
    if outline:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                im.paste(outline, (x + dx, y + dy), m)
    if shadow:
        im.paste(shadow, (x + scale, y + scale), m)
    im.paste(color, (x, y), m)


def centered(im, y, s, color, scale=1, **kw):
    text(im, ((im.width - width(s, scale)) // 2, y), s, color, scale, **kw)


def sprite(im, xy, art, colors, scale=1):
    for y, row in enumerate(art.strip("\n").split("\n")):
        for x, c in enumerate(row):
            if c in colors:
                for dy in range(scale):
                    for dx in range(scale):
                        im.putpixel((xy[0] + x * scale + dx, xy[1] + y * scale + dy), colors[c])


def stars(im, seed, n, area=None, avoid=()):
    """Scatters stars, keeping 2 pixels clear around each (x0, y0, x1, y1) in avoid."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area or (0, 0, im.width, im.height)

    def clear(x, y):
        return not any(a - 3 <= x <= c + 3 and b - 3 <= y <= e + 3 for a, b, c, e in avoid)
    for _ in range(n):
        x, y = rnd.randrange(x0, x1), rnd.randrange(y0, y1)
        if clear(x, y):
            im.putpixel((x, y), rnd.choice([P[5], P[13], P[6], P[7]]))
    for _ in range(max(1, n // 25)):
        x, y = rnd.randrange(x0 + 2, x1 - 2), rnd.randrange(y0 + 2, y1 - 2)
        if not clear(x, y):
            continue
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            im.putpixel((x + dx, y + dy), P[7] if (dx, dy) == (0, 0) else P[12])


def save(im, name, scale=4, scanlines=False):
    big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    if scanlines:
        px = big.load()
        for y in range(scale - 1, big.height, scale):
            for x in range(big.width):
                r, g, b = px[x, y]
                px[x, y] = (r * 3 // 4, g * 3 // 4, b * 3 // 4)
    big.save(name)
    print("wrote", name.relative_to(ROOT), big.size)


CAT = """
.k.....k.
.kk...kk.
.kkkkkkk.
.kwkkkwk.
kkkkpkkkk
.kkkkkkk.
..kkkkk..
"""
CRATE = """
oooooooooooooo
oyyyyyyyyyyyyo
oyoooooooooooo
oyo..........o
oyo..........o
oyo..........o
oyo..........o
oyo..........o
oyoooooooooooo
oyyyyyyyyyyyyo
oooooooooooooo
"""
LIZARD = """
.....c.c.c......
.....ccccc......
....gggggggg....
...ggggggggggg..
..gggwwgggggggg.
..gggwkgggggggg.
.gggggggggggggg.
.gglgggggggggg..
.glllllllllll...
..gglllllllll...
...gggggggggg...
.....gggg.......
"""
def specimen():
    """The game-over screen of a game that speaks two scripts in one grid."""
    im = Image.new("RGB", (240, 112), DEEP)
    d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 236, 108], fill=P[0], outline=P[1])
    title = "GAME OVER ゲームオーバー"
    cx = (240 - width(title, 2)) // 2
    stars(im, 7, 40, (5, 5, 235, 30), avoid=[(cx, 10, 240 - cx, 26)])
    text(im, (cx, 6), title, P[8], 2, outline=P[2])
    text(im, (12, 32), "SCORE スコア", P[10])
    text(im, (228 - width("0012300"), 32), "0012300", P[10])
    text(im, (12, 43), "1UP プレイヤー", P[12])
    text(im, (228 - width("CARGO: ネコ x 99"), 43), "CARGO: ネコ x 99", P[14])
    text(im, (12, 54), "SUPER POWER スーパーパワー: あと 1!", P[11])
    d.line([12, 68, 227, 68], fill=P[1])
    text(im, (12, 71), "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG", P[7])
    text(im, (12, 82), "0123456789 ¿LISTO? ¡VAMOS! MENÜ ÖFFNEN, ÄNDERN", P[6])
    text(im, (12, 93), "あいうえお アイウエオ ガギグゲゴ パピプペポ", P[13])
    save(im, ROOT / "specimen.png", scanlines=True)


def nyaa():
    """A cat in a cargo crate, under the stars, finally able to hold its note."""
    im = Image.new("RGB", (200, 84), DEEP)
    d = ImageDraw.Draw(im)
    stars(im, 3, 70, (0, 0, 200, 54), avoid=[(46, 8, 200, 48), (0, 36, 40, 60)])
    d.ellipse([168, 6, 185, 23], fill=P[15])
    d.ellipse([173, 5, 189, 21], fill=DEEP)
    d.rectangle([0, 56, 199, 83], fill=(36, 27, 70))
    d.rectangle([0, 62, 199, 83], fill=P[1])
    sprite(im, (8, 40), CRATE, {"o": P[4], "y": P[9]}, 2)
    sprite(im, (14, 44), CAT, {"k": P[6], "w": P[10], "p": P[14]}, 2)
    text(im, (48, 8), "ニャーーーーー!", P[14], 2, outline=P[2])
    text(im, (48, 34), "MEOW, HELD AS LONG AS IT LIKES", P[13])
    text(im, (48, 67), "FRAGILE: 1 ネコ, PURRING", P[6])
    save(im, OUT / "nyaa.png")


def radio():
    """Radio chatter from the convoy, on a green LCD."""
    im = Image.new("RGB", (200, 84), (24, 22, 28))
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, 193, 77], fill=P[5], outline=P[0])
    d.line([7, 7, 192, 7], fill=P[6])
    d.rectangle([13, 13, 153, 70], fill=(8, 30, 18), outline=P[0])
    for y in range(15, 70, 2):
        d.line([14, y, 152, y], fill=(10, 36, 22))
    green, dim = (120, 255, 140), (46, 140, 80)
    text(im, (19, 13), "こちら スーパーキャット", green)
    text(im, (19, 23), "CARGO: ネコ 99ひき", green)
    text(im, (19, 33), "ぜんいん ねてまーす", green)
    text(im, (19, 43), "どうぞーー", green)
    text(im, (19, 56), "99 CATS ABOARD, ALL ASLEEP. OVER~", dim)
    for i in range(5):     # signal bars
        d.rectangle([162 + i * 5, 32 - i * 3, 165 + i * 5, 34], fill=P[11] if i < 4 else P[3])
    for y in range(42, 68, 3):     # speaker grille
        for x in range(161, 188, 3):
            im.putpixel((x, y), P[0])
    d.rectangle([166, 0, 168, 6], fill=P[0])
    save(im, OUT / "radio.png")


def villain():
    """The lizard commander explains the plan. Again."""
    im = Image.new("RGB", (200, 84), (30, 10, 24))
    d = ImageDraw.Draw(im)
    for i in range(0, 84, 6):
        d.line([0, i, 199, i], fill=(38, 14, 30))
    d.rectangle([0, 66, 199, 83], fill=P[2])
    d.line([0, 66, 199, 66], fill=P[14])
    sprite(im, (8, 42), LIZARD, {"g": P[3], "l": P[11], "w": P[7], "k": P[0], "c": P[10]}, 2)
    d.rounded_rectangle([46, 6, 192, 52], radius=3, fill=P[7], outline=P[0])
    d.polygon([(47, 38), (40, 46), (47, 44)], fill=P[7])
    d.line([(46, 38), (40, 46), (47, 44)], fill=P[0])
    text(im, (52, 4), "ワーッハッハ!", P[8], 2)
    text(im, (52, 27), "パーフェクトな プランだー!", P[0])
    text(im, (52, 38), "(PLAN NO. 47)", P[13])
    text(im, (8, 69), "IT IS, AGAIN, PERFECT.", P[15])
    save(im, OUT / "villain.png")


def breath():
    """Before and after: the bar arrives."""
    im = Image.new("RGB", (224, 104), (12, 12, 24))
    d = ImageDraw.Draw(im)
    stars(im, 11, 30, avoid=[(10, 2, 224, 44), (10, 50, 214, 102)])
    text(im, (10, 2), "BEFORE", P[5])
    text(im, (10, 8), "ゲ ム  ス パ", P[5], 2)
    text(im, (10, 32), "EVERY KATAKANA WORD WAS HOLDING ITS BREATH", P[13])
    d.line([10, 46, 213, 46], fill=P[1])
    text(im, (10, 49), "AFTER", P[11])
    text(im, (10, 55), "ゲーム  スーパー", P[7], 2, shadow=P[1])
    text(im, (10, 79), "ONE LITTLE BAR, FOUR PIXELS OF AIR. EXHALE.", P[12])
    text(im, (10, 90), "LITTLE WONDER: SMALL GRID, LONG VOWELS", P[9])
    save(im, OUT / "breath.png")


SLEEPER = """
..k.k..
.kkkkk.
kkkkkkk
.kkkkkk
"""
EARTHLING = """
.www.
wbbbw
wbbbw
.www.
.wrw.
.w.w.
"""


def beat():
    """Night shift: seven sleepy cats, one small watcher, a stuttering beat."""
    import math
    im = Image.new("RGB", (200, 92), DEEP)
    d = ImageDraw.Draw(im)
    cx, cy, rx, ry = 100, 112, 150, 48

    def ground(x):
        return int(cy - ry * math.sqrt(max(0.0, 1 - ((x - cx) / rx) ** 2)))
    stars(im, 21, 80, (0, 0, 200, 60), avoid=[(8, 2, 196, 28), (8, 28, 190, 40)])
    d.ellipse([cx - rx, cy - ry - 1, cx + rx, cy + ry], fill=P[1])
    d.ellipse([cx - rx, cy - ry + 1, cx + rx, cy + ry], fill=(22, 30, 64))
    # The line hits like a broken beat: the word cut up and pushed off the grid.
    x = 8
    for word, dy, color in (("ネ", 0, P[14]), ("ネ", -3, P[12]), ("ネコ", 2, P[14]),
                            ("ネ", -1, P[10]), ("ネーーコ!", 0, P[14])):
        text(im, (x, -2 + dy), word, color, 2, outline=P[2])
        x += width(word, 2) + 6
    text(im, (8, 28), "7 ねむい ネコ, 1 SMALL WATCHER ON THE NIGHT SHIFT", P[13])
    for i in range(7):
        x = 46 + i * 20
        sprite(im, (x, ground(x + 7) - 8), SLEEPER, {"k": [P[6], P[9], P[15], P[5]][i % 4]}, 2)
        text(im, (x + 12, ground(x + 7) - 22 - (i % 2) * 3), "Z", P[13])
    sprite(im, (20, ground(25) - 12), EARTHLING, {"w": P[7], "b": P[12], "r": P[8]}, 2)
    save(im, OUT / "beat.png")


def added():
    """Close-up of the glyphs added for the four-language set, beside their kin."""
    im = Image.new("RGB", (100, 40), DEEP)
    text(im, (4, 0), "ゎ ヮ ヵ ヶ  ゃ ャ ッ", P[14])
    text(im, (4, 10), "『ゲーム』 〜 ・", P[12])
    text(im, (4, 20), "ẞ ß « » „ ‚ – — ·", P[7])
    text(im, (4, 30), "STRASSE STRAẞE", P[10])
    save(im, OUT / "added.png", scale=8)


def postcard():
    """A postcard from orbit, in French and Brazilian Portuguese, with 1.003's letters."""
    im = Image.new("RGB", (200, 84), DEEP)
    d = ImageDraw.Draw(im)
    stars(im, 5, 60, (0, 0, 200, 30), avoid=[(6, 2, 196, 28)])
    d.ellipse([150, 50, 230, 130], fill=P[1])
    d.ellipse([156, 56, 230, 130], fill=P[3])
    text(im, (6, 2), "BON VOYAGE !", P[14], 2, outline=P[2])
    text(im, (6, 30), "MON CŒUR RESTE À BORD, AVEC MA SŒUR.", P[7])
    text(im, (6, 41), "L'HAŸ-LES-ROSES, ÆTHER, ŒUVRE", P[13])
    d.line([6, 54, 140, 54], fill=P[1])
    text(im, (6, 57), "BOA VIAGEM! SAUDAÇÕES DE SÃO PAULO,", P[10])
    text(im, (6, 68), "MÃE. AS NAVES ESTÃO PRONTAS.", P[9])
    save(im, OUT / "postcard.png")


def accents():
    """Close-up of the glyphs added for French and Brazilian Portuguese, beside their kin."""
    im = Image.new("RGB", (100, 30), DEEP)
    text(im, (4, 0), "Ã Õ ã õ  Ñ Ä Ö", P[14])
    text(im, (4, 10), "Æ Œ æ œ Ÿ ÿ", P[12])
    text(im, (4, 20), "SÃO JOÃO, CŒUR", P[10])
    save(im, OUT / "accents.png", scale=8)


def transmission():
    """A transmission in Polish and Turkish, with 1.004's letters."""
    im = Image.new("RGB", (200, 84), DEEP)
    d = ImageDraw.Draw(im)
    stars(im, 7, 60, (0, 0, 200, 30), avoid=[(6, 2, 196, 28)])
    d.ellipse([150, 50, 230, 130], fill=P[2])
    d.ellipse([156, 56, 230, 130], fill=P[8])
    text(im, (6, 2), "ŁĄCZNOŚĆ!", P[10], 2, outline=P[2])
    text(im, (6, 30), "ZAŻÓŁĆ GĘŚLĄ JAŹŃ. GWIAZDA DELFINA", P[7])
    text(im, (6, 41), "WZYWA: ŚPIESZCIE SIĘ, KOTY CZEKAJĄ!", P[12])
    d.line([6, 54, 140, 54], fill=P[1])
    text(im, (6, 57), "İSTANBUL'DAN SELAM! KEDİLER IŞIK", P[11])
    text(im, (6, 68), "HIZINDA GİDİYOR. DOĞRU, ŞİMDİ!", P[9])
    save(im, OUT / "transmission.png")


def diacritics():
    """Close-up of the glyphs added for Polish and Turkish, beside their kin."""
    im = Image.new("RGB", (110, 47), DEEP)
    text(im, (4, 2), "Ą Ć Ę Ł Ń Ś Ź Ż  Ç Á Ä", P[14])
    text(im, (4, 13), "ą ć ę ł ń ś ź ż", P[12])
    text(im, (4, 24), "Ğ İ I Ş  ğ ı ş", P[11])
    text(im, (4, 36), "ŁÓDŹ, IĞDIR, ŞİŞLİ", P[10])
    save(im, OUT / "diacritics.png", scale=8)


if __name__ == "__main__":
    diacritics()
    transmission()
    accents()
    postcard()
    added()
    beat()
    specimen()
    nyaa()
    radio()
    villain()
    breath()
